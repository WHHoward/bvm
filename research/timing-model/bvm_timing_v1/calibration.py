"""Physical endpoint pairing. No predicted arrival or failure label participates in selection."""
import csv
import json
import hashlib
import re
from collections import defaultdict, Counter
from statistics import median, mean, pstdev
from bvm_timing_v0.history import DB, arr, num, load, quantile, screen_column, build_lut
from bvm_timing_v0.model import parameters, ps, route
from bvm_timing_v0.validation import put

BASE = 'b40add4a7b248bbad169af921cbd6ce6f895cc0b'
P = parameters()
B0, LOW, HIGH = 'LOCAL_B0_SINGLE_CB', 'LOCAL_B1_B3_THREE_CB', 'LOCAL_HIGH_TWO_CB'
MIN_N, MIN_RUNS = 8, 2


def family(x):
    return x['family']


def describe(values):
    if not values:
        return dict(n=0)
    return dict(n=len(values), mean=ps(mean(values)), median=ps(median(values)),
                std=ps(pstdev(values)), minimum=min(values), maximum=max(values),
                p05=quantile(values,.05), p95=quantile(values,.95))


def support(group):
    return len(group)>=MIN_N and len({r['case'] for r in group})>=MIN_RUNS


def rows(name):
    with (DB/(name+'.csv')).open(newline='') as f:
        yield from csv.DictReader(f)


def topology(data):
    geo=json.loads((DB/'TOPOLOGY_MAP.json').read_text())['topologies']
    records=[]
    for r in rows('T1_TOPOLOGY'):
        c,m=r['case'],r['module']
        if c not in data['runs']:continue
        meta=data['runs'][c]
        assert r['topology_id']==meta['topology_id']
        ins=geo[r['topology_id']]['instances']
        x=r['target_signal']
        i=int(r['bit'])
        pins=arr(r['ports'])
        assert ins[x]==pins+['T1']
        fan=arr(r['drivers'])
        cb=[q for q in fan if ins[q][-1]=='CB']
        assert len(cb)==int(r['cb_count']) and all(ins[q][1]==pins[0] for q in fan)
        path=arr(r['carry_path'])
        node=pins[3]
        for key in path:
            assert ins[key][0]==node
            node=ins[key][1]
        depth=sum(ins[key][-1]=='sJTL' for key in path)
        assert depth==int(r['route_depth'])
        if m=='Reducer':
            label='REDUCER'
        elif c.startswith('CT'):
            if i==2:label='CT_B2'
            elif len(cb)==1 and any(ins[q][-1]=='sJTL' for q in fan):label='DIRECT'
            elif len(cb)==3:label='CT15'
            elif len(cb)==2:label='CT17' if r['receiver']=='12_OHM' else 'CT16'
            else:raise ValueError(c)
        else:
            label=B0 if i==0 else LOW if i<=3 else HIGH
            assert len(cb)==(1 if i==0 else 3 if i<=3 else 2)
            assert len(arr(r['shift_cb']))==int(i!=0)
            assert r['receiver'] in ins and ins[r['receiver']][-1]=='jtl2'
            if i<9:
                dest=ins['XL'+m+'_T1_B'+str(i+1)][0]
                assert node==dest and len(path)==depth+1 and ins[path[-1]][-1]=='CB'
        records.append(dict(case=c,module=m,bit=i,load=label,revision=meta['cell_revision'],
                            topology=r['topology_id'],drivers=fan,cb=len(cb),downstream=r['receiver'],
                            output_load=r['loads'],path=path,depth=depth))
    return records


def snapshot():
    data=load()
    for x in data['counts']:
        x['family']=data['runs'][x['case']]['input_family']
        x['network']=data['networks'][x['case']+'/'+x['module']]
    return data


def database():
    data=snapshot()
    for f,h in data['hashes'].items():
        assert hashlib.sha256((DB/f).read_bytes()).hexdigest()==h,f
    configs=topology(data)
    index={}
    for x in data['counts']:
        c,m=x['case'],x['module']
        x['ports']={}
        x['phase_ok']={}
        index[c,m,x['source']]=x
    assert len(index)==240
    for name in ['CARRY_GENERATION_EVENTS','JUNCTION_ACTIVITY']:
        for r in rows(name):
            if r['operation']!='PLANE_COUNT':continue
            key=(r['case'],r['module'],float(r['trigger_ps']))
            if key not in index:continue
            x=index[key]
            if name=='JUNCTION_ACTIVITY':
                # The extraction window can have been opened while processing the lower bit.
                hit=re.fullmatch(r'P\(B_J1\|XL([AB])_T1_B(\d+)\)',r['target_signal'])
                if hit and hit[1]==x['module']:
                    i=int(hit[2])
                    assert arr(r['positive_ps'])==x['j1'][str(i)]
                    x['phase_ok'][i]=r['consistent']=='True'
            elif r['event_type']=='J1_J11':
                x['ports'][int(r['bit'])]=(arr(r['carry_peaks']),num(r['signed_area_phi0']))
    return data,configs


def valid(seq,area):
    if seq is None or area is None:return 'NOT_PROBED'
    if abs(len(seq)-area)>.2:return 'AREA_OR_MULTIPLE_PEAKS'
    if any(b<=a for a,b in zip(seq,seq[1:])):return 'NONUNIQUE'
    return ''


def stages(x):
    # COUNT only. Trigger parity uses the actual state before the slot.
    result=[]
    for i in range(4):
        depth=x['network']['carry_depths'][i]
        load=B0 if i==0 else LOW
        base=dict(case=x['case'],family=x['family'],module=x['module'],start=x['source'],
                  bit=i,depth=depth,load=load)
        z=x['columns'][i]
        inp=x['carry'][i-1] if i else ([],0)
        out=x['carry'][i]
        port=x['ports'][i]
        phase=x['j1'][str(i)]
        inputs=sorted([(t,'Data') for t in z['times']]+[(t,'Carry') for t in inp[0] or []])
        bad=valid(*inp) or ('' if screen_column(z)=='INCLUDED' else 'COLUMN')
        if any(a[0]==b[0] for a,b in zip(inputs,inputs[1:])):bad='ORDER_TIE'
        jbad='NOT_PROBED' if phase is None else ('PHASE_OR_COUNT' if not x['phase_ok'].get(i) or
             len(inputs)!=len(phase) or any(t>=u for (t,_),u in zip(inputs,phase)) else '')
        initial=(x['initial']>>i)&1
        count=(initial+len(inputs))//2
        def check(pair):
            return valid(*pair) or ('COUNT_MISMATCH' if len(pair[0])!=count else '')
        cbad=check(out)
        pbad=check(port)
        def add(stage,a,b,reason,nominal=None):
            if not reason and (a is None or b is None or b<=a):reason='ORDER'
            dt=ps(b-a) if not reason else None
            result.append(dict(**context,stage=stage,source_ps=a,target_ps=b,observed=dt,v0=nominal,
                          v0_local_error=ps(nominal-dt) if dt is not None and nominal is not None else None,
                          excluded=reason or 'NO'))
        for j,(t,branch) in enumerate(inputs):
            state=(initial+j)%2
            gap=ps(t-inputs[j-1][0]) if j else None
            context=dict(base,branch=branch,ordinal=j,state=state,previous_gap=gap,
                         density='single' if len(inputs)==1 else 'train',input_ps=t)
            j1=phase[j] if not jbad else None
            add('CB_J1',t,j1,bad or jbad,P['params']['CT15']['value'][state])
            if not state:continue
            k=(initial+j)//2
            context['carry_index']=k
            dst=out[0][k] if not cbad else None
            co=port[0][k] if not pbad else None
            dt=route(depth,P)
            reason=bad or cbad or (jbad if i>0 else '')
            add('CB_NEXT_CB',t,dst,reason,ps(5.7+6+dt))
            add('J1_NEXT_CB',j1,dst,bad or jbad or cbad,ps(6+dt))
            add('CB_PORT',t,co,bad or pbad or (jbad if i>0 else ''))
            add('PORT_NEXT_CB',co,dst,bad or pbad or cbad)
            add('J1_J11',j1,None,'J11_NOT_PROBED',6)
            add('J11_NEXT_CB',None,dst,'J11_NOT_PROBED',dt)
    return result


def groups(r):
    # Regress only endpoint combinations. Remove the known depth term before pooling.
    stage=r['stage']
    if stage=='CB_J1' and r['load']==LOW:
        yield 'rx/%s/%s'%(r['state'],r['branch'])
        yield 'rx/%s'%r['state']
    if stage=='CB_NEXT_CB' and r['load']==B0:yield 'B0_combo'
    if stage=='J1_NEXT_CB' and r['load']==LOW:
        yield 'low_combo/'+r['branch']
        yield 'low_combo'


def fit(samples,fold):
    buckets=defaultdict(list)
    config={}
    detail=[]
    for r in samples:
        for key in groups(r):buckets[key].append(r)
        buckets['diagnostic/%s/%s/%s/S%s/%s/N%s'%(r['stage'],r['load'],r['branch'],r['state'],
                                                  r['density'],r['depth'])].append(r)
    for key,items in sorted(buckets.items()):
        usable=[r for r in items if r['excluded']=='NO']
        norm='combo' in key and not key.startswith('diagnostic')
        vals=[ps(r['observed']-(route(r['depth'],P) if norm else 0)) for r in usable]
        apply=support(usable) and not key.startswith('diagnostic')
        if apply:config[key]=ps(median(vals))
        detail.append(dict(fold=fold,key=key,load=items[0]['load'],stage=items[0]['stage'],
             normalized_by_route=norm,selected=apply,value=config.get(key),runs=len({r['case'] for r in usable}),
             families=len({r['family'] for r in usable}),sources=sorted({r['case'] for r in usable}),
             exclusion=dict(Counter(r['excluded'] for r in items if r['excluded']!='NO')),
             status='CANDIDATE' if apply else 'DIAGNOSTIC_ONLY',**describe(vals)))
    return config,detail


def route_controls():
    # Held separate from full-array coefficients. CT controls are not test-family observations.
    by=defaultdict(list)
    refs=defaultdict(list)
    for r in rows('JTL_EVENTS'):
        if (r['case'].startswith(('CT12','CT13','CT14')) and r['operation']=='COUNT'
                and r['matching_status']=='CONFIRMED' and r['event_type'] in ('J11_sJTL','sJTL_sJTL','sJTL_CB')):
            by[r['event_type']].append(float(r['delay_ps']))
    for r in rows('CARRY_ROUTE_EVENTS'):
        if (r['case'].startswith(('CT12','CT13','CT14')) and r['operation']=='COUNT'
                and r['event_type']=='PORT_CB' and r['bit']=='1'):
            pts=arr(r['cb_input_ps'])
            if not valid(pts,num(r['signed_area_phi0'])):
                refs[r['case']]=pts
    spans=defaultdict(list)
    for r in rows('CARRY_GENERATION_EVENTS'):
        if r['case'] in refs and r['operation']=='COUNT' and r['event_type']=='J1_J11' and r['bit']=='1' and r['matching_status']=='CONFIRMED':
            seq=arr(r['j11_candidates'])
            pts=refs[r['case']]
            if len(pts)==len(seq) and all(b>a for a,b in zip(seq,pts)):
                spans[r['case']]=[ps(b-a) for a,b in zip(seq,pts)]
    vals=[t for seq in spans.values() for t in seq]
    stage=median(by['J11_sJTL'])+5*median(by['sJTL_sJTL'])+median(by['sJTL_CB'])
    return dict(scope='CT12-14 only, six sJTL, descriptive backtest',depth=6,
                linear='UNKNOWN: only one depth with both J11 and CB measurements',
                stages={k:describe(v) for k,v in by.items()},runs=spans,
                models=[dict(name=name,value=z,**describe([ps(z-t) for t in vals]),
                             mae=ps(mean(abs(z-t) for t in vals))) for name,z in
                        [('V0',route(6,P)),('component_medians',ps(stage)),('depth_median',median(vals))]])

def shift_controls(data):
    # Independent SHIFT-only evidence. Not a coefficient for a COUNT input.
    signals={}
    for name in ['VOLTAGE_ACTIVITY','JUNCTION_ACTIVITY']:
        for r in rows(name):
            if r['operation']=='SHIFT' and r['case'] in data['runs']:
                signals[r['case'],r['trigger_ps'],r['target_signal']]=r
    items=[]
    for r in rows('D2FF_SHIFT_EVENTS'):
        c=r['case']
        if c not in data['runs'] or int(r['bit'])>=3:continue
        i=int(r['bit'])+1
        tx=r['trigger_ps']
        pre=r['pre_CB']
        q=signals.get((c,tx,'P(B_J1|XL'+r['module']+'_T1_B'+str(i)+')'))
        v=signals.get((c,tx,'V('+pre+')'))
        pts=arr(r['pre_CB_activity'])
        end=arr(q['positive_ps']) if q else None
        reason=valid(pts,num(v['signed_area_phi0']) if v else None)
        if not reason:
            if not q:reason='J1_NOT_PROBED'
            elif not pts and not end:reason='SILENT'
            elif len(pts)!=1 or len(end)!=1 or q['consistent']!='True' or end[0]<=pts[0]:
                reason='AMBIGUOUS'
        items.append(dict(case=c,start=tx,module=r['module'],bit=i,source=pre,
                          state=json.loads(r['destination_state'])['initial_state'],
                          CB=pts,J1=end,reason=reason or 'DIAGNOSTIC_ONLY',
                          delay=ps(end[0]-pts[0]) if not reason else None))
    return items
