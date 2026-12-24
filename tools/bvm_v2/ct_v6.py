"""CT12: CT11 receiver, a single flux-area voltage drive and no active converter."""
import csv
import json
from collections import Counter
from pathlib import Path
import subprocess

from a4 import csv_bytes
from a5 import HERE, TREE, dump
from vault import BASE, CT_V6, CT_SERIES, SERIES, need, record, sha

REF="6aea8966abe3bc4542ea64376ac21478819de8c3"
INDEX=Path("research/run-index/CT_V6_20261224")
ANCHORS=(
    ("D1_S0","20261224_212638_boP8n6"),
    ("D1_S1","20261224_212714_noHEjd"),
    ("D2_S0_T40","20261224_212952_csmn8w"),
    ("D2_S1_T40","20261224_213028_nnDa6e"),
    ("D2_S0_T20","20261224_213103_fY8akF"))
PARENTS=tuple(("CT11_NOCB_SINGLE_JTL_"+suffix,rid) for suffix,rid in ANCHORS)
STAGES=("B01|XCT_JTL_D","B02|XCT_JTL_D","BJ1|XLB_SJTL_3_C1","B_J1|XLB_T1_B1")
REMOVE=("RCT_D CT_D CT_D_IN 2","XCT_DC_D CT_D_IN CT_D_DRV dcsfq2")
DRIVE="V(CT_D_DRV)"
NA="N/A"


def frozen(parent,f):
    return subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never","show",
                                    f"{REF}:{CT_SERIES}/{parent}/{f}"])


def theory(case):
    need(case in CT_V6)
    s=int("_S1" in case)
    delta=None if case in CT_V6[:2] else int(case[-2:])
    ts=[180] if delta is None else [180,180+delta]
    n=s+len(ts)
    return dict(s=s,preset_ps=[80] if s else [],data_ps=ts,N=len(ts),delta_source_ps=delta,
                count_B1=n%2,count_B2=n//2,carry_count=n//2,read_ps=NA,sum_count=NA,after_read=NA)


def pwl(times):
    points=[(0,"0")]
    for t in times:
        points.extend(((t,"0"),(t+1,"1.033916924m"),(t+2,"1.033916924m"),(t+3,"0")))
    points.append((350,"0"))
    need(all(x[0]<y[0] for x,y in zip(points,points[1:])))
    return "V_D CT_D_DRV 0 PWL(0 0"+"".join(f" {t}p {v}" for t,v in points[1:])+")"


def hardware(parent,run,a):
    rec,_=record(BASE,parent,run)
    need(rec["mechanical"]=="PASS")
    def get(k):
        b=frozen(parent,k)
        need(sha(b)==rec["files"][k]["sha256"],"CT11_REFERENCE_"+k)
        return b
    src=json.loads(get("SOURCE_MANIFEST.json"))
    raw=get("deck.cir").decode().splitlines()
    lines=[r for r in raw if not r.startswith(".print ") and r!=".end"]
    need(all(lines.count(r)==1 for r in REMOVE))
    deck=[r for r in lines if r not in REMOVE]
    need("XCT_JTL_D CT_D_DRV CT_D_LINK jtl2" in deck and
         "XLB_SJTL_3_C1 CT_D_LINK LB_T1_I_B1 sJTL" in deck)
    need([r.split()[0] for r in deck if "CT_D_DRV" in r.split()]==["XCT_JTL_D"])
    need(set(r.split()[0] for r in deck if "LB_T1_I_B1" in r.split())==
         {"XLB_SJTL_3_C1","XLB_T1_B1","XLB_CB_SHIFT_B1"})
    need(deck[-1]==".tran 0.01p 350p 0 0.01p 0")
    files={}
    units={}
    for line in deck:
        if not line.startswith(".include sources_work/"):continue
        f=line.split()[1]
        files[f]=get(f)
        rows=[r.split() for r in files[f].decode().splitlines() if r.strip() and not r.lstrip().startswith("*")]
        need(not any(r[0].upper().startswith("X") for r in rows))
        for r in rows:
            if r[0].lower()==".subckt":
                units[r[1]]=sum(k[0].upper().startswith("B") for k in rows)
    counts=Counter(l.split()[-1] for l in deck if l.startswith("X"))
    total=sum(n*units[k] for k,n in counts.items())
    need(len(files)==8 and total==121 and units["dcsfq2"]==3 and counts["dcsfq2"]==4
         and counts["T1"]==2 and units["T1"]==11 and counts["CB"]==4,"CT12_EXPANSION")
    stim=get("stimulus.inc").decode().splitlines()
    j,=[j for j,s in enumerate(stim) if s.startswith("V_D ")]
    stim[j]=pwl(a["preset_ps"]+a["data_ps"])
    need(len(stim)==11 and sum(r.endswith("PWL(0 0 350p 0)") for r in stim)==4)
    old=list(csv.DictReader(get("PROBE_MAP.csv").decode().splitlines()))
    need([r["signal"] for r in old[1:]]==[l.split()[1] for l in raw if l.startswith(".print ")])
    rows=[]
    for r in old:
        sig=r["signal"]
        if sig in ("V(CT_D)","V(CT_D_IN)") or "|XCT_DC_D)" in sig:continue
        if sig==DRIVE:
            r.update(group="source",meaning="V_D at XCT_JTL_D input to ground")
        rows.append(r)
    rows.append(dict(signal="I(V_D)",probe_expression="I(V_D)",unit="A",positive_from="CT_D_DRV",
                     negative_to="0",group="source",meaning="Direct V_D branch current, positive node to ground"))
    header=[r["signal"] for r in rows]
    need(len(set(header))==len(header) and header[0]=="time")
    for r in rows:
        need(r["positive_from"] not in ("CT_D","CT_D_IN") and r["negative_to"] not in ("CT_D","CT_D_IN"))
    for f,x in [("07_jtl2.cir","XCT_JTL_D"),("03_sJTL_0923.cir","XLB_SJTL_3_C1"),
                ("08_t1_cell_tunable.cir","XLB_T1_B1"),("04_CB_0928.cir","XLB_CB_SHIFT_B1")]:
        for line in files["sources_work/"+f].decode().splitlines():
            if line.startswith(("L","B")):
                n=line.split()[0]
                need(all(f"{op}({n}|{x})" in header for op in ("I" if n.startswith("L") else "VP")))
    files["deck.cir"]=("\n".join(deck+[".print "+x for x in header[1:]]+[".end"])+"\n").encode()
    files["stimulus.inc"]=("\n".join(stim)+"\n").encode()
    src.update(parent=parent,baseline_commit=rec["execution_head"],baseline_run=run,reference_commit=REF,
               baseline_hashes={k:rec["files"][k]["sha256"] for k in ("deck.cir","stimulus.inc","PROBE_MAP.csv")})
    for k,v in src["sources"].items():
        v["origin"]=str(Path(CT_SERIES)/parent/"sources_work"/k)
        need(v["sha256"]==sha(files["sources_work/"+k]))
    return files,rows,stim,src,dict(JJ=total,counts=dict(counts),jj_per_instance=units,removed=REMOVE)


def figures(rows):
    groups=[]
    def page(key,title,signals):
        g=dict(filename=key+".html",title=title,signals=signals,a5_scale=key,ct_triggers=True,
               window_ps=[0,350] if key=="res" else [165,300],merge_exact_plateaus=False,
               display_bounds=dict(V=[-2.5,2.5],I=[-350,500],P=[-30,30]))
        if key=="res_collision":g.update(initial_ps=[175,250])
        need(set(signals)<={r["signal"] for r in rows} and len(set(signals))==len(signals))
        groups.append(g)
    def pair(n):return [f"V({n})",f"P({n})"]
    tail="I(L2|XLB_SJTL_3_C1)"
    common="V(LB_T1_I_B1)"
    b1="I(L9|XLB_T1_B1)"
    b2="I(L9|XLB_T1_B2)"
    out="V(LB_C_B1)"
    page("res","CT12 | COUNT only",[DRIVE,"I(V_D)",*(f"V({x})" for x in STAGES[:3]),tail,
         common,b1,out,"V(LB_T1_I_B2)",b2,"V(LB_SHIFT_MID_B1)","V(LB_READ_B1)","V(LB_S_B1)"])
    page("res_collision","Propagation | phase rad",[DRIVE,*pair(STAGES[0]),*pair(STAGES[1]),*pair(STAGES[2]),
         tail,common,*pair(STAGES[3]),b1,*pair("B_J11|XLB_T1_B1"),out,b2])
    junctions=[*STAGES[:3],"BJ1|XLB_CB_SHIFT_B1","BJ2|XLB_CB_SHIFT_B1",
               *(f"B_J{i}|XLB_T1_B1" for i in range(1,12))]
    page("res_junction","JTL, Shift and T1 | mV and rad",[s for n in junctions for s in pair(n)])
    for i,r in enumerate(rows):
        pages="|".join(g["filename"] for g in groups if r["signal"] in g["signals"])
        r.update(ordinal=i,default_page=pages,analysis_page=pages,generated_by_default=str(bool(pages)).lower())
    return csv_bytes(rows),dict(default_pages=[g["filename"] for g in groups],plot_groups=groups)


def build(case,head,proof):
    a=theory(case)
    parent,run=PARENTS[a["s"]]
    files,rows,stim,src,stats=hardware(parent,run,a)
    if a["N"]==2:
        gate=json.loads((TREE/INDEX/"GATE.json").read_bytes())
        need(set(proof)==set(CT_V6[:2]) and proof==gate["cases"] and gate["release"] is True)
        for c,r in proof.items():
            reg,seal=record(BASE,c,r["run_id"])
            need(r["gate"]=="PASS" and r["seal"]==seal and r["raw_sha256"]==reg["raw_sha256"]
                 and reg["mechanical"]=="PASS" and sha(files["deck.cir"])==reg["files"]["deck.cir"]["sha256"])
    else:
        need(not proof)
    mapping,plots=figures(rows)
    events=[]
    def event(phase,start,end,t="",tag="",b1="",b2="",carry=""):
        events.append(dict(case=case,phase=phase,start_ps=start,end_ps_exclusive=end,checkpoint_start_ps=start,
            checkpoint_end_ps_exclusive=end,operation="COUNT" if tag else "",role=tag,source_start_ps=t,
            expected_T1=b1,expected_B2=b2,expected_carry=carry,expected_sum=NA,after_read=NA,
            observed="",physical_review="PENDING"))
    event("INIT",50,75,b1=0,b2=0)
    event("PREP",75,150,80 if a["s"] else "","preset" if a["s"] else "",a["s"],0,0)
    event("INITIAL",150,165,b1=a["s"],b2=0)
    for i,t in enumerate(a["data_ps"],1):event("COUNT",165,300,t,"D"+str(i))
    event("INTEGRAL",165,330,carry=a["carry_count"])
    event("FINAL",300,340,b1=a["count_B1"],b2=a["count_B2"])
    boundary="""CT11 cuts, remote shunts, quiet SHIFT CB and B0 receiver, B1 SUM,
six-stage Carry and loaded B2 retained. Four READ/SAMPLE DC/SFQ
converters still present, all controls silent. Remove RCT_D and
XCT_DC_D only. V_D drives CT_D_DRV, not the common T1.I node."""
    cfg=dict(experiment_id=case,experiment_risk_level="NORMAL",delivery="server-local",
        source_class="exploratory",question="Stage-resolved response to a single ideal voltage drive",
        run_set=[case],topology="CT12",expanded=stats,changed=["active DC/SFQ and 2 ohm feed removed","V_D"],
        frozen=["all cell sources","loads","biases","controls","step"],theory=a,gate=proof,
        windows="EVENT_INDEX.csv",probes="PROBE_MAP.csv",raw="results/<ID>/raw.csv",
        physical_review="PENDING",authority_boundary="Engineering screen only",
        diagnostic_authorization="SCIENTIFIC_REVIEW_AUTHORIZED",next_step_authorized=False)
    text=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {case}
base_head: {head}
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent cold start. Reference {REF}, {parent}/{run}.
{boundary}
121 JJ. .tran 0.01p 350p 0 0.01p 0. Eight unchanged cell/model includes.
Bias ramps retained through stop. Positive 1.033916924 mV, 1/1/1 ps
PWL. Applied nominal area 2.067833848e-15 Wb per pulse. No readout
or reset. Theoretical only: {a}. Quiet controls and no-preset S0
are controls. Keep results/<ID>/raw.csv, logs and classic stacked
pages full 0..350, local 165..300 ps, collision viewport 175..250 ps.
Preserve all samples, high precision, raw rad and signed current directions.
Mechanical: exact inputs and loads, clean log, zero exit, {len(rows)}
finite ordered columns, monotone grid residual <=1e-5 step, known
0.17..0.19 ps gap only, voltage PWL error <=1e-9 V, roundtrip, raw hash.
See PROBE_MAP.csv for endpoints and SOURCE_MANIFEST.json for hashes.
Half-open ps: bias 50..75, preset 75..150, initial 150..165,
COUNT 165..300, integration 165..330, final 300..340, tail 340..350.
L9 reference 20.274/191.4931 uA +/- separation/3 for every sample.
D2 and Result use CT-V5 bands. Out of band is UNKNOWN, no recalibration.
Use CT-V5 first signed extrema in contiguous +/-0.30 mV regions.
Measure V_D trapezoids on actual seconds incl. zero endpoints t..t+3,
per-pulse area tolerance 1e-5 Phi0. Positive half-integer phase crossings
relative to independently unwrapped baseline median use first new-band
sample. Require intended forward sequence and no reverse crossings,
same-JJ V integral and net turns within 0.20 of expected and residual
<=0.03. Ambiguous intervals UNKNOWN. No single feature proves SFQ count.
Gate on bias and initial states, source and ordered B01/B02/BJ1/B_J1,
B1/B2 final bands and B_J11 / six Carry links / B2 input evidence.
Check inactive controls, Shift input and BJ1, not Shift BJ2 alone.
Require stable final bands and no sustained activity to end. Only both
singles can release the ten doubles. No retry, optimization or extra runs.
No minimum interval, convergence or causality claim. STOP pending review.
"""
    files.update({"PREFLIGHT.md":text.encode(),"experiment.yaml":dump(cfg),
        "PROBE_MAP.csv":mapping,"PLOT_GROUPS.json":dump(plots),"EVENT_INDEX.csv":csv_bytes(events),
        "WRITE_INDEX.csv":csv_bytes([dict(preset="Data" if a["s"] else "none",
                                      source_ps=80 if a["s"] else "",expected_initial=a["s"],forced_ic=False)])})
    src.update(case=case,base=head,workflow_sha256={k:sha((HERE/k).read_bytes()) for k in
        ("v2","ct_v6.py","ct_v6_measure.py","ct_v5_measure.py","ct_v1.py","ct_measure.py",
         "ct_v5.py","a4.py","a5.py","workflow.py","registry.py","postprocess.py","vault.py")},
        preregistration_sha256={k:sha(files[k]) for k in ("PREFLIGHT.md","experiment.yaml")})
    files["SOURCE_MANIFEST.json"]=dump(src)
    pins={k:sha(v) for k,v in files.items() if "/" not in k and k not in src["preregistration_sha256"]}
    pins["run.sh"]=src["runner_sha256"]
    files["CASE_MANIFEST.json"]=dump(dict(case=case,base=head,revision="CT",series=Path(CT_SERIES).name,
        delivery="server-local",experiment_risk_level="NORMAL",physical_review="PENDING",dt_ps=.01,stop_ps=350,
        columns=len(rows),signals=len(rows)-1,topology="CT12",sources_V=["V("+s.split()[1]+")" for s in stim],
        input_sha256=pins,default_pages=plots["default_pages"],receiver_boundaries=boundary,
        theory=a,calibration=proof,**stats))
    return files
