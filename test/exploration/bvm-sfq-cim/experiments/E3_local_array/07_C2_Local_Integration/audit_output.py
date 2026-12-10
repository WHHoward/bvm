"""Read back stored raw, HTML payloads and window tables. No solve entry point."""
import base64
import csv
import json
from pathlib import Path
import sys
import zlib

import numpy as np
import pandas as pd

STAGE=Path(__file__).resolve().parent
ROOT=STAGE.parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
from cim import check, check_frozen, sha, load
from local_array import CASES
from shared_write_metrics import PHI0


def audit(run):
    config, signals, frozen = check_frozen(run)
    m=load(run/"manifest.json"); meta=load(run/"metadata.json")
    check(meta["artifact_status"]=="VALID" and meta["command"]["exit_code"]==0 and not meta["model_warning"],"execution")
    check(sha(run/"raw.csv")==m["raw"]["sha256"]==meta["hashes"]["raw_sha256"] and m["frozen_sha256"]==frozen,"identity")
    df=pd.read_csv(run/"raw.csv",float_precision="round_trip")
    t=df.time.to_numpy(); x=t*1e12
    check(df.columns.tolist()==["time",*signals] and len(df)==m["raw"]["rows"] and np.isfinite(df).all().all(),"raw")
    check(np.all(np.diff(t)>0),"monotonicity")
    ev=m["event_schedule"]["events"]; peak_error=0
    for r in range(4):
        expected=np.zeros(len(df))
        for e in ev:
            if f"SE_R{r}" in e["source_uA"]:
                dt=x-e["start_ps"]
                expected+=460e-6*np.clip(np.minimum(dt,7-dt),0,1)
        peak_error=max(peak_error,float(np.max(abs(expected-df[f"I(I_SE_R{r})"]))))
    check(peak_error<1e-10,"actual simultaneous row SE waveform")
    ctab=pd.read_csv(run/"columns.csv",dtype={"label":str})
    celltab=pd.read_csv(run/"cells.csv",dtype={"label":str})
    prog=pd.read_csv(run/"programming.csv")
    review=[]
    for e in ev:
        a,b=e['start_ps'],e['end_ps']; ix=(t>=a/1e12)&(t<b/1e12)
        tab=(celltab if e["kind"]=="read" else prog)
        part=tab[tab.event==e["number"]]
        check(len(part)==part.cell.nunique()==16,"storage cells")
        for row in part.itertuples():
            for window in ("pre","post"):
                l,h=e[window+"_ps"];curr=df[f"I(L_M2|XBVM_{row.cell})"][(t>=l/1e12)&(t<h/1e12)]
                check(abs(curr.mean()-getattr(row,"lm2_"+window+"_A"))<1e-15,"storage mean")
            if e["kind"]=="read":
                for name,sig in (("JM1",f"P(B_JM1|XBVM_{row.cell})"),("JM2",f"P(B_JM2|XBVM_{row.cell})"),("QB_BJ3",f"P(BJ3|XBQ_{row.cell})")):
                    y=df[sig].to_numpy()[ix]
                    check(np.allclose([y[-1]-y[0],np.ptp(y)],np.array([getattr(row,name+"_delta_turn"),
                          getattr(row,name+"_span_turn")])*2*np.pi,atol=1e-12),"phase endpoints or span")
        if e['kind']!='read':continue
        rows=ctab[ctab.event==e["number"]]
        check(len(rows)==rows.column.nunique()==4,"column coverage")
        for row in rows.itertuples():
            v=df[f"V(OUT_C{row.column})"].to_numpy()[ix]
            area=np.trapezoid(v,t[ix])/PHI0
            check(abs(row.net_phi0-area)<1e-12 and abs(row.positive_phi0+row.negative_phi0-area)<1e-12,"area or polarity closure")
            if abs(area-row.expected)>.5:
                review.append(dict(event=e["number"],input=e["label"],start_ps=a,end_ps=b,column=row.column,
                                   expected=row.expected,net_phi0=area))
    pages=load(run/"review_manifest.json")["pages"]
    for p in pages:
        path=run/p["file"]; doc=path.read_text()
        check(p["sha256"]==sha(path) and p["raw_sha256"] in doc,"HTML provenance")
        data=json.JSONDecoder().raw_decode(doc.rsplit("const payload=",1)[1])[0]
        def values(s):return np.frombuffer(zlib.decompress(base64.b64decode(s)),dtype="<f8")
        mask=(x>=p["start_ps"])&(x<=p["last_ps"])
        check(np.array_equal(values(data["x"]),x[mask]) and mask.sum()==p["samples"],"HTML raw time")
        check({v["name"] for v in data["traces"]}==set(p["signals"]),"HTML probe set")
        for trace in data["traces"]:
            y=df[trace["name"]].to_numpy()[mask]
            if trace["name"].startswith("P("):y=y*(1/(2*np.pi))
            check(np.array_equal(values(trace["packed"]),y),"HTML array mismatch")
    return dict(status="PASS",run_id=run.name,solver=meta["solver"]["version"],exit_code=0,warning_count=0,
                raw_sha256=m["raw"]["sha256"],samples=len(t),columns=len(df.columns),raw_bytes=(run/"raw.csv").stat().st_size,
                stored_grid_gaps_s=m["raw"]["irregular_intervals_s"],last_ps=x[-1],actual_SE_max_error_A=peak_error,
                cell_windows=len(celltab),programming_cells=len(prog),column_windows=len(ctab),html=len(pages),
                multi_peak_excursion_column_windows=int(ctab["flags"].astype("string").str.contains("multi_peak",na=False).sum()),
                boundary_activity_column_windows=int(ctab["flags"].astype("string").str.contains("boundary",na=False).sum()),
                largest_final_5ps_abs_out_V=float(ctab.tail5ps_abs_max_V.max()),area_difference_over_half_phi0=review)


if __name__=="__main__":
    data=[audit(ROOT/"runs"/f"C2_LOCAL4X4_{case}_A01") for case in CASES]
    check(sum(q["column_windows"] for q in data)==156 and sum(q["cell_windows"] for q in data)==624,"overall coverage")
    (STAGE/"analysis/output_qa.json").write_text(json.dumps(data,indent=2)+"\n")
