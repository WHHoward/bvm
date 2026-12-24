"""COUNT-only CT07/08 input definitions. No solver, no timing search."""
import csv
import io
import json
from pathlib import Path
import subprocess

from vault import BASE, CT07, CT08, CT_SERIES, need, sha, record
from ct_v1 import TREE, HERE, csv_bytes, dump

REF="27083069aef56b9444d2161acbd49a7d112a6d2d"
V3=Path("research/run-index/CT_V3_20261224")
V4=Path("research/run-index/CT_V4_20261224")
OLD="research/run-index/CT_V2_20261224/INDEX.csv"
WINDOWS=dict(init=[50,75],preset=[75,150],initial=[150,165],count=[165,300],
             integral=[165,330],final=[300,340])
GATE="""CT07 engineering check only. On each pair read the registered raw files.
Data-relative alignment old_ps = short_ps + 320, no interpolation.
Recheck 150..165 versus 470..485, also the native old 400..460 initial
window. Check biases and quiet branches before preset separately.
Compare the settled final 300..340 with 620..660 and the historical
720..780 plateau. Do not infer equivalence from ideal arithmetic.
Require mechanical PASS, correct initial bands and quiet references,
consistent stage order, matching winding and activity signatures on
both driver paths. CB peak time errors <=0.10 ps each. Six key JJ
(B_J1, B_J11, Data/Carry CB BJ1/BJ2) differences <=0.02 turns.
Use native [165,330) signed trapezoids and phase displacement relative
to each run's own unwrapped initial median; compare same JJ only.
Record half-integer band order with direction and ties on the 0.01 ps grid.
No new key activity. Compare L4, common node, JJ voltages, Carry
and B2 reception without rephasing. Flag gross waveform change when
RMS difference exceeds 5 percent of reference span with a floor of
0.30 mV, 100 uA or 1 turn (engineering interpretation of obvious change).
B1/B2 must stay within the matched bands for every final sample;
aligned L9 error and difference from historical plateau <=1 uA.
Any failed or ambiguous comparison holds all CT08 cases."""


def references():
    data=subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never","show",REF+":"+OLD])
    rows=list(csv.DictReader(io.StringIO(data.decode())))
    need(len(rows)==22)
    return {(int(r["initial_expected"]),int(r["target_delta_ps"])):r for r in rows}


def triggers(case):
    need(case in CT07+CT08)
    s=int("_S1_" in case)
    delta=int(case[-2:])*(-1 if "_M" in case else 1)
    return s,delta


def reference(case):
    s,d=triggers(case)
    r=references()[s,d if case in CT07 else 0]
    reg,_=record(BASE,r["case"],r["run_id"])
    need(r["input_commit"]==reg["execution_head"] and r["raw_sha256"]==reg["raw_sha256"]
         and reg["mechanical"]=="PASS")
    return r,reg


def events(case,a):
    rows=[]
    def add(name,start,end,lo,hi,source="",tag="",b1="",b2="",carry=""):
        rows.append(dict(case=case,phase=name,start_ps=start,end_ps_exclusive=end,
            checkpoint_start_ps=lo,checkpoint_end_ps_exclusive=hi,operation="COUNT" if tag else "",
            role=tag,source_start_ps=source,expected_T1=b1,expected_B2=b2,expected_carry=carry,
            expected_sum="N/A",after_read="N/A",observed="",physical_review="PENDING"))
    s=a["s"]
    add("INIT",0,75,50,75,b1=0,b2=0)
    add("PREP",75,150,135,150,80 if s else "","preset D" if s else "",s,0,0)
    add("INITIAL",150,165,150,165,b1=s,b2=0)
    bytime={180:["D"]}
    bytime.setdefault(a["carry_ps"][0],[]).append("C")
    for t,arms in sorted(bytime.items()):
        add("COUNT",165,300,t,t+60,t,"+".join(arms))
    add("INTEGRAL",165,330,165,330,carry=1)
    add("FINAL",300,340,300,340,b1=s,b2=1)
    return csv_bytes(rows)


def build(case,head,calibration):
    import ct_v1
    s,d=triggers(case)
    need(calibration["correction_fs"]==0 and calibration["state"]==s)
    r,reg=reference(case)
    files=ct_v1.build(r["case"],head,calibration)
    m=json.loads(files["CASE_MANIFEST.json"])
    src=json.loads(files["SOURCE_MANIFEST.json"])
    cfg=json.loads(files["experiment.yaml"])
    need(m["JJ"]==134 and m["signals"]==184 and m["columns"]==185)
    for f in ("deck.cir","PROBE_MAP.csv","stimulus.inc",*(n for n in files if n.startswith("sources_work/"))):
        need(sha(files[f])==reg["files"][f]["sha256"],"BASELINE_"+f)
    need(files["deck.cir"].count(b".tran 0.01p 1000p 0 0.01p 0")==1)
    files["deck.cir"]=files["deck.cir"].replace(b".tran 0.01p 1000p",b".tran 0.01p 350p")
    a=dict(s=s,data_ps=[180],carry_ps=[180+d],preset_ps=[80] if s else [],read_ps="N/A",
           Nd=1,Nc=1,target_interval_ps=d,correction_fs=0,interval_kind="C-D",
           count_state=s,count_end_B2_expected=1,carry_count=1,sum_count="N/A",after_read="N/A")
    lines=[]
    for line in files["stimulus.inc"].decode().splitlines():
        k=line.split()[0]
        if k in ("V_D","V_C","V_READ_B"):
            times={"V_D":a["preset_ps"]+[180],"V_C":[180+d],"V_READ_B":[]}[k]
            edges="".join(f" {t}p 0 {t+1}p 1.2m {t+3}p 1.2m {t+4}p 0" for t in times)
            line=line.split("PWL(")[0]+f"PWL(0 0{edges} 350p 0)"
        else:
            line=line.replace("1000p","350p")
        lines.append(line)
    need(len(lines)==12 and sum(x.endswith("PWL(0 0 350p 0)") for x in lines)==4)
    files["stimulus.inc"]=("\n".join(lines)+"\n").encode()
    plots=json.loads(files["PLOT_GROUPS.json"])
    for g in plots["plot_groups"]:
        g["window_ps"]=[0,350] if g["filename"]=="res.html" else [165,300]
        g.pop("initial_ps",None)
        if g["filename"]=="res_collision.html":
            g["initial_ps"]=[170,260]
        g["display_bounds"]={"res.html":dict(V=[-1,1.6],I=[-60,250]),
            "res_collision.html":dict(V=[-1.5,2.2],I=[-200,450],P=[-3,25]),
            "res_junction.html":dict(V=[-2.5,2.5],P=[-30,30])}[g["filename"]]
    files["PLOT_GROUPS.json"]=dump(plots)
    files["EVENT_INDEX.csv"]=events(case,a)
    files["WRITE_INDEX.csv"]=csv_bytes([dict(preset="Data" if s else "none",
        source_ps=80 if s else "",expected_initial=s,forced_ic=False)])
    src.update(case=case,timing_reference=dict(case=r["case"],run_id=r["run_id"],
               input_commit=r["input_commit"],raw_sha256=r["raw_sha256"],baseline=REF))
    if case in CT08:
        proof=(TREE/V3/"GATE.json").read_bytes()
        gate=json.loads(proof)
        need(gate["baseline"]==REF and gate["proceed"] is True and
             set(gate["cases"])==set(CT07) and all(x["pass"] is True for x in gate["cases"].values()),
             "CT07_REQUIRED")
        for name,check in gate["cases"].items():
            item,seal=record(BASE,name,check["run_id"])
            need(seal==check["registration_sha256"] and item["raw_sha256"]==check["raw_sha256"])
        src["gate_sha256"]=sha(proof)
    for k in ("ct_short.py","ct_measure.py","ct_compare.py"):
        src["workflow_sha256"][k]=sha((HERE/k).read_bytes())
    cfg.update(experiment_id=case,run_set=[case],changed=["COUNT timing","preset","stop","silent READ"],
               frozen=["134 JJ topology","bias ramps and loads","device parameters","driver shape","solver","step"],
               theory=a,windows=WINDOWS,reference=src["timing_reference"],
               question="Compressed COUNT comparison" if case in CT07 else "Fixed CT08 arrival sample",
               authority_boundary="CT07 engineering equivalence only; no physical verdict")
    files["experiment.yaml"]=dump(cfg)
    text=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {case}
base_head: {head}
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent cold transient, .tran 0.01p 350p 0 0.01p 0.
134 JJ. TS07 B1 fixture, all 184 probes, eight model files, bias ramps
and loads identical to {r['case']} / {r['run_id']} at {r['input_commit']}.
{ct_v1.BOUNDARY}
READ is retained electrically with zero stimulus. SHIFT/DONE/SAMPLE quiet.
No SUM readout or post-READ state: N/A. No reset. Theory only: {a}.
Source pulses positive 1.2 mV, 1/2/1 ps. No trigger corrections.
Windows in ps, half-open: {WINDOWS}. See EVENT_INDEX, WRITE_INDEX and
PROBE_MAP for control, orientation and units. All drive and state
definitions inherit CT-V1. Check B1, B2, both D2 and Result banks in
each initial window using full-window center +/-1/3 separation bands
and quiet branches below 0.30 mV. P in raw rad. Driver check: signed
area and turns +/-0.20 of expected, same-JJ residual <=0.03 turn.
Peaks: first maximum in each contiguous >=0.30 mV region on actual
CB inputs. Preserve every candidate. Multiple/absent pairs UNKNOWN.
No activity marker or integral alone establishes an SFQ count.
{GATE if case in CT07 else "Only CT08 points fixed by the owner after the registered CT07 gate."}
Mechanical: clean exit and log, 185 finite ordered columns, native
monotonic grid within 1e-5 step, 0.17..0.19 ps registered gap only,
drive error <=1e-9 V, raw and plot digest checks. Classic stacked pages,
local traces [165,300) ps, no smoothing or decimation. Preserve
results/<ID>/raw.csv and logs. No repeats, retiming, or extra points.
State not evidenced is UNKNOWN. STOP / AWAITING_SCIENTIFIC_REVIEW.
"""
    files["PREFLIGHT.md"]=text.encode()
    src["preregistration_sha256"]={k:sha(files[k]) for k in ("PREFLIGHT.md","experiment.yaml")}
    files["SOURCE_MANIFEST.json"]=dump(src)
    m.update(case=case,theory=a,stop_ps=350)
    for k in m["input_sha256"]:
        if k!="run.sh":
            m["input_sha256"][k]=sha(files[k])
    files["CASE_MANIFEST.json"]=dump(m)
    return files
