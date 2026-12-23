"""Preflight for the two authorized A2 dual-Local cases only."""
import csv
from collections import Counter
from vault import A2, A1_STATES, need

TIMES = (400,580,670,760,940,1030,1120,1300,1390,1480,1660,1750,1840,2240,2640)
OPS = ('COUNT','READ','SHIFT')*3 + ('COUNT','READ','DONE','SAMPLE_A','SAMPLE_B','REDUCE_READ')
CELLS = dict(BVM=32,BQ=32,sJTL=118,CB=98,T1=31,jtl2=188,D2FF_FIG11_PROTO=20,THmitll_DFF=20,dcsfq2=51)


def check_case(case, m, header, pages, spec):
    n = A2.index(case.name)+1
    stop = 400+2640*n
    expected = [1800] if n==1 else [1107,990]
    need(m['dt_ps']==0.01 and m['stop_ps']==stop and m['JJ']==1780 and m['counts']==CELLS,'A2_COUNTS')
    need(m['expected_result_sequence']==expected and len(header)==325,'A2_HEADER')
    events = list(csv.DictReader((case/'EVENT_INDEX.csv').read_text().splitlines()))
    need(len(events)==n*15,'A2_EVENTS')
    times = [t+2640*j for j in range(n) for t in TIMES]
    for i,(e,t,end) in enumerate(zip(events,times,times[1:]+[stop])):
        need(e['action']==OPS[i%15] and
             [int(e[k]) for k in ('source_start_ps','end_ps_exclusive',
                                  'checkpoint_start_ps','checkpoint_end_ps_exclusive')]==[t,end,end-40,end-10],
             'A2_TIMING')
    deck = [r.split() for r in (case/'deck.cir').read_text().splitlines() if r.startswith(('X','R'))]
    need(Counter(r[-1] for r in deck if r[0][0]=='X')==CELLS,'A2_CELLS')
    loads = [r[1] for r in deck if r[0][0]=='R' and r[2:] == ['0','12']]
    terminals = [f'OUT_B{i}' for i in range(11)]+['OVF_OUT']
    terminals += [f'L{x}_{o}' for x in 'AB' for o in ('SHIFT_SPILL','OVF_OUT')]
    need(sorted(loads)==sorted(terminals),'A2_LOADS')
    for x in 'AB':
        for i in range(10):
            pin=f'{x}_B{i}'
            need([r for r in deck if pin in r[1:-1]]==[
                [f'XL{x}_JTL_OUT_B{i}',f'L{x}_Q_RESULT_B{i}',pin,'jtl2'],
                [f'XCB_{pin}',pin,f'T1_I_B{i}','CB']],'A2_INTERFACE')
    for i,k in enumerate((5,5,7,1,1,1,1,1,1,1),1):
        need(sum(r[0].startswith(f'XSJTL_CARRY_B{i}_') for r in deck)==k,'A2_CARRY')
    need(['XT1_B10','T1_I_B10','REDUCE_READ_B10','S_B10','C_B10','BIAS1_B10','BIAS2_B10','BIAS3_B10','T1'] in deck,'A2_MSB')
    signals = [f'V(OUT_B{i})' for i in range(11)]+['V(REDUCE_READ_B0)']
    states = [k+'.html' for k in A1_STATES]
    for f,inst,coil,width,group in zip(states,('XLA_RESULT','XLB_RESULT','XT1'),('L3','L3','L9'),(10,10,11),('local_result','local_result','reducer')):
        need(spec[f]['signals']==[f'I({coil}|{inst}_B{i})' for i in range(width)]
             and spec[f]['y_group']==group,'A2_STATE')
    need(pages==states+['res_first.html','res_second.html'][:n],'A2_PAGES')
    for j,f in enumerate(pages[3:]):
        t=2640*(j+1)
        need(spec[f]['signals']==signals and spec[f]['window_ps']==[t-60,t+160]
             and spec[f]['y_group']=='outputs' and not spec[f].get('merge_exact_plateaus'),'A2_OUT')
    src=(case/'stimulus.inc').read_text().splitlines()
    need(len(src)==126 and len(set(s.split()[0] for s in src))==126,'A2_STIMULUS')
    for x in 'AB':
        for op,offsets in [('READ',[580,940,1300,1660]),('SHIFT',[670,1030,1390]),
                           ('DONE',[1750]),('SAMPLE',[1840 if x=='A' else 2240])]:
            check_pulse(src,f'V_{op}_{x} L{x}_CTRL_{op}_RAW',offsets,n,stop,op)
    check_pulse(src,'V_REDUCE_READ SRC_REDUCE_READ',[2640],n,stop,'READ')


def check_pulse(src, prefix, offsets, n, stop, op):
    amp,d=('1.2m',3) if op in ('READ','SAMPLE') else ('1.033916924m',2)
    ts=[t+2640*j for j in range(n) for t in offsets]
    edges=''.join(f' {t}p 0 {t+1}p {amp} {t+d}p {amp} {t+d+1}p 0' for t in ts)
    need(f'{prefix} 0 PWL(0 0{edges} {stop}p 0)' in src,'A2_CONTROL')
