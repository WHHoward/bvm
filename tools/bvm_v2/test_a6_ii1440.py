"""Static regression for the two commissioned A6 inputs. Does not invoke a solver."""
import csv
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
from a3_pipeline import markers
from a4_diagnostics import voltage_slots
from a6_ii1440 import A6, A6_STATES, A2_SERIES, generate, git, check_case
from vault import Denied, series_for


def inspect(name, shift):
    base=git('rev-parse','HEAD^').decode().strip()
    f=generate(name,base)
    m=json.loads(f['CASE_MANIFEST.json'])
    plans=json.loads(f['PLOT_GROUPS.json'])
    gs={g['filename']:g for g in plans['plot_groups']}
    rows=list(csv.DictReader(f['EVENT_INDEX.csv'].decode().splitlines()))
    header=[v['signal'] for v in csv.DictReader(f['PROBE_MAP.csv'].decode().splitlines())]
    assert series_for(name)==A2_SERIES and len(rows)==93
    assert {v for _,v in voltage_slots(rows)}=={v for v in header if v.startswith('V(')}
    assert m['stop_ps']==5920+shift and m['expected_result_sequence']==[1107,990,1107]
    assert m['weights']==[[15]*4,[3,6,9,12]]
    expect_a=[900,540,900]
    expect_b=[207,450,207]
    for i,start in enumerate((400,1840,3280)):
        by={(r['module'],r['action']):r for r in rows if int(r['transaction'])==i+1}
        assert len(by)==31
        for side,extra,word in (('A',0,expect_a[i]),('B',400,expect_b[i])):
            local,reg='Local'+side,'Result'+side
            for p,count in enumerate(range(start,start+1440,360)):
                for op,dt in [('COUNT_P'+str(3-p),0),('READ_P'+str(3-p),180),
                              ('SHIFT_P'+str(3-p) if p<3 else 'DONE',270)]:
                    assert int(by[local,op]['source_start_ps'])==count+dt
            assert int(by[local,'DONE']['end_ps_exclusive'])==start+1440
            assert int(by[reg,'DONE']['expected_RESULT'])==word
            trigger=start+1440+extra+shift
            assert int(by[reg,'SAMPLE_'+side]['source_start_ps'])==trigger
            assert int(by['Reducer','ACCEPT_'+side]['source_start_ps'])==trigger
            assert int(by['Reducer','ACCEPT_'+side]['expected_handoff'])==word
        assert int(by['Reducer','REDUCE_READ']['source_start_ps'])==start+2240+shift
        assert int(by['Reducer','REDUCE_READ']['expected_OUT'])==expect_a[i]+expect_b[i]
    with TemporaryDirectory() as tmp:
        case=Path(tmp)/name
        (case/'sources_work').mkdir(parents=True)
        for k,v in f.items():
            (case/k).write_bytes(v)
        check_case(case,m,header,plans['default_pages'],gs)
        for i,g in enumerate(gs.values()):
            a,b=g['window_ps']
            path=markers(case/'EVENT_INDEX.csv',Path(tmp)/str(i),g['a3_markers'])
            with path.open() as fp:
                t=[int(e['source_start_ps']) for e in csv.DictReader(fp)]
            assert any(a<=s<b for s in t) and t==sorted(set(t))
        assert {k[:-5] for k,g in gs.items() if g.get('merge_exact_plateaus')}==set(A6_STATES)
        (case/'stimulus.inc').write_bytes(f['stimulus.inc'].replace(b'1840p',b'1841p',1))
        try:
            check_case(case,m,header,plans['default_pages'],gs)
        except Denied as exc:
            assert 'A6_CONTENT_stimulus.inc' in str(exc)
        else:
            raise AssertionError('altered stimulus passed')
    print(name,len(header),len(rows),len(gs),'static OK')
    return f,m


if __name__=='__main__':
    f0,m0=inspect(A6[0],0)
    f1,m1=inspect(A6[1],50)
    for k in ('WRITE_INDEX.csv','PROBE_MAP.csv','deck.cir',*(k for k in f0 if k.startswith('sources_work/'))):
        assert f0[k]==f1[k].replace(b'5970p',b'5920p')
    for k,times in m0['pwl_rising_ps'].items():
        offset=50 if k in ('V_SAMPLE_A','V_SAMPLE_B','V_REDUCE_READ') else 0
        assert [t+offset for t in times]==m1['pwl_rising_ps'][k]
    for a,b in zip(f0['stimulus.inc'].splitlines(),f1['stimulus.inc'].splitlines()):
        if a.split()[0] not in (b'V_SAMPLE_A',b'V_SAMPLE_B',b'V_REDUCE_READ'):
            assert a==b.replace(b'5970p',b'5920p')
    print('Only the three requested source trains and stop differ.')
