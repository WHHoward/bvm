"""Static A2/A3 regression. No solver or result access."""
import csv
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import a2_dot8
import a3_pipeline
from vault import A2, A3, series_for

tree = Path(__file__).resolve().parents[2]
for c in (*A2,*A3):
    case=tree/series_for(c)/c
    if c in A3 and not case.exists():
        continue
    m=json.loads((case/'CASE_MANIFEST.json').read_text())
    g=json.loads((case/'PLOT_GROUPS.json').read_text())
    probes=list(csv.DictReader((case/'PROBE_MAP.csv').read_text().splitlines()))
    checker=a3_pipeline if c in A3 else a2_dot8
    checker.check_case(case,m,[r['signal'] for r in probes],g['default_pages'],
                       {v['filename']:v for v in g['plot_groups']})
    if c in A3:
        rows=list(csv.DictReader((case/'EVENT_INDEX.csv').read_text().splitlines()))
        assert len(rows)==(116 if c==a3_pipeline.DENSE else 87)
        if c==a3_pipeline.DENSE:
            for tx in ('2','4'):
                zero=[r for r in rows if r['transaction']==tx]
                assert len(zero)==29
                assert [r['SE_R0_to_R3'] for r in zero if r['plane'] and r['action'].startswith('COUNT_')]==['0000']*8
                assert [r['expected_OUT'] for r in zero if r['action']=='REDUCE_READ']==['0']
        if c==A3[1]:
            assert [(r['source_start_ps'],r['SE_R0_to_R3']) for r in rows if
                    r['module']=='LocalA' and r['action']=='COUNT_P1'][1:]==[('2650','0000'),('4180','1111')]
            assert [int(r['checkpoint_start_ps']) for r in rows if
                    r['action']=='REDUCE_READ']==[3000,4530,6060]
    print(c,'static PASS')
