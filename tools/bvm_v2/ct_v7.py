"""CT13/14 fixed COUNT matrices on the registered CT12 fixture."""
from collections import Counter
from decimal import Decimal
import csv
import json
from pathlib import Path
import subprocess

from a4 import csv_bytes
from a5 import HERE,TREE,dump
from ct_v6 import STAGES, DRIVE, NA
from vault import BASE,CT_SERIES,CT13,CT14,need,record,sha

REF="c85516c58703b5a3d5985eb50d973b364d7fe01a"
ANCHORS=(("CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T04","20261224_223000_EG2LSh"),
         ("CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T04","20261224_223034_7m6qMb"))
A=Decimal("1.033916924")
CHAIN=["XLB_SJTL_CARRY_B2",*(f"XLB_SJTL_CARRY_B2_S{k}" for k in range(2,6)),"XLB_TS_CARRY_B2_S1"]
TAIL="XLB_SJTL_CARRY_B3"
CB="XLB_CB_CARRY_B2"
B2="B_J1|XLB_T1_B2"
C1="B_J11|XLB_T1_B1"
C2="B_J11|XLB_T1_B2"
OUTPUT="LB_CARRY_B3_LINK_1"


def theory(case):
    need(case in CT13+CT14)
    s=int("_S1_" in case)
    n=int(case.split("_JTL_D")[1][0])
    suffix=case.rsplit("_T",1)[1]
    fs=int(suffix[:-2]) if case in CT13 else 1000*int(suffix)
    times=[(180000+k*fs)/1000 for k in range(n)]
    carry=(s+n)//2
    kind="COINCIDENT_SOURCE" if not fs else "OVERLAPPED_SOURCE" if fs<3000 else "SEPARATED_SOURCE"
    return dict(s=s,N=n,data_ps=times,preset_ps=[80] if s else [],source_type=kind,
                delta_source_fs=fs,delta_source_ps=fs/1000,component_area_phi0=1,
                count_B1=(s+n)%2,carry_B1=carry,count_B2=carry%2,carry_B2=carry//2,
                read_ps=NA,sum_count=NA,after_read=NA)


def breakpoints(triggers):
    """Exact integer fs times and decimal mV values. Superpose before rendering."""
    fs=[round(t*1000) for t in triggers]
    knots=sorted({x+k for x in fs for k in (0,1000,2000,3000)}|{0,350000})
    def pulse(dt):
        return A*max(0,min(1000,dt,3000-dt))/1000
    values=[sum(pulse(x-u) for u in fs) for x in knots]
    area=sum((y+z)*(b-a)/2000 for a,b,y,z in zip(knots,knots[1:],values,values[1:]))
    need(area==len(triggers)*2*A and all(b>a for a,b in zip(knots,knots[1:])),"CT_PWL_AREA")
    return list(zip(knots,values))


def pwl(a):
    points=breakpoints(a["preset_ps"]+a["data_ps"])
    def point(t,y):
        return (f"{t/1000:g}p" if t else "0")+" "+(f"{y:f}m" if y else "0")
    return "V_D CT_D_DRV 0 PWL("+" ".join(point(*p) for p in points)+")"


def load_reference(s):
    parent,rid=ANCHORS[s]
    rec,_=record(BASE,parent,rid)
    need(rec["mechanical"]=="PASS")
    def get(name):
        b=subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never","show",
                                   f"{REF}:{CT_SERIES}/{parent}/{name}"])
        need(sha(b)==rec["files"][name]["sha256"],"CT12_CHANGED_"+name)
        return b
    src=json.loads(get("SOURCE_MANIFEST.json"))
    files={"sources_work/"+k:get("sources_work/"+k) for k in src["sources"]}
    deck=get("deck.cir").decode().splitlines()
    need(deck[-1]==".end" and ".tran 0.01p 350p 0 0.01p 0" in deck)
    cells={r.split()[0]:r.split()[1:] for r in deck if r.startswith("X")}
    units={}
    pins={}
    for b in files.values():
        for row in b.decode().splitlines():
            w=row.split()
            if not w or w[0].startswith("*"):continue
            if w[0].lower()==".subckt":
                cell=w[1]
                units[cell]=0
                pins[cell]=(w[2:],{})
            elif w[0].startswith(("B","L")):
                units[cell]+=int(w[0].startswith("B"))
                pins[cell][1][w[0]]=w[1:3]
            need(not w[0].startswith("X"),"UNEXPECTED_NESTING")
    counts=Counter(x[-1] for x in cells.values())
    total=sum(units[k]*v for k,v in counts.items())
    need(total==121 and counts["T1"]==2 and counts["dcsfq2"]==4)
    need(cells[TAIL]==["LB_C_B2",OUTPUT,"sJTL"] and cells[CB]==["LB_TS_CARRY_B2","LB_T1_I_B2","CB"])
    node="LB_C_B1"
    for x in CHAIN:
        need(cells[x][0]==node and cells[x][-1]=="sJTL")
        node=cells[x][1]
    need(node=="LB_TS_CARRY_B2")
    rows=list(csv.DictReader(get("PROBE_MAP.csv").decode().splitlines()))
    need(len(rows)==224 and [r["signal"] for r in rows[1:]]==
         [r.split()[1] for r in deck if r.startswith(".print ")])
    seen={r["signal"] for r in rows}
    def add(k,x,dev):
        sig=f"{k}({dev}|{x})"
        if sig in seen:return
        *nets,cell=cells[x]
        ports,devices=pins[cell]
        keys=dict(zip(ports,nets))
        u,v=[keys.get(n,"0" if n=="0" else n+"|"+x) for n in devices[dev]]
        rows.append(dict(ordinal=len(rows),signal=sig,probe_expression=sig,unit={"P":"rad","I":"A","V":"V"}[k],
                         positive_from=u,negative_to=v,group="carry",meaning=x+" "+dev+" "+k))
        seen.add(sig)
    for x in CHAIN+[TAIL]:
        for op in "VP":add(op,x,"BJ1")
        add("I",x,"L2")
    for op in "VP":
        for dev in ("BJ1","BJ2"):add(op,CB,dev)
        add(op,"XLB_T1_B2","B_J11")
    add("I",CB,"L4")
    add("I","XLB_T1_B2","L17")
    rows.append(dict(ordinal=len(rows),signal=f"V({OUTPUT})",probe_expression=f"V({OUTPUT})",unit="V",
                     positive_from=OUTPUT,negative_to="0",group="carry",meaning="Existing output sJTL to 12 ohm cut"))
    header=[r["signal"] for r in rows]
    need(len(header)==len(set(header))==251,"CT_HEADER")
    files["deck.cir"]=("\n".join(deck[:-1]+[".print "+k for k in header[224:]]+[".end"])+"\n").encode()
    stim=get("stimulus.inc").decode().splitlines()
    src.update(parent=parent,baseline_run=rid,baseline_commit=rec["execution_head"],reference_commit=REF,
               baseline_hashes={k:rec["files"][k]["sha256"] for k in ("deck.cir","stimulus.inc","PROBE_MAP.csv")})
    for k,v in src["sources"].items():v["origin"]=f"{CT_SERIES}/{parent}/sources_work/{k}"
    return files,stim,src,rows,dict(JJ=total,counts=dict(counts),jj_per_instance=units)


def figures(rows,scan):
    pages=[]
    def pair(k):return [f"V({k})",f"P({k})"]
    def page(key,signals):
        need(len(signals)==len(set(signals)) and set(signals)<={r["signal"] for r in rows})
        g=dict(filename=key+".html",title=("CT13" if scan else "CT14")+" | "+key+" | native samples, phase rad",
               signals=signals,window_ps=[0,350] if key=="res" else [165,300],ct_triggers=True,
               a5_scale=key,unwrap_rad=True,merge_exact_plateaus=False,
               display_bounds=dict(I=[-350,500],V=[-2.5,2.5],P=[-30,30] if scan else [-30,65]))
        if key=="res_collision":g["initial_ps"]=[175,230 if scan else 285]
        pages.append(g)
    b1,b2="I(L9|XLB_T1_B1)","I(L9|XLB_T1_B2)"
    page("res",[DRIVE,"I(V_D)","V(CT_D_LINK)",*(f"V({k})" for k in STAGES[:3]),
                "V(LB_T1_I_B1)",b1,"V(LB_C_B1)","V(LB_T1_I_B2)",b2,"V(LB_C_B2)",f"V({OUTPUT})",
                "V(LB_SHIFT_MID_B1)","V(LB_READ_B1)","V(LB_S_B1)"])
    page("res_collision",[DRIVE,*pair(STAGES[0]),*pair(STAGES[1]),*pair(STAGES[2]),
         "I(L2|XLB_SJTL_3_C1)","V(LB_T1_I_B1)",*pair(STAGES[3]),b1,*pair(C1),"V(LB_C_B1)",
         *pair(B2),b2,*pair(C2),"V(LB_C_B2)",f"V({OUTPUT})"])
    jjs=[*STAGES[:3],"BJ1|XLB_CB_SHIFT_B1","BJ2|XLB_CB_SHIFT_B1",
         *(f"B_J{i}|XLB_T1_B1" for i in range(1,12)),*("BJ1|"+k for k in CHAIN),
         "BJ1|"+CB,"BJ2|"+CB,B2,C2,"BJ1|"+TAIL]
    page("res_junction",[sig for k in jjs for sig in pair(k)])
    for r in rows:
        labels="|".join(g["filename"] for g in pages if r["signal"] in g["signals"])
        r.update(default_page=labels,analysis_page=labels,generated_by_default=str(bool(labels)).lower())
    return csv_bytes(rows),dict(default_pages=[g["filename"] for g in pages],plot_groups=pages)


def build(case,head,proof):
    a=theory(case)
    need(not proof)
    parent,rid=ANCHORS[a["s"]]
    files,stim,src,rows,stats=load_reference(a["s"])
    source,=[j for j,line in enumerate(stim) if line.startswith("V_D CT_D_DRV 0 ")]
    stim[source]=pwl(a)
    mapping,plots=figures(rows,case in CT13)
    events=[]
    def event(phase,start,end,t="",tag="",b1="",b2="",c1="",c2=""):
        events.append(dict(case=case,phase=phase,start_ps=start,end_ps_exclusive=end,
             checkpoint_start_ps=start,checkpoint_end_ps_exclusive=end,
             operation="COUNT" if tag else "",role=tag,source_start_ps=t,expected_T1=b1,expected_B2=b2,
             expected_C1=c1,expected_C2=c2,expected_sum=NA,after_read=NA,observed="",physical_review="PENDING"))
    event("INIT",50,75,b1=0,b2=0)
    event("PREP",75,150,80 if a["s"] else "","preset" if a["s"] else "",a["s"],0,0,0)
    event("INITIAL",150,165,b1=a["s"],b2=0)
    for t in sorted(set(a["data_ps"])):
        event("COUNT",165,300,t,"+".join(f"D{k}" for k,x in enumerate(a["data_ps"],1) if x==t))
    event("INTEGRAL",165,330,c1=a["carry_B1"],c2=a["carry_B2"])
    event("FINAL",300,340,b1=a["count_B1"],b2=a["count_B2"])
    event("TAIL",340,350)
    boundary="CT12: loaded B1 and B2. B2 Carry -> XLB_SJTL_CARRY_B3 -> original 12 ohm cut. No B3 register."
    cfg=dict(experiment_id=case,experiment_risk_level="NORMAL",delivery="server-local",
             source_class="exploratory",question="Propagation and accumulation under superposed voltage components",
             run_set=[case],reference=REF,parent=parent,topology=stats,changed=["V_D times","carry probes"],
             frozen=["CT12 circuit","bias","controls","termination","component waveform","step","stop"],
             theory=a,breakpoints_fs_mV=[[fs,str(y)] for fs,y in breakpoints(a["preset_ps"]+a["data_ps"])],
             windows="EVENT_INDEX.csv",probes="PROBE_MAP.csv",raw="results/<ID>/raw.csv",
             physical_review="PENDING",authority_boundary="Source and engineering evidence only",
             diagnostic_authorization="SCIENTIFIC_REVIEW_AUTHORIZED",next_step_authorized=False)
    text=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {case}
base_head: {head}
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One cold transient per case. CT12 anchor {parent}/{rid} at {REF}.
{boundary}
121 JJ. .tran 0.01p 350p 0 0.01p 0. Original eight includes, bias ramps
and quiet READ/SHIFT/DONE/SAMPLE. SUM readout and post-READ clear N/A.
Single component 1.033916924 mV positive 1/1/1 ps. Exact superposition
at sorted union of knots, no peak-count assumption. One component is
2.067833848e-15 Wb, not proof of delivery. Theory: {a}.
PWL source V(CT_D_DRV) vs independent full-grid sum <=1e-9 V.
Formal area tolerance 1e-5 Phi0 per component on total. Never split
overlapping total into individual measurements. Check release of
preset separately. No adjustment to source times or amplitude.
Check ordered finite {len(rows)} columns, solver exit/log, monotone
native time, 1e-5 step residual, 0.17..0.19 ps registered gap only.
Snapshot raw, logs and hashes in results/<ID>/ and V2. Three original
stacked views, full 0..350 and local [165,300) ps, per-JJ unwrapped
rad, native resolution. Required probes and directions in PROBE_MAP.csv.
See EVENT_INDEX.csv. Initialization 50..75, preset 75..150, initial
150..165, COUNT 165..300, integrated 165..330, final 300..340, tail
340..350 ps, all half-open. Preserve late activity. Retain every signed
0.30 mV excursion peak (first max per contiguous region). Independent
rad unwrap, relative to prior stable median; record each signed change
of floor(relative turns+0.5), first new-band sample. Compare same JJ
net turns to signed trapezoids on native seconds. CT12 tolerances:
0.20 turn/area to observed crossing multiplicity, 0.03 residual;
timing requires only forward crossings, one voltage marker per crossing
within 2 ps on that same JJ, and matching signed area. Ambiguity: UNKNOWN. Never force correspondence to source N.
L9 centers 20.274/191.4931 uA +/- one third gap over entire window.
Original D2FF/Result bands. No single marker or endpoint is an event count.
Configuration, source or initialization error: retain and stop. Other
independent cases continue through physical anomalies. No extra solve,
extension, scan, convergence or physical classification. PENDING.
"""
    files.update({"PREFLIGHT.md":text.encode(),"experiment.yaml":dump(cfg),
         "stimulus.inc":("\n".join(stim)+"\n").encode(),"PROBE_MAP.csv":mapping,
         "PLOT_GROUPS.json":dump(plots),"EVENT_INDEX.csv":csv_bytes(events),
         "WRITE_INDEX.csv":csv_bytes([dict(preset="Data" if a["s"] else "none",
                                         source_ps=80 if a["s"] else "",expected_initial=a["s"],forced_ic=False)])})
    src.update(case=case,base=head,workflow_sha256={k:sha((HERE/k).read_bytes()) for k in
          ("v2","ct_v7.py","ct_v7_measure.py","ct_v6.py","ct_v5_measure.py","ct_v1.py","ct_measure.py",
           "a4.py","a5.py","workflow.py","registry.py","postprocess.py","vault.py")},
          preregistration_sha256={k:sha(files[k]) for k in ("PREFLIGHT.md","experiment.yaml")})
    files["SOURCE_MANIFEST.json"]=dump(src)
    pins={k:sha(v) for k,v in files.items() if "/" not in k and k not in src["preregistration_sha256"]}
    pins["run.sh"]=src["runner_sha256"]
    files["CASE_MANIFEST.json"]=dump(dict(case=case,base=head,revision="CT",series=Path(CT_SERIES).name,
        delivery="server-local",experiment_risk_level="NORMAL",physical_review="PENDING",dt_ps=.01,stop_ps=350,
        columns=len(rows),signals=len(rows)-1,topology="CT12",sources_V=["V("+s.split()[1]+")" for s in stim],
        input_sha256=pins,default_pages=plots["default_pages"],receiver_boundaries=boundary,
        theory=a,calibration={},**stats))
    return files
