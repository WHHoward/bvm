"""Exact approvals for A3 schedules on the frozen A2 dual-Local netlist."""
import csv
import json

from a2_dot8 import CELLS
from vault import A1_STATES, A3, need, sha

MODEL = 'eb974b40059423d82cf608d8cfaa92e4bbca4b21'
BASELINE = '3667d58861d84ad6247e3be4d7bfb70690f5e06d'
# Independently exported, absolute-time records before each solve.
PINS = ('6634cdb5e33190e958ae0954971362e1d3f6dca8f09725acf23dd70ccea90ec9',
        'ee2f54e2aeaa1d92ab1bd2cece39040fb68f81a13972dccb7d5e2e9eae6700da',
        '219c4078cfa2202626dca3478502c4c164f54c4acb192b07fdb66198d631f381')
DRIVES = ('ec6a1a119e200af692997593192ed72245bb5ca4225c8465c67d7faad15c66d8',
          '1e9c9a1e1299fe0d10cd5632499a2710c75f3afb057c326e0883d76baa4227e9',
          '04327f440d07cf512fd8c07c9da3faeb0895f1c3ebc7d80f47f2fe91ed537cd7')
DENSE = 'A3_S2_SEQ1800_0_1440_0'
DENSE_PARENT = '2a270c65b14434ece41d20b19d36b8b03f438d05'
WEIGHTS = [[15]*4, [3,6,9,12]]
X = [[[15]*4, [10,6,9,5]], [[9]*4, [15]*4], [[15]*4, [10,6,9,5]]]
STATES = [s+'.html' for s in A1_STATES]
PAGES = STATES + ['res_first.html','res_second.html','res_third.html']


def events(pred):
    """One local or reduction state per row. A SAMPLE and its ACCEPT share a source."""
    weights, inputs = (pred['weights'],pred['inputs']) if pred['case']==DENSE else (WEIGHTS,X)
    slots = pred['slots']
    order = {}
    rows = []
    by_module = {}
    for tx, module, op, t, end, mask in slots:
        key = tx,module
        state = order.setdefault(key, [0,0,0])
        t1,d2,result = state
        name,sep,plane = op.partition('_P')
        bit = 'P'+plane if sep else ''
        side = module[-1] if module.startswith('Local') else 'R'
        label = {'COUNT':'PLANE_COUNT', 'READ':'READ_T1', 'REDUCE_READ':'READ',
                 'SAMPLE_A':'SAMPLE','SAMPLE_B':'SAMPLE','ACCEPT_A':'SAMPLE','ACCEPT_B':'SAMPLE'}.get(name,name)
        word = pred['transactions'][tx-1]
        handoff = out = contribution = ''
        if side in 'AB':
            k = 'AB'.index(side)
            if name == 'COUNT':
                actual = ''.join(str((v >> int(plane)) & 1) for v in inputs[tx-1][k])
                need(mask == actual, 'A3_MASK')
                contribution = sum(w for w,b in zip(weights[k],mask) if b == '1')
                t1 += contribution
            elif name == 'READ':
                d2,t1 = t1,0
            elif name == 'SHIFT':
                t1,d2 = 2*d2,0
            elif name == 'DONE':
                result,d2 = d2,0
            else:
                need(name == 'SAMPLE_'+side and result == word['expected_'+side], 'A3_PAIR')
                handoff,result = result,0
            need(max(t1,d2,result)<1024, 'A3_LOCAL_WIDTH')
            red = ''
        else:
            need(module == 'Reducer', 'A3_MODULE')
            if name in ('ACCEPT_A','ACCEPT_B'):
                handoff = word['expected_'+name[-1]]
                t1 += handoff
            else:
                need(name=='REDUCE_READ' and t1 == word['expected_OUT'] < 2048, 'A3_SUM')
                out,t1 = t1,0
            red = t1
        state[:] = [t1,d2,result]
        role = bit or (op[-1] if name.startswith('ACCEPT_') else 'OUT' if side=='R' else side)
        row = dict(case=pred['case'], event=len(rows)+1, transaction=tx, module=module,
                   operation=label, action=op, plane=bit, entry=side+str(tx), role=role,
                   source_start_ps=t, end_ps_exclusive=end, next_related_ps='',
                   checkpoint_start_ps=end-40, checkpoint_end_ps_exclusive=end-10,
                   hold_check_start_ps='', hold_check_end_ps_exclusive='',
                   SE_R0_to_R3=mask, expected_plane_sum=contribution,
                   expected_T1=t1 if side!='R' else '', expected_D2=d2 if side!='R' else '',
                   expected_RESULT=result if side!='R' else '', expected_handoff=handoff,
                   expected_REDUCER=red, expected_OUT=out, expected_spill_or_overflow=0,
                   observed_state='', observed_OUT='', measured_pin_time_ps='',
                   physical_review='PENDING', simulation_stop_ps=pred['transactions'][-1]['release_ps'])
        rows.append(row)
        by_module.setdefault(module,[]).append(row)
    for group in by_module.values():
        for i,row in enumerate(group):
            nxt = group[i+1]['source_start_ps'] if i+1<len(group) else row['simulation_stop_ps']
            need(row['source_start_ps'] < row['checkpoint_start_ps'] < row['end_ps_exclusive'] <= nxt,
                 'A3_MODULE_OVERLAP')
            row['next_related_ps'] = nxt
            if nxt > row['end_ps_exclusive']:
                row['hold_check_start_ps'],row['hold_check_end_ps_exclusive'] = nxt-40,nxt-10
    need(len(rows)==29*len(inputs) and all(s==[0,0,0] for s in order.values()),'A3_THEORY')
    return rows


def audit_pwl(text, pred):
    """Extract each actual rising edge. Zero masks occupy a slot without an edge."""
    observed = {}
    for line in text.splitlines():
        name = line.split()[0]
        if not name.startswith('I_SE_') and not (name.startswith('V_') and 'BIAS' not in name):
            continue
        words = line.split('PWL(')[1].split(')')[0].split()
        t = [int(w.rstrip('p')) for w in words[::2]]
        a = words[1::2]
        need(len(t)==len(a) and all(u<v for u,v in zip(t,t[1:])), 'A3_MONOTONE_PWL')
        observed[name] = [t[j] for j in range(len(a)-1) if a[j]=='0' and a[j+1]!='0']
    expected = {f'I_SE_{x}_R{i}':[] for x in 'AB' for i in range(4)}
    for tx, module, op, t, end, mask in pred['slots']:
        if module=='Reducer':
            if op=='REDUCE_READ':
                expected.setdefault('V_REDUCE_READ',[]).append(t)
            continue
        side = module[-1]
        if op.startswith('COUNT_'):
            for i,enable in enumerate(mask):
                if enable=='1':
                    expected[f'I_SE_{side}_R{i}'].append(t)
        else:
            expected.setdefault('V_'+op.split('_')[0]+'_'+side,[]).append(t)
    need(observed==expected, 'A3_MODEL_SOURCE_MISMATCH')
    return observed


def check_case(case, m, header, pages, spec):
    i = A3.index(case.name)
    stop = (6900,6100,7630)[i]
    dense = case.name==DENSE
    expected = [1800,0,1440,0] if dense else [1107,990,1107]
    weights = [[15]*4,[15]*4] if dense else WEIGHTS
    data = (case/'PREDICTION.json').read_bytes()
    pred = json.loads(data)
    need(sha(data)==PINS[i] and pred['model_commit']==MODEL and pred==m['prediction'], 'A3_PREDICTION')
    need(m['dt_ps']==0.01 and m['stop_ps']==stop and m['JJ']==1780 and m['counts']==CELLS and
         m['weights']==weights and m['expected_result_sequence']==expected and
         m['event_count']==29*len(expected) and m['physical_review']=='PENDING', 'A3_CASE')
    src = json.loads((case/'SOURCE_MANIFEST.json').read_bytes())
    sources = {f:v['sha256'] for f,v in src['sources'].items()}
    need(sha(json.dumps(sources,sort_keys=True).encode()) ==
         'b50154bf849791410a422b6ef0b298b175e8d2c71b817f01cf39e8c9b7ac1228', 'A3_CELLS')
    need(src['baseline_commit']==(DENSE_PARENT if dense else BASELINE) and src['model_commit']==MODEL and
         src['preregistration_sha256']['PREDICTION.json']==PINS[i], 'A3_PROVENANCE')
    need(set(src['preregistration_sha256'])=={'PREDICTION.json','PREFLIGHT.md','experiment.yaml'},'A3_PREREG')
    for f,h in src['preregistration_sha256'].items():
        need(f in ('PREDICTION.json','PREFLIGHT.md','experiment.yaml') and sha((case/f).read_bytes())==h,
             'A3_PREREGISTRATION')
    deck = (case/'deck.cir').read_bytes()
    tran = f'.tran 0.01p {stop}p 0 0.01p 0'.encode()
    need(deck.count(tran)==1 and sha(deck.replace(tran,b'.tran 0.01p 5680p 0 0.01p 0')) ==
         '965b702f211e30691667f3b764ac0819b35d17e72118ddad9a04aec4f91dcdfc', 'A3_DECK')
    write_pin = ('292df127f069d5603e47fc44f461e12a147e9e11221677ba71899ac792737b19' if dense else
                 '02f62f15100cb1020205effebc51f001999631986b4411bdaf4cd0e772fa8146')
    need(sha((case/'WRITE_INDEX.csv').read_bytes())==write_pin,'A3_WRITE')
    need(len(header)==325 and header[1:]==[l.split()[1] for l in deck.decode().splitlines()
                                             if l.startswith('.print ')], 'A3_PROBES')
    need(sha((case/'stimulus.inc').read_bytes())==DRIVES[i], 'A3_EXACT_PWL')
    need(audit_pwl((case/'stimulus.inc').read_text(), pred)==m['pwl_rising_ps'], 'A3_SOURCES')
    actual = list(csv.DictReader((case/'EVENT_INDEX.csv').read_text().splitlines()))
    need(actual==[{k:str(v) for k,v in row.items()} for row in events(pred)], 'A3_WINDOWS')
    need(pages==(PAGES+['res_fourth.html'] if dense else PAGES), 'A3_PAGES')
    for f,x,coil,n,bank in zip(STATES,('XLA_RESULT','XLB_RESULT','XT1'),('L3','L3','L9'),
                               (10,10,11),('LocalA','LocalB','Reducer')):
        g=spec[f]
        need(g['signals']==[f'I({coil}|{x}_B{b})' for b in range(n)] and g['a3_markers']==bank
             and g['y_group']==('reducer' if bank=='Reducer' else 'local_result'), 'A3_STATES')
    for f,word in zip(pages[3:],pred['transactions']):
        g=spec[f]
        t=word['read_ps']
        need(g['signals']==[f'V(OUT_B{b})' for b in range(11)]+['V(REDUCE_READ_B0)'] and
             g['window_ps']==[t-60,t+60] and g['y_group']=='outputs' and g['a3_markers']=='all'
             and not g.get('merge_exact_plateaus'), 'A3_OUT')
    return PINS[i]


def markers(table, dest, selector):
    """Project labels only. Preserve the complete event table and all samples."""
    with table.open() as f:
        rows=list(csv.DictReader(f))
    selected={}
    for e in rows:
        if selector!='all' and selector!=e['module']:
            continue
        if selector=='all' and e['action'].startswith('ACCEPT_'):
            continue
        t=e['source_start_ps']
        if t in selected:
            need(e['action']==selected[t]['action'] and e['transaction']==selected[t]['transaction'],
                 'A3_CONCURRENT_MARKER')
            selected[t]['entry']='AB'+e['transaction']
        else:
            selected[t]=dict(e)
        if e['SE_R0_to_R3']=='0000':
            selected[t]['role']=e['plane']+' '+e['module'][-1]+' off'
    with dest.open('x',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(selected.values())
    return dest
