"""Pinned CT-V5 active-path edits only. V2 still owns every run."""
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess

import ct_v1 as ct
from a4 import csv_bytes
from a5 import HERE,TREE,dump
from vault import BASE,CT_SERIES,CT_V5,CT07,CT08,SERIES,need,record,sha

REF="4deb87b16938820b8dc8df5683b794878fe44212"
ROOT=Path(CT_SERIES)
INDEX=Path("research/run-index/CT_V5_20261224")
COMMON="LB_T1_I_B1"
STAGE={"D":"XLB_SJTL_3_C1","C":"XLB_TS_CARRY_B1_S1"}
SINGLES={k:tuple(c for c in CT_V5 if c.startswith(k) and ("_D1_" in c or "_C1_" in c))
         for k in ("CT09","CT10","CT11")}
JJ={"CT09":130,"CT10":124,"CT11":124}
LIMITS="""CT-V5 fixed engineering screens only. No causal or physical acceptance.
Use half-open windows in ps: bias check 50..75, preset 75..150,
initial 150..165, COUNT and recovery 165..300, integral 165..330,
final 300..340. Keep the raw tail to 350. No extrapolation or retiming.
L9: empty 20.274, full 191.4931 uA, half-width separation/3.
Every sample must stay in one band. Outside or changing: UNKNOWN.
Check B1/B2, D2 and Result initial bands per CT-V1 and static branch
currents, JJ phase and quiet voltages. Voltage activity is marked at
+/-0.30 mV, first extremum per contiguous region, no interpolation.
A/C use independent sJTL BJ1 and L2. B uses B03 and L6. Time references
are directed half-integer crossings from an independently unwrapped
pre-window median on each JJ, first sample in new band. Compare paired
same-device signed trapezoids on native seconds (Phi0=2.067833848e-15).
Net turns and area tolerance 0.20, residual <=0.03. Require ordered
stage evidence; ambiguous/reversing or incomplete timing is UNKNOWN.
Do not count peaks, area or crossings as received SFQ events.
Singles require source, stable initial and final states, driven chain,
no extra winding in the inactive driver or Shift BJ1, B1 input evidence,
B1 Carry and B2 reception consistent with expected. Transient analog
responses alone are not extra winding. Retain non-quiet tails for review.
Shift clarification: use source, actual input and BJ1 only. Retain BJ2
as an observation; it is not a veto. Inactive launch chain still gates.
All singles per topology must qualify before its doubles. Require one
forward half-turn crossing per intended single on B03, JTL stages if
present, and B1 B_J1 in order. Check Carry with B_J11, first sJTL,
each link signed area and loaded B2 B_J1 plus B2 L9. All downstream
D2 and Result windows must remain identifiable as empty. Input, control,
and output quiet references <0.30 mV absolute at initialization.
After 300 ps flag any non-bias voltage activity >=0.30 mV magnitude
or storage leaving the final band. Inactive branch: check each stage's
signed net area, phase, reverse and forward crossings, not shared q. Doubles never
gate other cases. Missing required measurements remain UNKNOWN.
No repeat, parameter change or follow-up. Physical review PENDING."""


def frozen(name):
    return subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never",
                                    "show",f"{REF}:{ROOT}/{CT07[0]}/{name}"])


def theory(case):
    need(case in CT_V5)
    top=case[:4]
    s=int("_S1" in case)
    delta=None if case in SINGLES[top] else int(case[-2:])
    data=[] if "_C1_" in case else [180]
    carry=[180] if "_C1_" in case else []
    if delta is not None:
        (data if top=="CT11" else carry).append(180+delta)
    total=s+len(data)+len(carry)
    return dict(s=s,Nd=len(data),Nc=len(carry),data_ps=data,carry_ps=carry,
                preset_ps=[80] if s else [],delta_source_ps=delta,
                count_B1=total%2,count_B2=total//2,carry_count=total//2,
                read_ps="N/A",sum_count="N/A",after_read="N/A")


def pwl(name,times):
    pts=[(0,0)]
    for t in times:
        for p in ((t,0),(t+1,1.2),(t+3,1.2),(t+4,0)):
            if p==pts[-1]:
                continue
            need(p[0]>pts[-1][0],"PWL_COLLISION")
            pts.append(p)
    need(pts[-1][0]<350)
    return f"V_{name} CT_{name} 0 PWL(0 0"+"".join(f" {t}p "+("1.2m" if v else "0") for t,v in pts[1:])+" 350p 0)"


def circuit(top):
    files,old,_,models,_,stats=ct.circuit()
    refdeck=frozen("deck.cir").decode().split(".tran")[0].splitlines()
    need(stats["JJ"]==134 and old==refdeck,"CT07_BASE")
    for path,body in files.items():
        need(body==frozen(path),"SOURCE_DIFF")
    dc=files["sources_work/06_dcsfq2.cir"].decode().splitlines()
    need("L6 7 q 1.334E-12" in dc and "RB3 7 0 0.5" in dc)
    remove=set(ct.ARMS[:2])
    if top=="CT10":
        remove.update([*STAGE.values(),"XCT_JTL_D","XCT_JTL_C"])
        edits={"XCT_DC_D":"CT_D_DRV","XCT_DC_C":"CT_C_DRV"}
    else:
        edits={STAGE["D"]:ct.DATA}
        if top=="CT11":
            remove.update(["RCT_C","XCT_DC_C","XCT_JTL_C",STAGE["C"]])
        else:
            edits[STAGE["C"]]=ct.CARRY
    lines=[]
    diff={}
    for row in old:
        key=row.split()[0]
        if key in remove:
            diff[key]=[row,None]
            continue
        if key in edits:
            part=row.split()
            need(part[2]==edits[key])
            part[2]=COMMON
            diff[key]=[row," ".join(part)]
            row=diff[key][1]
        lines.append(row)
    need(set(diff)==remove|edits.keys(),"CT_EDIT")
    cells={r.split()[0]:r.split()[1:] for r in lines if r.startswith("X")}
    taps={r.split()[0] for r in lines if COMMON in r.split()[1:]}
    need(taps=={ct.ARMS[2],ct.TARGET,*edits},"CT_FANIN")
    need(sum(r.startswith(("XLB_SJTL_CARRY_B2 ","XLB_SJTL_CARRY_B2_S","XLB_TS_CARRY_B2_S")) for r in lines)==6)
    counts=Counter(r[-1] for r in cells.values())
    units={k:sum(n.startswith("B") for n in table) for k,(_,table) in models.items()}
    total=sum(counts[k]*units[k] for k in counts)
    need(total==JJ[top] and counts["T1"]==2 and units["T1"]==11 and counts["CB"]==4)
    need(counts["dcsfq2"]==(5 if top=="CT11" else 6))
    need(all(len(models[r[-1]][0])==len(r)-1 for r in cells.values()))
    return files,lines,cells,models,dict(JJ=total,counts=dict(counts),jj_per_instance=units,edits=diff)


def branch(side,top):
    signals=[f"B03|XCT_DC_{side}"]
    if top!="CT10":
        signals.extend([f"B01|XCT_JTL_{side}",f"B02|XCT_JTL_{side}",f"BJ1|{STAGE[side]}"])
    coil=f"L6|XCT_DC_{side}" if top=="CT10" else "L2|"+STAGE[side]
    return signals,coil


def instrument(top,files,cells,models,stim):
    # Preserve each surviving CT07 label. Resolve device pins against the
    # edited instance rather than carrying over stale q/OUT endpoints.
    nodes={k for r in cells.values() for k in r[:-1]}|{s.split()[1] for s in stim}
    device={}
    for body in files.values():
        for line in body.decode().splitlines():
            r=line.split()
            if not r:continue
            if r[0].lower()==".subckt":
                model=r[1]
                device[model]={}
            if r[0].startswith(("B","L","IB","RB")):
                device[model][r[0]]=r[1:3]
    rows={}
    def add(sig,group,meaning):
        if sig in rows:return
        name=sig[2:-1]
        if sig=="time":
            a=b=""
        elif "|" not in name:
            need(name in nodes)
            a,b=name,"0"
        else:
            dev,x=name.split("|")
            *nets,cell=cells[x]
            pin=dict(zip(models[cell][0],nets))
            a,b=[pin.get(n,"0" if n=="0" else n+"|"+x) for n in device[cell][dev]]
        rows[sig]=dict(ordinal=len(rows),signal=sig,probe_expression=sig,
            unit=dict(t="s",V="V",P="rad",I="A")[sig[0]],positive_from=a,negative_to=b,
            group=group,meaning=meaning)
    for row in csv.DictReader(frozen("PROBE_MAP.csv").decode().splitlines()):
        sig=row["signal"]
        if sig!="time":
            n=sig[2:-1]
            if ("|" in n and n.split("|")[1] not in cells) or ("|" not in n and n not in nodes):
                continue
        add(sig,row["group"],row["meaning"] if sig!="V("+COMMON+")" else "One shared T1 input voltage")
    active=[]
    for x,ports in cells.items():
        kind=ports[-1]
        driver=x.startswith(("XCT_DC_","XCT_JTL_")) or x in STAGE.values()
        if kind=="dcsfq2":
            for n in ports[:2]:
                add("V("+n+")","converter","Physical converter port")
        for d in device[kind]:
            if d.startswith("IB") or (kind=="T1" and d.startswith("RB")):
                add(f"I({d}|{x})","bias","Bias branch, positive from first pin")
            if driver or (kind=="dcsfq2" and d in ("L2","L6","RB3")):
                for q in ("VP" if d.startswith("B") else "I"):
                    name=f"{q}({d}|{x})"
                    add(name,"driver","Raw junction phase rad" if q=="P" else "Direct device direction")
                    if driver and q in "VP":active.append(name)
    for k in (ct.DATA,ct.CARRY):
        need("V("+k+")" not in rows)
    need(all(n not in nodes for n in (ct.DATA,ct.CARRY)))
    if top=="CT11":
        need(not any(s.startswith("V(CT_C") or "XCT_DC_C" in s or "XCT_JTL_C" in s for s in rows))
    over=[]
    detail=[]
    for side in ("D" if top=="CT11" else "DC"):
        steps,coil=branch(side,top)
        over.extend([f"V(CT_{side})",f"V({steps[-1]})",f"I({coil})"])
        detail.extend([f"V({s})" for s in steps]+[f"I({coil})"])
    over+=["V(LB_SHIFT_MID_B1)","V(LB_T1_I_B1)","I(L9|XLB_T1_B1)","V(LB_C_B1)",
           "V(LB_T1_I_B2)","I(L9|XLB_T1_B2)","V(LB_CTRL_READ_RAW)","V(LB_READ_B1)",
           "V(LB_CTRL_SHIFT_RAW)","V(LB_CTRL_DONE_RAW)","V(LB_CTRL_SAMPLE_RAW)","V(LB_S_B1)"]
    detail+=["I(L4|XLB_CB_SHIFT_B1)","V(LB_T1_I_B1)","I(L1|XLB_T1_B1)",
             "V(B_J1|XLB_T1_B1)","P(B_J1|XLB_T1_B1)","V(B_J11|XLB_T1_B1)","P(B_J11|XLB_T1_B1)",
             "I(L9|XLB_T1_B1)","V(LB_C_B1)","V(LB_T1_I_B2)","I(L9|XLB_T1_B2)"]
    junctions=active+[s for s,r in rows.items() if r["group"]=="merge" and s[0] in "PV"]
    groups=[]
    for key,title,signals in (("res","Overview",over),("res_collision","COUNT",detail),
                              ("res_junction","Junction pairs, raw rad",junctions)):
        need(len(set(signals))==len(signals) and set(signals)<=rows.keys(),"CT_PLOTS")
        g=dict(filename=key+".html",title=title,signals=signals,merge_exact_plateaus=False,
               a5_scale=key,ct_triggers=True,window_ps=[0,350] if key=="res" else [165,300],
               display_bounds=dict(V=[-2.5,2.5],I=[-350,500],P=[-30,30]))
        if key=="res_collision":g.update(initial_ps=[170,280])
        groups.append(g)
    for sig,row in rows.items():
        pages="|".join(g["filename"] for g in groups if sig in g["signals"])
        row.update(default_page=pages,analysis_page=pages,generated_by_default=str(bool(pages)).lower())
    return list(rows),csv_bytes(list(rows.values())),dict(default_pages=[g["filename"] for g in groups],plot_groups=groups)


def continuation(case):
    if case not in CT_V5[4:12]+CT_V5[16:24]:
        return None
    entry=json.loads((TREE/INDEX/"CONTINUATION.json").read_bytes())
    pinned="d121e0304b6a4fadaf35ed68c4d9e6b9666b8b8221663e068230517ba5b063e4"
    need(tuple(entry["scope"])==CT_V5[4:12]+CT_V5[16:24] and
         entry["gate_sha256"]==pinned==sha((TREE/INDEX/"SINGLE_GATES.json").read_bytes()),
         "CONTINUATION_SCOPE")
    return entry


def build(case,head,proof):
    top=case[:4]
    a=theory(case)
    files,lines,cells,models,stats=circuit(top)
    ref,_=record(BASE,CT07[0],"20261224_194416_lgujbo")
    for k,v in files.items():
        need(sha(v)==ref["files"][k]["sha256"])
    resume=continuation(case)
    if a["delta_source_ps"] is not None:
        need(set(proof)==set(SINGLES[top]),"SINGLES_REQUIRED")
        gate=json.loads((TREE/INDEX/"SINGLE_GATES.json").read_bytes())["topologies"][top]
        need(gate["allow_doubles"] is (resume is None),"TOPOLOGY_HOLD")
        status="HOLD" if resume else "PASS"
        for c,p in proof.items():
            need(all(gate["cases"][c][k]==p[k] for k in ("run_id","seal","raw_sha256","gate")))
            rec,seal=record(BASE,c,p["run_id"])
            need(p["gate"]==status and rec["mechanical"]=="PASS" and seal==p["seal"]
                 and p["raw_sha256"]==rec["raw_sha256"],"V5_GATE")
    else:
        need(not proof)
    stim=[]
    for line in frozen("stimulus.inc").decode().splitlines():
        if line.startswith("V_D "):
            line=pwl("D",a["preset_ps"]+a["data_ps"])
        if line.startswith("V_C "):
            if top=="CT11":continue
            line=pwl("C",a["carry_ps"])
        stim.append(line)
    need(len(stim)==(11 if top=="CT11" else 12) and sum(s.endswith("PWL(0 0 350p 0)") for s in stim)>=4)
    header,mapping,plots=instrument(top,files,cells,models,stim)
    deck=lines+[".tran 0.01p 350p 0 0.01p 0"]+[".print "+n for n in header[1:]]+[".end"]
    events=[]
    def event(phase,start,end,op="",tag="",t="",b1="",b2="",carry=""):
        events.append(dict(case=case,phase=phase,start_ps=start,end_ps_exclusive=end,
            checkpoint_start_ps=start,checkpoint_end_ps_exclusive=end,
            operation=op,role=tag,source_start_ps=t,expected_T1=b1,expected_B2=b2,expected_carry=carry,
            expected_sum="N/A",after_read="N/A",observed="",physical_review="PENDING"))
    event("INIT",50,75,b1=0,b2=0)
    event("PREP",75,150,"COUNT" if a["s"] else "","preset D" if a["s"] else "",80 if a["s"] else "",a["s"],0,0)
    event("INITIAL",150,165,b1=a["s"],b2=0)
    pulses={}
    for x,key in (("D","data_ps"),("C","carry_ps")):
        for t in a[key]:pulses.setdefault(t,[]).append(x)
    for t,x in sorted(pulses.items()):event("COUNT",165,300,"COUNT","+".join(x),t)
    event("INTEGRAL",165,330,carry=a["carry_count"])
    event("FINAL",300,340,b1=a["count_B1"],b2=a["count_B2"])
    boundary="""All cuts unchanged from CT07. Keep Shift CB and B0 D2, B1/B2
READ circuitry, B1 SUM jtl2 and D2, B1 to B2 six sJTL and CB.
The two active CBs are absent. DC q via L6 and shunt RB3 unchanged internally.
A: dual last sJTL tied at T1.I. B: dual DC q tied there, no active JTL.
C: Data chain only. No Carry source, RCT_C, DC, jtl2 or final Carry sJTL.
Exact removals and net changes in CASE_MANIFEST edits. No new loads."""
    cfg=dict(experiment_id=case,experiment_risk_level="NORMAL",delivery="server-local",
         source_class="exploratory",question="How do the specified loaded paths behave without active input CBs?",
         run_set=[case],reference_commit=REF,topology=top,expanded=stats,changed=["active input paths","stimuli"],
         frozen=["all cell sources","silent controls","loads","bias","time grid"],theory=a,gate=proof,
         windows="EVENT_INDEX.csv",probes="PROBE_MAP.csv",raw="results/<ID>/raw.csv",
         authority_boundary="engineering screen only",physical_review="PENDING",next_step_authorized=False,
         diagnostic_authorization="SCIENTIFIC_REVIEW_AUTHORIZED")
    limits=LIMITS
    if resume:
        cfg["continuation"]=resume
        limits=limits.replace("All singles per topology must qualify before its doubles.",
                              "Explicit continuation: "+resume["basis"])
        for c,p in proof.items():
            rec,_=record(BASE,c,p["run_id"])
            for name,body in (("deck.cir",("\n".join(deck)+"\n").encode()),
                              ("PROBE_MAP.csv",mapping),("PLOT_GROUPS.json",dump(plots))):
                need(rec["files"][name]["sha256"]==sha(body),"CONTINUATION_CHANGED_"+name)
    text=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {case}
base_head: {head}
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent JoSIM transient. Reference {REF}, CT07 and CT08.
{top} {stats['JJ']} JJ. Eight original includes and all bias ramps unchanged.
{boundary}
Theory only {a}
PWL positive 1.2 mV 1/2/1 ps. Merge identical 0 V endpoints at 4 ps.
Data preset at 80 ps for S1 only. First formal launch 180 ps.
READ, SHIFT, DONE, SAMPLE silent, readout and clear N/A. No reset.
.tran 0.01p 350p 0 0.01p 0
Keep results/<ID>/raw.csv, logs, registered evidence, stacked full page
and two native windows [165,300), collision viewport [170,280].
No sampling or smoothing. Source closure, event windows, endpoints and
units in SOURCE_MANIFEST.json, EVENT_INDEX.csv, PROBE_MAP.csv.
Require clean solver exit/log, {len(header)} finite ordered columns, native
monotone coverage, step residual <=1e-5, only gap [0.17,0.19] ps,
PWL tolerance 1e-9 V, plot roundtrip and raw hash verification.
{limits}
"""
    src=json.loads(frozen("SOURCE_MANIFEST.json"))
    src.update(case=case,base=head,parent=CT07[0],baseline_run="20261224_194416_lgujbo",
               baseline_commit=REF,baseline_hashes={f:sha(frozen(f)) for f in ("deck.cir","stimulus.inc","PROBE_MAP.csv")},
               workflow_sha256={k:sha((HERE/k).read_bytes()) for k in
                 ("ct_v5.py","ct_v5_measure.py","ct_v1.py","ct_measure.py","a4.py","a5.py","v2",
                  "workflow.py","postprocess.py","registry.py","vault.py")})
    src.pop("timing_reference",None)
    for k in src["sources"]:
        src["sources"][k]["origin"]=str(ROOT/CT07[0]/"sources_work"/k)
    files.update({"PREFLIGHT.md":text.encode(),"experiment.yaml":dump(cfg),
           "deck.cir":("\n".join(deck)+"\n").encode(),"stimulus.inc":("\n".join(stim)+"\n").encode(),
           "PROBE_MAP.csv":mapping,"PLOT_GROUPS.json":dump(plots),"EVENT_INDEX.csv":csv_bytes(events),
           "WRITE_INDEX.csv":csv_bytes([dict(preset="Data" if a["s"] else "none",source_ps=80 if a["s"] else "",
                                           expected_initial=a["s"],forced_ic=False)])})
    src["preregistration_sha256"]={k:sha(files[k]) for k in ("PREFLIGHT.md","experiment.yaml")}
    files["SOURCE_MANIFEST.json"]=dump(src)
    pins={k:sha(v) for k,v in files.items() if "/" not in k and k not in src["preregistration_sha256"]}
    pins["run.sh"]=src["runner_sha256"]
    files["CASE_MANIFEST.json"]=dump(dict(case=case,base=head,revision="CT",series=ROOT.name,
        delivery="server-local",experiment_risk_level="NORMAL",physical_review="PENDING",
        dt_ps=.01,stop_ps=350,columns=len(header),signals=len(header)-1,topology=top,
        sources_V=["V("+s.split()[1]+")" for s in stim],input_sha256=pins,
        default_pages=plots["default_pages"],receiver_boundaries=boundary,theory=a,calibration=proof,**stats))
    return files
