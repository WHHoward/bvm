"""Fixed A1 reducer contract. No solve, metrics or thresholds here."""
import csv
from vault import A1_STATES, need

PAIRS = ((207,900),(900,900),(511,513),(900,0))
STARTS = (400,2200,4000,5800)
STOP = 7600


def source_times():
    loads = {f'LOAD_{bank}_B{i}':[s for s,pair in zip(STARTS,PAIRS) if pair[j]>>i&1]
             for j,bank in enumerate('AB') for i in range(10)}
    for ctrl,dt in [('SAMPLE_A',500),('SAMPLE_B',900),('READ',1300)]:
        loads[ctrl]=[s+dt for s in STARTS]
    return loads


def check_case(case, manifest, header, pages, spec):
    need(manifest['dt_ps']==0.01 and manifest['stop_ps']==STOP and manifest['JJ']==666,'A1_DECK')
    need(manifest['counts']==dict(T1=11,THmitll_DFF=20,jtl2=84,dcsfq2=51,sJTL=24,CB=30),'A1_COUNTS')
    need(manifest['operands']==[list(p) for p in PAIRS],'A1_OPERANDS')
    events=list(csv.DictReader((case/'EVENT_INDEX.csv').read_text().splitlines()))
    need(len(events)==16,'A1_EVENTS')
    for i,e in enumerate(events):
        g,j=divmod(i,4)
        t=STARTS[g]+[0,500,900,1300][j]
        end=t+[500,400,400,500][j]
        need(e['action']==['LOAD_AB','SAMPLE_A','SAMPLE_B','READ'][j]
             and [int(e[k]) for k in ('source_start_ps','end_ps_exclusive',
                                      'checkpoint_start_ps','checkpoint_end_ps_exclusive')]==[t,end,end-40,end-10],
             'A1_TIMING')
    src=(case/'stimulus.inc').read_text().splitlines()
    need(len(src)==56 and len(set(s.split()[0] for s in src))==56,'A1_DRIVES')
    for name,times in source_times().items():
        knots=''.join(f' {t}p 0 {t+1}p 1.2m {t+3}p 1.2m {t+4}p 0' for t in times)
        need(f'V_{name} SRC_{name} 0 PWL(0 0{knots} {STOP}p 0)' in src,'A1_PULSE')
    for i in range(11):
        for b in range(1,4):
            node=f'BIAS{b}_B{i}'
            need(f'V_{node} {node} 0 PWL(0 0 10p 1.8m {STOP}p 1.8m)' in src,'A1_BIAS')
    need(all('V('+s.split()[1]+')' in header for s in src),'A1_DRIVE_PROBES')
    expected=[s+'.html' for s in A1_STATES]
    for page,(dev,ind,width) in zip(expected,[('XDA','L3',10),('XDB','L3',10),('XT1','L9',11)]):
        need(spec[page]['signals']==[f'I({ind}|{dev}_B{i})' for i in range(width)],'A1_STATES')
    for g,t in enumerate(STARTS,1):
        for tag,node,ref in [('input','T1_I',[]),('carry','C',['V(OVF_OUT)']),('out','OUT',['V(READ_B0)'])]:
            page=f'res_{tag}_g{g}.html'
            expected.append(page)
            signals=[f'V({node}_B{i})' for i in range(11)]+ref
            lo=t+(1240 if tag=='out' else 440)
            need(spec[page]['signals']==signals and spec[page]['window_ps']==[lo,t+1460]
                 and spec[page]['y_group']==tag and not spec[page].get('merge_exact_plateaus'),'A1_PLOTS')
    need(pages==expected,'A1_PAGES')
