"""Directed A4 schedule and ownership regression. Never solves a circuit."""
import csv
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0,str(Path(__file__).resolve().parent))
from a4 import A4, CASES, definitions, closure
from a3_pipeline import markers
from a4_diagnostics import voltage_slots

assert len(closure())==10
for i,c in enumerate(A4):
    p,rows,times,f=definitions(c)
    assert len(rows)==31*len(p["inputs"])
    assert len(times["V_REDUCE_READ"])==len(p["inputs"])
    probes={s["signal"] for s in csv.DictReader(f["PROBE_MAP.csv"].decode().splitlines()) if s["unit"]=="V"}
    assert {s for kind,s in voltage_slots(rows)}==probes
    with TemporaryDirectory() as tmp:
        path=Path(tmp)/"events.csv"
        path.write_bytes(f["EVENT_INDEX.csv"])
        markers(path,Path(tmp)/"markers.csv","all")
    if i in (0,1):
        assert [t["longest_carry_dependency"] for t in p["transactions"]]==[9,0,9]
        assert rows[0]["arrivals_LSB"]=="3;4;5;5;2;1;0;0;0;0"
    elif i==2:
        assert [(r["module"],r["transaction"],r["source_start_ps"]) for r in rows if
                r["module"].endswith("B") and 2200<=r["source_start_ps"]<=2240]==[
                    ("LocalB",2,2200),("ResultB",1,2240)]
        assert p["transactions"][0]["local"]["B"]["result_reservation_ps"]==[1750,2330]
    elif i==3:
        for side in ("LocalA","LocalB"):
            assert sorted(int(r["SE_R0_to_R3"],2) for r in rows if r["module"]==side and
                          r["operation"]=="PLANE_COUNT")==list(range(16))
    elif i==4:
        assert p["transactions"][0]["longest_carry_dependency"]==10
    else:
        assert len(f["WRITE_INDEX.csv"].splitlines())==3
        assert not any(len(v)>1 for k,v in times.items() if k.startswith(("I_WL","I_BL")))
        assert sum(len(v) for k,v in times.items() if k.startswith("I_SE"))==32
    print(c, "static checks OK")
