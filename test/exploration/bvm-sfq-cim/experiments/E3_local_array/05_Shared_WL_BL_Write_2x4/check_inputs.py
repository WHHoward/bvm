"""Independent static gate for the eight registered 2x4 decks. No solver invocation."""
import csv
import json
import re
from pathlib import Path
import sys
import yaml

BATCH=Path(__file__).resolve().parent
ROOT=BATCH.parents[2]
sys.path.insert(0,str(ROOT/'scripts'))
from cim import check_frozen, load, sha, REPO

PLUS=['0000/0000','1000/0000','1100/0000','1000/0000','1000/1000','1000/0000','1000/0100','1000/0000']
MINUS=['1111/1111','0111/1111','0011/1111','0111/1111','0111/0111','0111/1111','0111/1011','0111/1111']
STEPS={'S00':('0',['IDLE']), 'S11':('1',['IDLE']), 'W01':('0',['A1']), 'W10':('1',['A0']),
       'W00':('0',['A0']), 'W11':('1',['A1']), 'P_PLUS':('0','A1 B1 B0 C1 C0 D1 D0'.split()),
       'P_MINUS':('1','A0 B0 B1 C0 C1 D0 D1'.split())}
PINS={'A':(0,0),'B':(0,1),'C':(1,0),'D':(1,1)}

def audit(row):
    case=row['case']
    run=ROOT/'runs'/row['id']
    cfg,signals,hashes=check_frozen(run)
    init,ops=STEPS[case]
    stop=1015 if len(ops)==7 else 415
    buspins=[f'{pin}_{axis}{i}' for pin,axis,n in [('WL','R',2),('BL','C',4),('SE','R',2)] for i in range(n)]
    topo=[]
    cells=[f'R{r}C{c}' for r in range(2) for c in range(4)]
    for r in range(2):
        for c in range(4):
            cell=f'R{r}C{c}'
            topo.extend([f'XBVM_{cell} WL_R{r} BL_C{c} SE_R{r} SL_{cell} BVM',
                         f'XBQ_{cell} SL_{cell} OUT_{cell} BQ', f'R_TERM_{cell} OUT_{cell} 0 2'])
    deck=(run/'deck.cir').read_text().splitlines()
    src=yaml.safe_load((ROOT/'BVM_STAGE_BASELINE.yaml').read_text())['frozen_sources']
    paths=['sources_frozen/'+Path(src[k]['path']).name for k in ('jj_model','bvm','qb')]
    assert all(sha(REPO/src[k]['path'])==hashes[p]==src[k]['sha256'] for k,p in zip(('jj_model','bvm','qb'),paths))
    active=[x for x in deck if x and not x.startswith(('*','.print '))]
    assert active==[*(f'.include {p}' for p in paths),'.include stimulus.inc',*topo,f'.tran 0.01p {stop}p','.end']
    assert len(signals)==len(set(signals))==264 and [x[7:] for x in deck if x.startswith('.print ')]==signals
    events=load(run/'event_schedule.json')['events']
    assert [e['label'] for e in events]==['INIT'+init,*ops,'READ_R0','READ_R1']
    assert [e['start_ps'] for e in events]==[15,*[115+100*i for i in range(len(ops))],stop-200,stop-100]
    bits=[list(init*4),list(init*4)]
    expected={p:[('0','0')] for p in buspins}
    for e in events:
        label=e['label']; t=e['start_ps']
        assert e['pre_ps']==[t-15,t-5] and e['post_ps']==[t+40,t+80]
        sources={}
        if label.startswith('INIT'):
            sources={p:(1 if init=='1' else -1)*(400 if p.startswith('WL') else 200) for p in buspins if not p.startswith('SE')}
        elif label.startswith('READ'):
            sources={'SE_'+label[-2:]:460}
            assert e['read_window_ps']==[t,t+100]
        elif label!='IDLE':
            r,c=PINS[label[0]]; bits[r][c]=label[1]
            sign=1 if label[1]=='1' else -1
            sources={f'WL_R{r}':sign*400,f'BL_C{c}':sign*200}
        assert e['source_uA']==sources and e['expected_rows']==[''.join(x) for x in bits]
        for p,amp in sources.items():
            edge=6 if p.startswith('SE') else 10
            expected[p].extend([(f'{t}p','0'),(f'{t+1}p',f'{amp}u'),(f'{t+edge}p',f'{amp}u'),(f'{t+edge+1}p','0')])
    if len(ops)==7: assert ['/'.join(e['expected_rows']) for e in events[:8]]==(PLUS if init=='0' else MINUS)
    stimuli=(run/'stimulus.inc').read_text().splitlines()
    assert len(stimuli)==8
    for p in buspins:
        pts=expected[p]+[(f'{stop}p','0')]
        assert f"I_{p} 0 {p} PWL("+ ' '.join(f'{t} {i}' for t,i in pts)+')' in stimuli
    models={}
    for key in ('bvm','qb'):
        content=(REPO/src[key]['path']).read_text().splitlines()
        ports=next(line.split()[2:] for line in content if line.lower().startswith('.subckt'))
        devices={v[0].upper():v[1:3] for line in content if (v:=line.split()) and v[0][0] in 'BLR'}
        models[key]=(ports,devices)
    pins={}
    for line in topo:
        if line.startswith('X'):
            inst,*nodes,model=line.split()
            ports,devs=models['bvm' if model=='BVM' else 'qb']
            pins[inst]=(dict(zip(ports,nodes,strict=True)),devs)
    with (run/'probe_manifest.csv').open() as f:
        for p in csv.DictReader(f):
            kind,arg=re.fullmatch(r'([IVP])\((.+)\)',p['signal']).groups()
            if '|' in arg:
                device,inst=arg.split('|')
                ports,devs=pins[inst]
                ends=[ports.get(n,'0' if n=='0' else f'{n}|{inst}') for n in devs[device]]
            elif kind=='V':
                assert arg in buspins+[prefix+c for c in cells for prefix in ('SL_','OUT_')]
                ends=[arg,'0']
            else:
                assert arg.removeprefix('I_') in buspins
                ends=['0',arg[2:]]
            assert ends==[p['positive_from'],p['negative_to']] and p['unit']=={'I':'A','V':'V','P':'rad'}[kind]
    assert not any((run/n).exists() for n in ('raw.csv','run.log','.attempt.lock'))
    return row['id']

if __name__=='__main__':
    spec=yaml.safe_load((BATCH/'experiment.yaml').read_text())
    assert set(STEPS)=={e['case'] for e in spec['run_matrix']} and len(spec['run_matrix'])==8
    for entry in spec['run_matrix']: print(audit(entry),'STATIC PASS')
