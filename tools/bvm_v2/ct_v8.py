"""CT15. Fixed CT08 receivers, one independently driven PWL per input JTL."""
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess
from a4 import csv_bytes
from a5 import HERE,TREE,dump
from vault import BASE,CT_SERIES,CT15,CT08,record,need,sha
from ct_v1 import DATA,CARRY,ARMS,TARGET

REF="9259f98515bb01405841d4644decdca65029b075"
BASELINE="4deb87b16938820b8dc8df5683b794878fe44212"
INDEX=Path("research/run-index/CT_V8_CT15_20261224")
COMMON="LB_T1_I_B1"
INPUT={"D":DATA,"C":CARRY}
LAST={"D":"XLB_SJTL_3_C1","C":"XLB_TS_CARRY_B1_S1"}
B1="B_J1|"+TARGET
B2="B_J1|XLB_T1_B2"
C1="B_J11|"+TARGET
NA="N/A"


def theory(c):
    need(c in CT15)
    s=int("_S1" in c)
    fs=None if c in CT15[:4] else int(c.split("_T")[-1][:-2])
    d=[] if "_C1_" in c else [180]
    carry=[] if "_D1_" in c else [180+(fs or 0)/1000]
    k=s+len(d)+len(carry)
    return dict(s=s,preset_ps=[80] if s else [],data_ps=d,carry_ps=carry,delta_source_fs=fs,
                delta_source_ps=NA if fs is None else fs/1000,Nd=len(d),Nc=len(carry),
                count_B1=k%2,count_B2=k//2,carry_count=k//2,read_ps=NA,sum_count=NA,after_read=NA)


def pwl(x,times):
    points="".join(f" {t:g}p 0 {t+1:g}p 1.033916924m {t+2:g}p 1.033916924m {t+3:g}p 0" for t in times)
    return f"V_{x} CT_{x}_DRV 0 PWL(0 0{points} 350p 0)"


def hardware(a):
    c,rid=CT08[0],"20261224_194835_a7MG4a"
    rec,_=record(BASE,c,rid)
    need(rec["mechanical"]=="PASS")
    def frozen(f):
        path=f"{CT_SERIES}/{c}/{f}"
        b=subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never","show",BASELINE+":"+path])
        need(rec["files"][f]["sha256"]==sha(b),"CT08_HASH")
        return b
    old=frozen("deck.cir").decode().splitlines()
    remove=[f"RCT_{x} CT_{x} CT_{x}_IN 2" for x in "DC"]+[
            f"XCT_DC_{x} CT_{x}_IN CT_{x}_DRV dcsfq2" for x in "DC"]
    need(all(old.count(s)==1 for s in remove))
    lines=[s for s in old if s not in remove and not s.startswith(".print ") and s!=".end"]
    cells={s.split()[0]:s.split()[1:] for s in lines if s.startswith("X")}
    need(lines[-1]==".tran 0.01p 350p 0 0.01p 0")
    need({r.split()[0] for r in lines if COMMON in r.split()}=={*ARMS,TARGET})
    for x,cb in zip("DC",ARMS):
        need(cells["XCT_JTL_"+x]==[f"CT_{x}_DRV",f"CT_{x}_LINK","jtl2"])
        need(cells[LAST[x]]==[f"CT_{x}_LINK",INPUT[x],"sJTL"] and cells[cb]==[INPUT[x],COMMON,"CB"])
    need(cells[ARMS[2]]==["LB_SHIFT_MID_B1",COMMON,"CB"] and cells[TARGET][0]==COMMON)
    files={}
    units={}
    pins={}
    for line in lines:
        if not line.startswith(".include sources_work/"):continue
        f=line.split()[1]
        files[f]=frozen(f)
        for row in files[f].decode().splitlines():
            r=row.split()
            if not r or r[0].startswith("*"):continue
            if r[0].lower()==".subckt":
                k=r[1]
                units[k]=0
                pins[k]=(r[2:],{})
            elif r[0].startswith(("B","L","IB","RB")):
                units[k]+=int(r[0].startswith("B"))
                pins[k][1][r[0]]=r[1:]
            need(not r[0].startswith("X"),"CT_NESTED")
    counts=Counter(v[-1] for v in cells.values())
    jj=sum(units[k]*v for k,v in counts.items())
    need(jj==128 and len(files)==8 and counts["dcsfq2"]==4 and counts["T1"]==2 and counts["CB"]==6)
    cb=pins["CB"][1]
    for key,value in dict(L1="IN 1 1.5p",L2="1 2 .5p",L3="3 4 .5p",L4="4 OUT 3.5p",
                          BJ1="1 0",BJ2="2 3").items():
        need(cb[key][:len(value.split())]==value.split(),"CT_CB_DIRECTION")
    need(pins["T1"][1]["L1"][:2]==["I","N1"])
    stim=frozen("stimulus.inc").decode().splitlines()
    for x,times in (("D",a["preset_ps"]+a["data_ps"]),("C",a["carry_ps"])):
        j,=[i for i,l in enumerate(stim) if l.startswith("V_"+x+" ")]
        stim[j]=pwl(x,times)
    need(len(stim)==12 and all(s.endswith("PWL(0 0 350p 0)") for s in stim if "_CTRL_" in s))
    files["stimulus.inc"]=("\n".join(stim)+"\n").encode()
    rows={}
    for r in csv.DictReader(frozen("PROBE_MAP.csv").decode().splitlines()):
        sig=r["signal"]
        if "|XCT_DC_" in sig or sig in ("V(CT_D)","V(CT_C)","V(CT_D_IN)","V(CT_C_IN)"):continue
        if sig in ("V(CT_D_DRV)","V(CT_C_DRV)"):
            r.update(group="source",meaning="Independent PWL, positive terminal to ground")
        rows[sig]=r
    def pin(x,key):
        *nets,kind=cells[x]
        ports,devs=pins[kind]
        port=dict(zip(ports,nets))
        u,v=[port.get(n,"0" if n=="0" else n+"|"+x) for n in devs[key][:2]]
        for op in ("VP" if key.startswith("B") else "I"):
            sig=f"{op}({key}|{x})"
            if sig in rows:
                need((rows[sig]["positive_from"],rows[sig]["negative_to"])==(u,v),"CT_SIGN_"+sig)
            else:
                rows[sig]=dict(signal=sig,probe_expression=sig,unit={"V":"V","I":"A","P":"rad"}[op],
                               positive_from=u,negative_to=v,group="ct15",meaning=f"{key} on {x} in device direction")
    for x in "DC":
        sig=f"I(V_{x})"
        rows[sig]=dict(signal=sig,probe_expression=sig,unit="A",positive_from=f"CT_{x}_DRV",negative_to="0",
                       group="source",meaning="Direct voltage source current")
        for inst in ("XCT_JTL_"+x,LAST[x]):
            for key in pins[cells[inst][-1]][1]:pin(inst,key)
    for x in (*ARMS,TARGET):
        for key in pins[cells[x][-1]][1]:
            if key.startswith(("L","B")):pin(x,key)
    for x in cells:
        if x.startswith(("XLB_SJTL_CARRY_B2","XLB_TS_CARRY_B2")):
            pin(x,"BJ1")
            pin(x,"L2")
    for key in ("BJ1","BJ2","L4"):pin("XLB_CB_CARRY_B2",key)
    for key in ("B_J1","B_J11","L9"):pin("XLB_T1_B2",key)
    files["deck.cir"]=("\n".join(lines+[".print "+sig for sig in list(rows)[1:]]+[".end"])+"\n").encode()
    src=json.loads(frozen("SOURCE_MANIFEST.json"))
    src.update(parent=c,baseline_commit=rec["execution_head"],baseline_run=rid,reference_commit=BASELINE,
               reference_index=REF,baseline_hashes={f:rec["files"][f]["sha256"] for f in
               ("deck.cir","stimulus.inc","PROBE_MAP.csv")})
    src.pop("timing_reference",None)
    for k,v in src["sources"].items():
        v["origin"]=f"{CT_SERIES}/{c}/sources_work/{k}"
        need(v["sha256"]==sha(files["sources_work/"+k]))
    return files,stim,src,rows,dict(JJ=jj,counts=dict(counts),jj_per_instance=units,removed=remove)


def figures(rows):
    groups=[]
    ports=[f"V({n})" for n in INPUT.values()]
    sources=[f"V(CT_{x}_DRV)" for x in "DC"]
    common=f"V({COMMON})"
    end=["I(L9|XLB_T1_B1)","V(LB_C_B1)","I(L9|XLB_T1_B2)"]
    def page(key,title,sig):
        need(len(set(sig))==len(sig) and set(sig)<=rows.keys(),"CT_PLOT")
        g=dict(filename=key+".html",title=title,signals=sig,window_ps=[0,350] if key=="res" else [165,300],
               merge_exact_plateaus=False,a5_scale=key,ct_triggers=True,unwrap_rad=True,
               display_bounds=dict(V=[-2.5,2.5],I=[-400,550],P=[-30,30]))
        if key!="res":g["initial_ps"]=[175,235]
        if key=="res_collision":g["overlay"]=ports
        groups.append(g)
    page("res","CT15 | Independent voltage drives",[*sources,*ports,"V(LB_SHIFT_MID_B1)",common,*end,
         "V(LB_T1_I_B2)","V(LB_READ_B1)","V(LB_S_B1)"])
    page("res_collision","CT15 | Data and Carry | phase rad",[*sources,*ports,
         *(f"I(L4|{x})" for x in ARMS[:2]),common,f"V({B1})",f"P({B1})",*end,"I(L4|"+ARMS[2]+")"])
    jj=[*(f"BJ{j}|{x}" for x in ARMS for j in (1,2)),*(f"B_J{j}|{TARGET}" for j in range(1,12)),
        *("BJ1|"+LAST[x] for x in "DC")]
    page("res_junction","CT15 | CB, T1 and last JTL | mV and rad",[f"{op}({k})" for k in jj for op in "VP"])
    for i,(k,row) in enumerate(rows.items()):
        pages="|".join(g["filename"] for g in groups if k in g["signals"])
        row.update(ordinal=i,default_page=pages,analysis_page=pages,generated_by_default=str(bool(pages)).lower())
    return csv_bytes(list(rows.values())),dict(default_pages=[g["filename"] for g in groups],plot_groups=groups)


def overlay(g,traces,layout):
    """Add one shared-axis panel above the original rows. No trace arithmetic."""
    from copy import deepcopy
    size=len(traces)
    label=str(size+1)
    scale=size/(size+1.7)
    for j in range(1,size+1):
        y=layout["yaxis"+(str(j) if j>1 else "")]
        y["domain"]=[a*scale for a in y["domain"]]
    for a in layout["annotations"]:
        if a.get("yref","paper")=="paper" and 0<a.get("y",0)<=1 and a.get("xref","paper")=="paper":
            a["y"]*=scale
    axis=deepcopy(layout["xaxis"])
    axis.update(anchor="y"+label,matches="x"+str(size),range=g["initial_ps"],autorange=False,showticklabels=False)
    layout["xaxis"+label]=axis
    yaxis=deepcopy(layout["yaxis"])
    yaxis.update(anchor="x"+label,domain=[scale+.015,.987],range=[-.65,1.8],autorange=False)
    yaxis["range"]=[min(-.65,g["axis_ranges"]["V"][0]),max(1.8,g["axis_ranges"]["V"][1])]
    layout["yaxis"+label]=yaxis
    layout["height"]+=240
    layout["annotations"].append(dict(x=.99,y=.995,xref="paper",yref="paper",showarrow=False,
        xanchor="right",text="<b>CB inputs</b>    <span style='color:#36D9FC'>Data</span>    "
        "<span style='color:#FFB548'>Carry (dashed)</span>",font=dict(size=16)))
    for name,color,dash in zip(g["overlay"],("#36D9FC","#FFB548"),("solid","dash")):
        t=deepcopy(traces[g["signals"].index(name)])
        t.update(xaxis="x"+label,yaxis="y"+label,showlegend=False,line=dict(color=color,width=1.7,dash=dash))
        traces.append(t)


def check_overlay(g,traces,layout):
    suffix=str(len(g["signals"])+1)
    need(len(traces)==len(g["signals"])+2)
    for t,name in zip(traces[-2:],g["overlay"]):
        ref=traces[g["signals"].index(name)]
        need(t["x"]==ref["x"] and t["y"]==ref["y"] and t["name"]==name and
             t["xaxis"]=="x"+suffix and t["yaxis"]=="y"+suffix,"OVERLAY_VALUES")
    need(layout["xaxis"+suffix]["matches"]=="x"+str(len(g["signals"])),"OVERLAY_X")


def build(case,head,proof):
    a=theory(case)
    files,stim,src,rows,stats=hardware(a)
    if case in CT15[:4]:
        need(not proof)
    else:
        gate=json.loads((TREE/INDEX/"GATE.json").read_bytes())
        need(gate["release"] is True and gate["cases"]==proof and set(proof)==set(CT15[:4]),"CT15_GATE")
        for c,p in proof.items():
            rec,seal=record(BASE,c,p["run_id"])
            need(p["gate"]=="PASS" and rec["mechanical"]=="PASS" and seal==p["seal"]
                 and p["raw_sha256"]==rec["raw_sha256"] and sha(files["deck.cir"])==rec["files"]["deck.cir"]["sha256"])
    mapping,plots=figures(rows)
    events=[]
    def event(phase,start,end,t="",tag="",b1="",b2="",carry=""):
        events.append(dict(case=case,phase=phase,start_ps=start,end_ps_exclusive=end,
            checkpoint_start_ps=start,checkpoint_end_ps_exclusive=end,
            operation="COUNT" if tag else "",role=tag,source_start_ps=t,
            expected_T1=b1,expected_B2=b2,expected_carry=carry,expected_sum=NA,after_read=NA,
            observed="",physical_review="PENDING"))
    event("INIT",50,75,b1=0,b2=0)
    event("PREP",75,150,80 if a["s"] else "","Data preset" if a["s"] else "",a["s"],0,0)
    event("INITIAL",150,165,b1=a["s"],b2=0)
    for t in sorted(set(a["data_ps"]+a["carry_ps"])):
        event("COUNT",165,300,t,"+".join(x for x,key in (("D","data_ps"),("C","carry_ps")) if t in a[key]))
    event("INTEGRAL",165,330,carry=a["carry_count"])
    event("FINAL",300,340,b1=a["count_B1"],b2=a["count_B2"])
    event("TAIL",340,350)
    boundary="CT08 receiver cuts unchanged. Remove RCT_D/C and XCT_DC_D/C only. Separate ideal drives into jtl2."
    cfg=dict(experiment_id=case,experiment_risk_level="NORMAL",delivery="server-local",source_class="exploratory",
         question="Dual CB loaded input timing and waveform overlap with independent voltage drives",
         run_set=[case],reference=REF,topology=stats,changed=["active DC/SFQ and feeds removed","two independent PWL"],
         frozen=["cell sources","CB polarities","controls","loads","bias","grid"],theory=a,gate=proof,
         windows="EVENT_INDEX.csv",probes="PROBE_MAP.csv",raw="results/<ID>/raw.csv",
         physical_review="PENDING",authority_boundary="Engineering observations only",
         diagnostic_authorization="SCIENTIFIC_REVIEW_AUTHORIZED",next_step_authorized=False)
    text=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {case}
base_head: {head}
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

CT15: one cold .tran 0.01p 350p 0 0.01p 0. 128 JJ. Reference {BASELINE}.
{boundary}
8 unchanged includes. READ, SHIFT, DONE and SAMPLE silent. No readout/reset.
1.033916924 mV positive 1/1/1 ps. Distinct CT_D_DRV and CT_C_DRV nodes,
including coincident launches. No superposition. Theoretical only {a}.
Bias 50..75, preset 75..150, initial 150..165, formal COUNT 165..300,
diagnostic 165..330, final 300..340, tail 340..350 ps, half-open.
Keep results/<ID>/raw.csv, logs, three stacked views. Full native sampling.
Local pages 165..300, initial x 175..235. Input overlay duplicates
two traces on one axis without adding values. See PROBE_MAP.csv.
Require clean solver exit/log, {len(rows)} ordered finite columns,
monotone native grid within 1e-5 step, only registered 0.17..0.19 ps gap,
PWL tolerance 1e-9 V and 1e-5 Phi0 per pulse; verify raw and figures.
Use original CT-V5 stable bands (centers +/-1/3 separation for all samples).
Single gates: check initialization, source, ordered JTL B01/B02 and sJTL
BJ1, active CB input and BJ1, no inactive upstream or CB BJ1 winding,
quiet Shift source/input/BJ1. Inactive BJ2 is recorded only.
Check B1 input, stable B1/B2, Carry chain areas, B2 input JJ and late activity.
Phase relative to independently unwrapped median over preceding stable
window. Signed crossings at half-integers. Same-JJ trapezoids using
actual seconds and 2.067833848e-15 Wb, 0.20 turn/area tolerance and
0.03 residual. Record positive and negative contiguous 0.30 mV markers
and all local extrema. Main positive maximum must reach 0.30 mV;
other maxima >=80% separated by a valley below 80% of the smaller
peak are ambiguous. Retain all peak and half-height candidates.
Connected component above half peak with two bracketed edges, linear
edge times for scalar FWHM only. Compare each arm to its matching
single with launch offset removed. No pulse counts from a single metric.
KCL: three CB L4 currents toward T1.I minus T1.L1. Record residual.
CB identity uses BJ1 1->0 minus BJ2 2->3 and subtracts L2/L3/L4
flux increments in netlist directions. Split at valleys on stored grid.
No causal interpretation. All four singles required before dual cases.
Never tune or retry on a physical anomaly. STOP / AWAITING_SCIENTIFIC_REVIEW.
"""
    files.update({"PREFLIGHT.md":text.encode(),"experiment.yaml":dump(cfg),
        "PROBE_MAP.csv":mapping,"PLOT_GROUPS.json":dump(plots),"EVENT_INDEX.csv":csv_bytes(events),
        "WRITE_INDEX.csv":csv_bytes([dict(preset="Data" if a["s"] else "none",
                                        source_ps=80 if a["s"] else "",expected_initial=a["s"],forced_ic=False)])})
    src.update(case=case,base=head,workflow_sha256={k:sha((HERE/k).read_bytes()) for k in
       ("v2","ct_v8.py","ct_v8_measure.py","ct_v1.py","ct_measure.py","ct_v5_measure.py","ct_v6_measure.py",
        "a4.py","a5.py","workflow.py","registry.py","postprocess.py","vault.py")},
       preregistration_sha256={k:sha(files[k]) for k in ("PREFLIGHT.md","experiment.yaml")})
    files["SOURCE_MANIFEST.json"]=dump(src)
    pins={k:sha(v) for k,v in files.items() if "/" not in k and k not in src["preregistration_sha256"]}
    pins["run.sh"]=src["runner_sha256"]
    files["CASE_MANIFEST.json"]=dump(dict(case=case,base=head,revision="CT",series=Path(CT_SERIES).name,
        delivery="server-local",experiment_risk_level="NORMAL",physical_review="PENDING",
        dt_ps=.01,stop_ps=350,columns=len(rows),signals=len(rows)-1,topology="CT15",
        sources_V=["V("+s.split()[1]+")" for s in stim],input_sha256=pins,
        default_pages=plots["default_pages"],receiver_boundaries=boundary,theory=a,calibration=proof,**stats))
    return files
