"""Read only frozen extraction tables. Measurements never enter the queue as carry inputs."""
import csv
import json
import hashlib
from pathlib import Path
from collections import defaultdict
from statistics import median
from .model import HERE, UNKNOWN, masks, ps

DB=HERE.parent/'extraction_v0'
FULL=('TS01_','TS02_','TS03_','TS04_','TS05_','TS06_','TS07_','TS08_','A5_')
LOCAL=('CT12','CT13','CT14','CT15','CT16','CT17')


def quantile(seq,q):
    a=sorted(seq)
    t=q*(len(a)-1)
    i=int(t)
    return ps(a[i]+(t-i)*(a[min(i+1,len(a)-1)]-a[i]))


def describe(a):
    return dict(n=len(a),min=min(a),p05=quantile(a,.05),median=ps(median(a)),
                p95=quantile(a,.95),max=max(a))


def screen_column(row):
    t=row['times']
    n=row['mask'].count('1')
    if t is None:return 'NOT_PROBED'
    if len(t)!=n:return 'REGION_COUNT'
    if row['area'] is None or not abs(row['area']-n)<=.2:return 'AREA'
    if not row['end']>row['start'] or not all(row['start']<=x<row['end'] for x in t):
        return 'WINDOW'
    if any(y<=x for x,y in zip(t,t[1:])):return 'ORDER'
    return 'INCLUDED'


def build_lut(records):
    groups=defaultdict(list)
    excluded=[]
    for z in records:
        status=screen_column(z)
        if status!='INCLUDED':
            excluded.append(dict(z,reason=status))
            continue
        groups[z['topology'],z['mask']].append([ps(v-z['start']) for v in z['times']])
    tables={}
    for (top,mask),samples in sorted(groups.items()):
        peaks=[describe(v) for v in zip(*samples)]
        gaps=[describe([ps(r[i]-r[i-1]) for r in samples]) for i in range(1,len(peaks))]
        tables.setdefault(top,{})[mask]=dict(n=len(samples),ordered_ps=peaks,gaps_ps=gaps,
                                             offsets_ps=[z['median'] for z in peaks])
    return tables,excluded


def lookup(table,top,mask):
    return table.get(top,{}).get(mask,{}).get('offsets_ps',UNKNOWN)


def arr(raw):
    return json.loads(raw) if raw.startswith('[') else None


def num(raw):
    try:return float(raw)
    except (ValueError,TypeError):return None


def win(r):
    return r['case'],r['module'],float(r['trigger_ps'])


def snapshot(db=DB):
    hashes={}
    def rows(name):
        path=db/(name+'.csv')
        hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
        with path.open(newline='') as f:
            for r in csv.DictReader(f):
                if r['case'].startswith(FULL+LOCAL) or (name in ('T1_TOPOLOGY','DATASET_MANIFEST') and r['case'].startswith('A1_')):yield r

    runs={r['case']:{k:r[k] for k in ('run_id','raw_sha256','input_commit','topology_id','cell_revision','input_family','input_sequence')}
          for r in rows('DATASET_MANIFEST')}
    network=defaultdict(list)
    for r in rows('T1_TOPOLOGY'):
        network[r['case'],r['module']].append(r)
    path=db/'TOPOLOGY_MAP.json'
    net=json.loads(path.read_bytes())['topologies']
    hashes[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    def geometry(c,m):
        bits=sorted(network[c,m],key=lambda x:int(x['bit']))
        if not bits:raise ValueError(c)
        ins=net[runs[c]['topology_id']]['instances']
        for i,b in enumerate(bits):
            ports=arr(b['ports'])
            assert len(json.loads(b['cb_inputs']))==int(b['cb_count'])
            assert all(ins[n][1]==ports[0] for n in json.loads(b['cb_inputs']))
            if i+1<len(bits):
                node=ports[3]
                chain=arr(b['carry_path'])
                assert len(chain)==int(b['route_depth'])+1
                for j,key in enumerate(chain):
                    src,dst,kind=ins[key]
                    assert src==node and kind==('CB' if j==len(chain)-1 else 'sJTL')
                    node=dst
                assert node==arr(bits[i+1]['ports'])[0]
        return dict(width=len(bits),cb_counts=[int(b['cb_count']) for b in bits],
                    carry_depths=[int(b['route_depth']) for b in bits[:-1]],
                    receivers=[b['receiver'] for b in bits])
    networks={c+'/'+m:geometry(c,m) for c,m in network}
    cases={}
    for r in rows('COUNT_WINDOWS'):
        if not r['case'].startswith(FULL):continue
        c,m,t=win(r)
        words=json.loads(runs[c]['input_sequence'])[0][int(m=='B')]
        cases[c,m,t]=dict(case=c,module=m,source=t,mask=r['mask'],weights=words,
            initial=int(r['initial_state']),expected_initial=int(r['expected_initial']),
            expected=int(r['expected_state']),observed=int(r['final_state']),read=float(r['read_source_ps']),
            established=num(r['actual_held_ps']),first_pin=num(r['first_pin_ps']),tx=r['transaction'],
            plane=r['plane'],columns=[None]*4,carry=[None]*9,read_pins=[None]*10,censored=[],j1={})
    for r in rows('ARRAY_COLUMN_CONTEXT'):
        if not r['case'].startswith(FULL):continue
        case=cases[win(r)]
        i=int(r['column'])
        weights=case['weights']
        assert r['weight_bits']=='|'.join(str((x>>i)&1) for x in weights)
        assert r['row_mask']==case['mask']
        eff=masks(weights,case['mask'])[i]
        assert eff.count('1')==int(r['expected_count'])
        ins=net[r['topology_id']]['instances']
        cb=arr(r['post_tail_path'])[-1]
        assert ins[cb][0]==r['actual_CB'] and ins[cb][-1]=='CB'
        assert arr(r['local_sjtl'])==[1,2,2,1]
        d=int(r['extra_sjtl'])
        case['columns'][i]=dict(case=r['case'],mask=eff,topology='J1221+'+str(d),extra=d,
            times=arr(r['CB_activity']),area=num(r['CB_area']),start=case['source'],end=float(r['window_end_ps']))
    for r in rows('CARRY_ROUTE_EVENTS'):
        if r['operation']=='PLANE_COUNT' and r['event_type']=='PORT_CB' and win(r) in cases:
            cases[win(r)]['carry'][int(r['bit'])]=[arr(r['cb_input_ps']),num(r['signed_area_phi0'])]
    for r in rows('T1_STATE_TRANSITIONS'):
        if r['operation']=='PLANE_COUNT' and win(r) in cases:
            if r['already_in_band']=='True':cases[win(r)]['censored'].append(int(r['bit']))
    for r in rows('READ_EVENTS'):
        if r['module'] in ('A','B') and r['case'].startswith(FULL):
            key=r['case'],r['module'],float(r['trigger_ps'])
            for t in (180,200):
                k=key[0],key[1],key[2]-t
                if k in cases and cases[k]['read']==key[2]:
                    cases[k]['read_pins'][int(r['bit'])]=num(r['read_start_ps'])
    local={}
    for r in rows('CT_WINDOWS'):
        c=r['case']
        if not c.startswith(LOCAL):continue
        s,d,k=json.loads(r['input_sequence'])
        local[c]=dict(case=c,s=s,data=d,carry=k,j1=arr(r['J1_ps']),j11=arr(r['J11_ps']),
                      final=int(r['final_B1']),j2=None,j22=None,main={})
    for r in rows('CARRY_GENERATION_EVENTS'):
        if r['event_type']!='J1_J11':continue
        if r['operation']=='PLANE_COUNT' and win(r) in cases:
            cases[win(r)]['j1'][r['bit']]=arr(r['j1_candidates'])
        if r['case'] in local and r['operation']=='COUNT' and r['bit']=='2':
            local[r['case']].update(j2=arr(r['j1_candidates']),j22=arr(r['j11_candidates']))
    for r in rows('T1_COLLISION_EVENTS'):
        if r['case'] in local and r['operation']=='COUNT' and r['bit']=='1':
            local[r['case']]['main']={k:num(r[k+'_main_ps']) for k in 'DC'}
    for x in cases.values():
        assert all(z is not None for z in x['columns']+x['carry']+x['read_pins'])
        assert x['expected_initial']+sum(w for w,b in zip(x['weights'],x['mask']) if b=='1')==x['expected']
    return dict(hashes=hashes,runs=runs,networks=networks,counts=list(cases.values()),local=list(local.values()))


def configuration(data,x,mode):
    g=data['networks'][x['case']+'/'+x['module']]
    cfg=dict(g,initial=x['initial'],count_ps=x['source'],module=x['module'],loads=['LOCAL_PROXY']*10,
             controls={'read':x['read']})
    if mode=='A':
        if any(screen_column(z)!='INCLUDED' for z in x['columns']):
            raise LookupError('replay columns fail engineering screen')
        cfg['replay_peaks']=[z['times'] for z in x['columns']]
    elif mode=='B':
        cfg.update(row_mask=x['mask'],weights=x['weights'],extra_sjtl=[z['extra'] for z in x['columns']])
    else:raise ValueError('A or B')
    return cfg


def load(db=None):
    if db:return snapshot(Path(db))
    return json.loads((HERE/'reference.json').read_text())
