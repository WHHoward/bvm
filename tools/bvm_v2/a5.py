"""A5 fixed, probe-only comparison against two pinned A4 S2 runs."""
import csv
import io
import json
import os
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vault import BASE, A2_SERIES, SERIES, A5, A4, need, sha, record, identify, fetch, opened

PARENTS=(A4[1],A4[4])
RUNS=("20261224_102529_SLMa6M","20261224_104811_zd1FN7")
INPUTS=("cb5615cea8e84aff8ba5264ed3898350bbf15bf3","a10108eab1b646d4f1d4d0213af6dfdbf90bcf21")
WINDOWS=(((1,0,1470,1600),(3,0,4530,4660)),((1,3,790,900),(1,1,1510,1620),(2,3,2320,2430)))
TREE=BASE/"active"


def dump(obj):
    return (json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()


def original(i,name):
    return subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never","show",
        f"{INPUTS[i]}:{A2_SERIES}/{PARENTS[i]}/{name}"])


def info(i):
    side,b=("A",2) if i==0 else ("B",1)
    l="L"+side+"_"
    node=lambda n:f"V({l}{n})"
    link=node(f"LINK_3_C{b}")
    carry=node(f"C_B{b-1}")
    path=[node(f"CARRY_B{b}_LINK_{k}") for k in range(1,5)]+[node(f"CARRY_MID_B{b}")]
    dest=node(f"T1_I_B{b}")
    cb="X"+l+f"CB_3_C{b}"
    cc="X"+l+f"CB_CARRY_B{b}"
    cs="X"+l+f"CB_SHIFT_B{b}"
    cell="X"+l+f"T1_B{b}"
    state=f"I(L9|{cell})"
    tail=node(f"C_B{b}")
    old=[link,carry,dest,state,tail]
    pins={}
    for name in path:
        pins[name]=(name[2:-1],"0","Carry chain output")
    for inst in (cb,cc):
        for device,a,z in (("BJ1","1","0"),("BJ2","2","3")):
            for op in "PV":
                pins[f"{op}({device}|{inst})"]=(a+"|"+inst,z+"|"+inst if z!="0" else "0","CB JJ")
        pins[f"I(L4|{inst})"]=("4|"+inst,dest[2:-1],"CB output arm")
    for op in "PV":
        pins[f"{op}(B_J1|{cell})"]=("N2|"+cell,"0","T1 input JJ")
    pins[f"I(L1|{cell})"]=(dest[2:-1],"N1|"+cell,"T1 input arm")
    shift=node(f"SHIFT_MID_B{b}")
    pins[shift]=(shift[2:-1],"0","SHIFT arm input")
    pins[f"I(L4|{cs})"]=("4|"+cs,dest[2:-1],"SHIFT CB output arm")
    return old,pins,{"merge":[link,carry,path[-1],f"I(L4|{cb})",f"I(L4|{cc})",dest,state,tail],
        "chain":[carry,*path,dest],"phase":[n for n in pins if n.startswith("P(")],
        "junction":["V"+n[1:] for n in pins if n.startswith("P(")]}


def plots(i,prior=False):
    old,pins,groups=info(i)
    if prior:
        groups={"original":old}
    result=[]
    for tx,plane,lo,hi in WINDOWS[i]:
        for family,signals in groups.items():
            result.append(dict(filename=f"res_a5_tx{tx}_p{plane}_{family}.html",signals=signals,
                title=f"A5.{1 if prior else 2} | TX{tx} P{plane} | {family}",
                window_ps=[lo,hi],merge_exact_plateaus=False,a3_markers="Local"+"AB"[i],a5_scale=family))
    return dict(default_pages=[g["filename"] for g in result],plot_groups=result)


def scales(data,groups):
    """Joint limits per physical unit and plot family, across requested windows."""
    import numpy as np
    ps=(data.time.to_numpy()*1e12).round(9)
    limits={}
    for g in groups:
        lo,hi=g["window_ps"]
        idx=(ps>=lo)&(ps<hi)
        for s in g["signals"]:
            k=g["a5_scale"],s[0]
            y=data[s].to_numpy()[idx]*{"V":1e3,"I":1e6,"P":1}[s[0]]
            need(y.size and np.isfinite(y).all(),"A5_WINDOW")
            a,b=limits.get(k,(0,0))
            limits[k]=min(a,float(y.min())),max(b,float(y.max()))
    for g in groups:
        g["axis_ranges"]={}
        for s in g["signals"]:
            a,b=limits[g["a5_scale"],s[0]]
            pad=.05*(b-a or 1)
            # CT06 uses a common minimum display range, never clip an excursion.
            lower,upper=g.get("display_bounds",{}).get(s[0],(a-pad,b+pad))
            g["axis_ranges"][s[0]]=[min(lower,a-pad),max(upper,b+pad)]


def apply_limits(html,group):
    # Keep the original samples. CT15 also copies two traces to a common axis.
    text=html.read_text()
    at=text.rindex("Plotly.newPlot(")+len("Plotly.newPlot(")
    dec=json.JSONDecoder()
    for part in range(3):
        while text[at] in " ,\r\n\t":
            at+=1
        begin=at
        layout,at=dec.raw_decode(text,at)
        if part==1:
            trace_start,traces=begin,layout
    for j,s in enumerate(group["signals"],1):
        axis=layout["yaxis"+(str(j) if j!=1 else "")]
        axis.update(range=group["axis_ranges"][s[0]],autorange=False)
        if "initial_ps" in group:
            layout["xaxis"+(str(j) if j!=1 else "")].update(range=group["initial_ps"],autorange=False)
    if "overlay" in group:
        from ct_v8 import overlay
        overlay(group,traces,layout)
        prefix=text[:trace_start]+json.dumps(traces,separators=(",",":")).replace("<","\\u003c")+","
        text=prefix+text[at:]
        begin=at=len(prefix)
    html.write_text(text[:begin]+json.dumps(layout,separators=(",",":")).replace("<","\\u003c")+text[at:])


def allow_extra(run,groups):
    for i,(c,rid) in enumerate(zip(PARENTS,RUNS)):
        if run==f"active/{A2_SERIES}/{c}/results/{rid}":
            expected=plots(i,True)["plot_groups"]
            need([{k:g[k] for k in e} for g,e in zip(groups,expected)]==expected and
                 len(groups)==len(expected),"A5_OLD_WINDOWS")
            return {g["filename"]:g["signals"] for g in expected}
    raise ValueError("unregistered A4 parent")


def redraw(i):
    from registry import publish
    from workflow import quiet_env,visual_qa
    import postprocess
    import pandas as pd
    c,rid=PARENTS[i],RUNS[i]
    rec,_=record(BASE,c,rid)
    need(rec["execution_head"]==INPUTS[i] and rec["mechanical"]=="PASS")
    run=rec["base"]
    pin=rec["files"]["raw.csv"]
    need(identify(BASE,run+"/raw.csv")==pin)
    spec=plots(i,True)
    env=quiet_env(BASE)
    env["JOSIM"]="/dev/null"
    need(sha(Path(env["PLOTTER"]).read_bytes())==json.loads(original(i,"SOURCE_MANIFEST.json"))["plotter_sha256"])
    def read():
        with opened(BASE,run+"/raw.csv",pin) as (f,_):
            return pd.read_csv(f,usecols=["time",*info(i)[0]],float_precision="round_trip")[["time",*info(i)[0]]]
    dest,ref,_=postprocess.draw(BASE/run,env,read(),read,override=spec)
    qa=dict(rows=rec["rows"],raw_sha256=pin["sha256"])
    visual_qa(BASE,run,dest.name,qa,dict(case=c,default_pages=spec["default_pages"]),ref)
    pages=publish(BASE,c,rid,dest.name)
    print(c,rid,dest.name,pages,"verified",qa["shared_y_ranges"],flush=True)


def definitions(i):
    from a4 import csv_bytes
    old,pins,groups=info(i)
    pg=plots(i)
    deck=original(i,"deck.cir")
    rows=list(csv.DictReader(original(i,"PROBE_MAP.csv").decode().splitlines()))
    need(len(rows)==325 and len(pins)==20 and deck.endswith(b".end\n"),"A5_PARENT")
    cb=original(i,"sources_work/04_CB_0928.cir").decode()
    t1=original(i,"sources_work/08_t1_cell_tunable.cir").decode()
    for source,parts in ((cb,["BJ1 1 0","BJ2 2 3","L4 4 OUT"]),(t1,["L1 I N1","B_J1 N2 0"])):
        for part in parts:
            need(any(line.split()[:3]==part.split() for line in source.splitlines()),"A5_DEVICE_PINS")
    path=[old[1],*groups["chain"][1:-1]]
    signals=set()
    for line in deck.decode().splitlines():
        if line.startswith("X"):
            inst,*nets,kind=line.split()
            signals.add((inst,kind,*nets))
    side,b=("A",2) if i==0 else ("B",1)
    prefix=f"XL{side}_"
    dest=old[2][2:-1]
    for k,(u,v) in enumerate(zip(path,path[1:]),1):
        need((prefix+f"SJTL_CARRY_B{b}"+(f"_S{k}" if k>1 else ""),"sJTL",u[2:-1],v[2:-1]) in signals,"A5_LINK")
    for suffix,origin in [(f"3_C{b}",old[0][2:-1]),(f"CARRY_B{b}",path[-1][2:-1]),
                          (f"SHIFT_B{b}",f"L{side}_SHIFT_MID_B{b}")]:
        need((prefix+"CB_"+suffix,"CB",origin,dest) in signals,"A5_CB_ARM")
    need(any(row[:3]==(prefix+f"T1_B{b}","T1",dest) for row in signals),"A5_RECEIVER")
    for name,(pos,neg,role) in pins.items():
        unit=dict(P="rad",V="V",I="A")[name[0]]
        rows.append(dict(ordinal=len(rows),signal=name,probe_expression=name,unit=unit,
                         group="a5_path",meaning=role+" "+name,positive_from=pos,negative_to=neg))
    for r in rows:
        pages="|".join(g["filename"] for g in pg["plot_groups"] if r["signal"] in g["signals"])
        r.update(default_page=pages,analysis_page=pages,generated_by_default=str(bool(pages)).lower())
    new=deck[:-5]+b"".join(f".print {s}\n".encode() for s in pins)+b".end\n"
    need(new.splitlines()[:-21]==deck.splitlines()[:-1],"A5_NOT_APPEND_ONLY")
    files={"deck.cir":new,"PLOT_GROUPS.json":dump(pg),"PROBE_MAP.csv":csv_bytes(rows)}
    for name in ("EVENT_INDEX.csv","PREDICTION.json"):
        files[name]=original(i,name).replace(PARENTS[i].encode(),A5[i].encode())
    for name in ("stimulus.inc","WRITE_INDEX.csv"):
        files[name]=original(i,name)
    src=json.loads(original(i,"SOURCE_MANIFEST.json"))
    need(len(src["sources"])==10,"A5_CLOSURE")
    for fname,entry in src["sources"].items():
        f="sources_work/"+fname
        files[f]=original(i,f)
        need(sha(files[f])==entry["sha256"],"A5_SOURCE")
    return files


def check_case(case,m,header,pages,spec):
    i=A5.index(case.name)
    files=definitions(i)
    for file,data in files.items():
        need((case/file).read_bytes()==data,"A5_CONTENT_"+file)
    need(header[1:]==[l.split()[1] for l in files["deck.cir"].decode().splitlines() if l.startswith(".print ")]
         and len(header)==345 and m["JJ"]==1780 and m["stop_ps"]==6100 and m["dt_ps"]==.01,"A5_PROBES")
    source=json.loads((case/"SOURCE_MANIFEST.json").read_bytes())
    need(source["baseline_commit"]==INPUTS[i] and source["baseline_run"]==RUNS[i] and
         m["prediction"]==json.loads(files["PREDICTION.json"]),"A5_BASE")
    for f in ("PREFLIGHT.md","PREDICTION.json","experiment.yaml"):
        need(sha((case/f).read_bytes())==source["preregistration_sha256"][f],"A5_PREREG")
    return sha(files["PREDICTION.json"])


def prepare(i):
    case=TREE/A2_SERIES/A5[i]
    data=definitions(i)
    old,_=record(BASE,PARENTS[i],RUNS[i])
    need(old["execution_head"]==INPUTS[i] and old["mechanical"]=="PASS")
    head=subprocess.check_output(["git","-C",TREE,"rev-parse","HEAD"],text=True).strip()
    parent=dict(case=PARENTS[i],run_id=RUNS[i],actual_inputs_commit=INPUTS[i])
    src=json.loads(original(i,"SOURCE_MANIFEST.json"))
    runner=TREE/SERIES/"run_full_state.sh"
    ref=json.loads(original(i,"CASE_MANIFEST.json"))
    need(ref["JJ"]==1780 and sum(ref["JJ_by_cell"].values())==1780,"A5_JJ")
    for n,item in src["sources"].items():
        item["origin"]=str(SOURCE(i)/"sources_work"/n)
    src.update(case=A5[i],base=head,parents=[parent],baseline_commit=INPUTS[i],baseline_run=RUNS[i],
               design_revision="A5",workflow_sha256={n:sha((HERE/n).read_bytes()) for n in
               ("v2","workflow.py","registry.py","vault.py","postprocess.py","a3_pipeline.py","a5.py")},
               runner_sha256=sha(runner.read_bytes()),solver_sha256=sha((BASE/"solver/josim-cli").read_bytes()),
               plotter_sha256=sha((TREE/"scripts/josim-plot2.py").read_bytes()),
               driver_sha256=sha((BASE/"josim").read_bytes()),runtime_manifest_sha256=sha((BASE/"solver.sha256").read_bytes()),
               reference_hashes={str(SOURCE(i)/f):sha(original(i,f)) for f in
               ("deck.cir","stimulus.inc","PROBE_MAP.csv","CASE_MANIFEST.json","EVENT_INDEX.csv")})
    spec=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {A5[i]}
base_head: {head}
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

A5 probe-only replay of {PARENTS[i]} / {RUNS[i]} at {INPUTS[i]}.
One continuous transient. Determine whether the recorded discrepancy
reappears and collect evidence. No mechanism claim or formal acceptance.
Only 20 .print lines added before .end. All parent active devices, wiring,
ten includes, J1221, both Local carry chains, 5571111111 reducer, biases,
control and data loads identical. 1780 JJ. All 324 original probes retained.
No new component or load. See PROBE_MAP.csv for orientation and units.
Direct device P(JJ|instance) and V(JJ|instance) use the same endpoints,
CB BJ1 1 to 0, BJ2 2 to 3, T1 B_J1 N2 to 0. L4 from 4 to shared node,
L1 from input to N1. Raw phase in radians. See docs/research/METRIC_SPEC_V2.md.
S2 schedule, weights {ref['weights']}, inputs {ref['prediction']['inputs']}.
One program only, all three tasks unchanged. No reset or re-bias.
Inherited timing {ref['timing_ps']}. Exact PWL and writes byte-identical.
.tran 0.01p 6100p 0 0.01p 0
Display windows (tx, plane, start, end) {WINDOWS[i]}, half-open ps.
Four stacked views per window. Common axes per family and unit, no
interpolation, smoothing, decimation or fitting. All native samples.
Mechanical QA: exact input closure, clean log, solver exit 0, 345 ordered
finite columns, monotone native grid with [0.17,0.19] ps gap only, V2
1e-5 step residual and 1e-12 A current tolerance, plots and raw hashes.
Keep results/<ID>/raw.csv, logs, plots and V2 registration. No new solve
after valid raw. No automatic retries, parameter changes or sweeps.

Separate owner-authorized read-only diagnostics, no circuit changes.
Compare original and new 324-signal projections on identical native grids.
Use display windows AND full COUNT slots [T,T+180) ps. Signed trapezoids
on actual time, Phi0=2.067833848e-15 Wb. Preserve native rad, unwrap each
JJ separately and compare signed delta/(2*pi) with its device voltage area.
Report residuals, forward/reverse excursions, peak locations and branch
current extrema. Inherited A4 area screen +/-0.10 Phi0 and fixed A3 current
bands in parent rules, full [end-40,end-10) checkpoints. No SFQ counts
from threshold regions, peaks, net winding or area. Same-JJ agreement
alone cannot establish downstream reception. Mechanism, margin and
convergence UNKNOWN. STOP / AWAITING_SCIENTIFIC_REVIEW.
"""
    data["PREFLIGHT.md"]=spec.encode()
    data["experiment.yaml"]=dump(dict(experiment_id=A5[i],experiment_risk_level="NORMAL",
        delivery="server-local",parent=parent,changed=["print_only"],run_set=[A5[i]],
        frozen=["devices","bias","load","stimulus","schedule","solver","step"],
        windows=WINDOWS[i],probes="PROBE_MAP.csv",scientific_review_authorization="SCIENTIFIC_REVIEW_AUTHORIZED",
        scope="read-only evidence and reproduction comparison only",next_step_authorized=False))
    src["preregistration_sha256"]={f:sha(data[f]) for f in ("PREDICTION.json","experiment.yaml","PREFLIGHT.md")}
    data["SOURCE_MANIFEST.json"]=dump(src)
    pins={n:sha(v) for n,v in data.items() if n not in src["preregistration_sha256"] and "/" not in n}
    pins["run.sh"]=src["runner_sha256"]
    ref.update(case=A5[i],base=head,parents=[parent],revision="A5",columns=345,signals=344,
        default_pages=plots(i)["default_pages"],input_sha256=pins,prediction=json.loads(data["PREDICTION.json"]),
        added_probes=list(info(i)[1]),focus="Carry path, data and carry CBs, input JJ and shift arm",
        diagnostics=dict(solver_by_analysis=False,raw_mutation=False,physical_review="PENDING",
                         comparison="Native full COUNT and requested display windows",windows=WINDOWS[i]))
    data["CASE_MANIFEST.json"]=dump(ref)
    case.mkdir(mode=0o700)
    (case/"sources_work").mkdir()
    (case/"run.sh").symlink_to(os.path.relpath(runner,case))
    for f,b in data.items():
        with (case/f).open("xb") as out:
            out.write(b)
    print(A5[i],"print-only, 344 signals",len(ref["default_pages"]),"pages")


def SOURCE(i):
    return Path(A2_SERIES)/PARENTS[i]


if __name__=="__main__":
    os.umask(0o077)
    for i in range(2):
        redraw(i)
