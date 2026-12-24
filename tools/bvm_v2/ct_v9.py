"""CT16 and CT17 frozen reductions of the CT15 B1 summing node."""
from collections import Counter
import csv
import json
from pathlib import Path
import subprocess

from a4 import csv_bytes
from a5 import HERE,TREE,dump
from ct_v8 import ARMS,TARGET,COMMON,INPUT,LAST,B1,B2,C1,NA,pwl
from vault import BASE,CT_SERIES,CT15,CT16,CT17,record,sha,need

REF="f41ceb18f40ec56d1c4d9331b5b3a0899c10bd99"
ROOT=Path(CT_SERIES)
OLD=Path("research/run-index/CT_V8_CT15_20261224")
CASES={"CT16":CT16,"CT17":CT17}
INDEX={k:Path(f"research/run-index/CT_V9_{k}_20261225") for k in CASES}
TERM={"CLK":"LB_READ_B1","SUM":"LB_S_B1","CARRY":"LB_C_B1"}
CORE={"XCT_JTL_D","XCT_JTL_C",*LAST.values(),*ARMS[:2],TARGET}
REMOVE={"XLB_CB_SHIFT_B1","XLB_JTL_SHIFT_PATH_B1","RLB__SAMPLE_B0","RCT_END_LB_S_B0","RCT_END_B_B0",
        *("XLB_"+k+"_B0" for k in ("JTL_SUM","D2","JTL_RESULT","RESULT","JTL_OUT",
                                     "DC_SAMPLE","JTL_SAMPLE","JTL_SHIFT","JTL_DONE"))}


def theory(c):
    suite=CASES[c[:4]]
    need(c in suite)
    s=int("_S1" in c)
    fs=None if c in suite[:4] else int(c.split("_T")[-1][:-2])
    d=[] if "_C1_" in c else [180]
    u=[] if "_D1_" in c else [180+(fs or 0)/1000]
    n=s+len(d)+len(u)
    return dict(s=s,Nd=len(d),Nc=len(u),preset_ps=[80] if s else [],data_ps=d,carry_ps=u,
        delta_source_fs=fs,delta_source_ps=NA if fs is None else fs/1000,
        count_B1=n%2,count_B2=n//2 if c in CT16 else NA,carry_count=n//2,
        read_ps=NA,sum_count=NA,after_read=NA)


def paired(c):
    suffix=c[c.index("_CB_")+4:].split("_",1)[1]
    ref="CT15_DUAL_PWL_CB_"+suffix
    need(ref in CT15)
    return ref


def hardware(c,a):
    minimal=c in CT17
    ref=paired(c)
    ix,=(TREE/"research/run-index"/ref).glob("*.json")
    rec,_=record(BASE,ref,ix.stem)
    need(rec["mechanical"]=="PASS")
    def frozen(f):
        b=subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never",
                                   "show",f"{REF}:{ROOT}/{ref}/{f}"])
        need(sha(b)==rec["files"][f]["sha256"],"CT15_PIN_"+f)
        return b
    old=[l for l in frozen("deck.cir").decode().splitlines() if not l.startswith(".print ")]
    need(old[-2:]==[".tran 0.01p 350p 0 0.01p 0",".end"])
    original={l.split()[0]:l for l in old if l.startswith(("X","R"))}
    need(REMOVE<=original.keys() and CORE<=original.keys())
    kept=CORE if minimal else original.keys()-REMOVE
    dead={k:v for k,v in original.items() if k not in kept}
    instances=[v for k,v in original.items() if k in kept]
    resistors=[f"RTERM_{name} {net} 0 12" for name,net in TERM.items()] if minimal else []
    cells={l.split()[0]:l.split()[1:] for l in instances if l.startswith("X")}
    if minimal:
        need(set(cells)==CORE and len(instances)==7)
        need(cells[TARGET][1:4]==list(TERM.values()))
    else:
        need(set(dead)==REMOVE and cells["XLB_JTL_SHIFT_PATH_B2"]==["LB_Q_SHIFT_B1","LB_SHIFT_MID_B2","jtl2"])
        need(cells["XLB_CB_SHIFT_B2"]==["LB_SHIFT_MID_B2","LB_T1_I_B2","CB"])
        need(sum(x.startswith(("XLB_SJTL_CARRY_B2","XLB_TS_CARRY_B2_")) for x in cells)==6)
    need({k for k,r in cells.items() if COMMON in r}=={TARGET,*ARMS[:2]})
    for side,arm in zip("DC",ARMS):
        need(cells[arm]==[INPUT[side],COMMON,"CB"] and cells[LAST[side]][1]==INPUT[side])
    need(cells[TARGET][0]==COMMON)
    original_stim=frozen("stimulus.inc").decode().splitlines()
    stim=[l for l in original_stim if not minimal or l.split()[0] in ("V_D","V_C") or
          l.startswith("V_LB_BIAS") and l.split()[0].endswith("_B1")]
    need(len(stim)==(5 if minimal else 12))
    need(pwl("D",a["preset_ps"]+a["data_ps"]) in stim and pwl("C",a["carry_ps"]) in stim)
    for j in range(1,4):
        need(f"V_LB_BIAS{j}_B1 LB_BIAS{j}_B1 0 PWL(0 0 10p 1.8m 350p 1.8m)" in stim)
    nets=Counter(n for r in cells.values() for n in r[:-1])
    for l in instances+resistors+stim:
        if not l.startswith("X"):nets.update(l.split()[1:3])
    need(all(n>=2 for k,n in nets.items() if k!="0"),"CT_FLOAT")
    if minimal:
        need(all(nets[k]==2 for k in TERM.values()),"CT17_TERMINALS")
    files={}
    header=["* "+c[:4]+" CT15 derivative, identical active launch arms"]
    units={}
    pinmap={}
    for line in old:
        if line.startswith(".param") and not minimal:header.append(line)
        if not line.startswith(".include sources_work/"):continue
        path=line.split()[1]
        if minimal and Path(path).name not in ("00_jjmit.cir","03_sJTL_0923.cir","04_CB_0928.cir",
                                              "07_jtl2.cir","08_t1_cell_tunable.cir"):continue
        files[path]=frozen(path)
        header.append(line)
        for l in files[path].decode().splitlines():
            w=l.split()
            if not w or w[0].startswith("*"):continue
            if w[0].lower()==".subckt":
                cell=w[1]
                units[cell]=0
                pinmap[cell]=(w[2:],{})
            if w[0].startswith(("B","L","RB")):
                units[cell]+=int(w[0].startswith("B"))
                pinmap[cell][1][w[0]]=w[1:]
            need(not w[0].startswith("X"))
    counts=Counter(r[-1] for r in cells.values())
    jj=sum(units[k]*v for k,v in counts.items())
    need(jj==(21 if minimal else 92) and units["T1"]==11 and counts["T1"]==(1 if minimal else 2))
    for model,records in {"CB":["L2 1 2 .5p","L3 3 4 .5p","L4 4 OUT 3.5p","BJ1 1 0","BJ2 2 3"],
        "T1":["L1 I N1 0.213P","L2 N1 N2 1.6P","L9 N11 N12 5.366P","L12 N9 N12 1.219P","L15 N5 N6 1.297P",
              "B_J1 N2 0","B_J5 N11 0","B_J8 N5 N9","B_J10 N6 0","B_J11 N7 0"]}.items():
        for text in records:
            k,*w=text.split()
            need(pinmap[model][1][k][:len(w)]==w,"CT_DIRECTION_"+k)
    need(b"IB1 0 4 pwl(0 0 5p 160u)" in files["sources_work/04_CB_0928.cir"])
    need(all(len(pinmap[r[-1]][0])==len(r)-1 for r in cells.values()))
    lines=header+[".include stimulus.inc"]+instances+resistors+[old[-2]]
    files["stimulus.inc"]=("\n".join(stim)+"\n").encode()
    rows={}
    for r in csv.DictReader(frozen("PROBE_MAP.csv").decode().splitlines()):
        k=r["signal"]
        n=k[2:-1]
        if "|" in n and n.split("|")[1] not in cells:continue
        if k.startswith("V(") and "|" not in n and n not in nets:continue
        rows[k]=r
    for x in (*ARMS[:2],TARGET):
        *nodes,kind=cells[x]
        ports,devs=pinmap[kind]
        port=dict(zip(ports,nodes))
        for dev,parts in devs.items():
            if not dev.startswith(("B","L")):continue
            u,v=[port.get(z,"0" if z=="0" else z+"|"+x) for z in parts[:2]]
            for op in ("VP" if dev.startswith("B") else "I"):
                sig=f"{op}({dev}|{x})"
                need(rows[sig]["positive_from"]==u and rows[sig]["negative_to"]==v,"CT_PIN_"+sig)
    if minimal:
        for name,net in TERM.items():
            k="I(RTERM_"+name+")"
            rows[k]=dict(signal=k,probe_expression=k,unit="A",positive_from=net,negative_to="0",
                         group="termination",meaning="12 ohm current to ground at "+name)
        need(not any("_B2" in k or "SHIFT" in k or "_B0)" in k for k in rows))
    need(all("|XLB_CB_SHIFT_B1)" not in k and "SHIFT_MID_B1" not in k for k in rows))
    files["deck.cir"]=("\n".join(lines+[".print "+k for k in list(rows)[1:]]+[".end"])+"\n").encode()
    src=json.loads(frozen("SOURCE_MANIFEST.json"))
    src.update(case=c,parent=ref,baseline_commit=rec["execution_head"],baseline_run=ix.stem,reference_commit=REF,
               baseline_hashes={f:rec["files"][f]["sha256"] for f in ("deck.cir","stimulus.inc","PROBE_MAP.csv")})
    src["sources"]={Path(k).name:dict(sha256=sha(v),origin=str(ROOT/ref/k)) for k,v in files.items() if "/" in k}
    return files,stim,src,rows,dict(JJ=jj,counts=dict(counts),jj_per_instance=units,removed=dead,
        removed_sources=[l for l in original_stim if l not in stim],added_terminals=resistors)


def figures(rows,minimal):
    groups=[]
    ports=[f"V({n})" for n in INPUT.values()]
    def pair(x):return [f"V({x})",f"P({x})"]
    def page(key,title,sig):
        need(len(set(sig))==len(sig) and set(sig)<=rows.keys(),"PLOT_SIGNALS")
        g=dict(filename=key+".html",title=title,signals=sig,window_ps=[0,350] if key=="res" else [165,300],
             merge_exact_plateaus=False,a5_scale=key,ct_triggers=True,unwrap_rad=True,
             display_bounds=dict(V=[-2.5,2.5],I=[-400,550],P=[-30,30]))
        if key!="res":g["initial_ps"]=[175,235]
        if key=="res_collision":g["overlay"]=ports
        groups.append(g)
    src=["V(CT_D_DRV)","V(CT_C_DRV)"]
    tail=[f"I(RTERM_{k})" for k in TERM] if minimal else ["V(LB_T1_I_B2)","I(L9|XLB_T1_B2)"]
    cb=[f"BJ{j}|{x}" for x in ARMS[:2] for j in (1,2)]
    page("res","COUNT only | ports and storage",[*src,*ports,f"V({COMMON})","I(L9|XLB_T1_B1)",
         "V(LB_C_B1)",*tail,"V(LB_READ_B1)","V(LB_S_B1)"])
    page("res_collision","Loaded inputs and T1 | phase rad",[*src,*ports,
         *(s for k in cb for s in pair(k)),*(f"I(L4|{x})" for x in ARMS[:2]),f"V({COMMON})",
         "I(L1|XLB_T1_B1)","I(L2|XLB_T1_B1)",*pair(B1),"I(L9|XLB_T1_B1)",*pair(C1),"V(LB_C_B1)",*tail])
    page("res_junction","CB and T1 | mV, rad, current",
         [*(s for k in cb for s in pair(k)),*(f"I(L{i}|{x})" for x in ARMS[:2] for i in range(1,5)),
          *(s for j in range(1,12) for s in pair(f"B_J{j}|{TARGET}")),
          *(f"I(L{j}|{TARGET})" for j in range(1,18))])
    for i,(k,r) in enumerate(rows.items()):
        names="|".join(g["filename"] for g in groups if k in g["signals"])
        r.update(ordinal=i,default_page=names,analysis_page=names,generated_by_default=str(bool(names)).lower())
    return csv_bytes(list(rows.values())),dict(default_pages=[g["filename"] for g in groups],plot_groups=groups)


def build(case,head,proof):
    a=theory(case)
    minimal=case in CT17
    top=case[:4]
    files,stim,src,rows,stats=hardware(case,a)
    singles=CASES[top][:4]
    if case not in singles:
        gate=json.loads((TREE/INDEX[top]/"GATE.json").read_bytes())
        need(gate["release"] is True and gate["cases"]==proof and set(proof)==set(singles),"CT9_GATE")
        for c,p in proof.items():
            reg,seal=record(BASE,c,p["run_id"])
            need(p["gate"]=="PASS" and reg["mechanical"]=="PASS" and seal==p["seal"]
                 and p["raw_sha256"]==reg["raw_sha256"] and sha(files["deck.cir"])==reg["files"]["deck.cir"]["sha256"])
    else:
        need(not proof)
    mapping,plots=figures(rows,minimal)
    events=[]
    def event(phase,start,end,t="",tag="",b1="",b2="",carry=""):
        events.append(dict(case=case,phase=phase,start_ps=start,end_ps_exclusive=end,
            checkpoint_start_ps=start,checkpoint_end_ps_exclusive=end,
            operation="COUNT" if tag else "",role=tag,source_start_ps=t,
            expected_T1=b1,expected_B2=NA if minimal else b2,expected_carry=carry,
            expected_sum=NA,after_read=NA,observed="",physical_review="PENDING"))
    event("INIT",50,75,b1=0,b2=0)
    event("PREP",75,150,80 if a["s"] else "","Data preset" if a["s"] else "",a["s"],0,0)
    event("INITIAL",150,165,b1=a["s"],b2=0)
    for t in sorted(set(a["data_ps"]+a["carry_ps"])):
        event("COUNT",165,300,t,"+".join(x for x,key in (("D","data_ps"),("C","carry_ps")) if t in a[key]))
    event("INTEGRAL",165,330,carry=a["carry_count"])
    event("FINAL",300,340,b1=a["count_B1"],b2=a["count_B2"])
    event("TAIL",340,350)
    boundary=("Only seven retained instances. CLK, SUM and Carry each terminate into 12 ohms to ground; "
              "no equivalence to active loads assumed. No B2, external controls or readout." if minimal else
              "Remove B0 and the Shift path to B1. Keep all B1-to-B2 paths, original B1/B2 receiver loads and quiet controls.")
    cfg=dict(experiment_id=case,experiment_risk_level="NORMAL",delivery="server-local",source_class="exploratory",
         question="Effect of removing peripheral circuitry on two loaded input CBs",
         run_set=[case],reference=REF,topology=top,expanded=stats,changed=boundary,
         frozen=["retained instances","component values","B1 bias","input PWL","grid"],theory=a,gate=proof,
         windows="EVENT_INDEX.csv",probes="PROBE_MAP.csv",raw="results/<ID>/raw.csv",
         authority_boundary="Single-launch engineering gate, no mechanism claim",
         physical_review="PENDING",diagnostic_authorization="SCIENTIFIC_REVIEW_AUTHORIZED",next_step_authorized=False)
    text=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {case}
base_head: {head}
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent .tran 0.01p 350p 0 0.01p 0. {stats['JJ']} JJ.
Reference {REF} / {src['parent']} / {src['baseline_run']}.
{boundary}
Exact retained wiring in deck.cir, removals and cuts in CASE_MANIFEST.json.
Positive 1.033916924 mV 1/1/1 ps PWL. Theory only {a}.
Bias 50..75, preset 75..150, initial 150..165, COUNT 165..300,
formal integration 165..330, final 300..340, tail 340..350 ps, half-open.
READ absent or silent. Readout and reset N/A. No bias adjustment.
Keep results/<ID>/raw.csv, logs and three stacked native views.
Local [165,300) ps, initial x [175,235]. Verify every value and overlay.
Require clean log/exit, {len(rows)} ordered finite columns, monotone native
time, grid residual <=1e-5 step, only gap 0.17..0.19 ps, PWL <=1e-9 V
error, integral within 1e-5 Phi0 per source. Signed trapezoids on actual
seconds, Phi0=2.067833848e-15 Wb. Directions in PROBE_MAP.csv.
Apply CT15 loaded input peak and FWHM rules (0.30 mV markers); retain
all local extrema. Phase: continuous unwrap, stable median zero,
signed half-integer band changes at first native sample. Same device
phase/area +/-0.20 vs reference, residual <=0.03 turn. No event inference
from single features. L9 bands: 20.274/191.4931 uA +/- separation/3,
all window samples. Keep original downstream bands where applicable.
Singles check bias, initialization, active and idle JTLs and CB.BJ1,
not idle BJ2 alone. Require B1 input, stable count, B_J11 and Carry
output evidence. CT16 requires six-link and B2 reception, CT17 instead
requires measured terminal current consistent with V/12 and signed
Carry response. Late non-bias activity >=0.30 mV requires review.
Only four qualifying singles release this topology's doubles.
For t>=165 ps use the same endpoints for direct common voltage integral,
CB winding difference minus 4.5 pH times L4 current change, T1 input
winding plus L1/L2 terms and storage-loop balance. Also check 160 uA
constant bias and delta currents. Independent engineering evidence only.
No repeat, scan, auto-repair or parameter changes. AWAITING_SCIENTIFIC_REVIEW.
"""
    files.update({"PREFLIGHT.md":text.encode(),"experiment.yaml":dump(cfg),
        "PROBE_MAP.csv":mapping,"PLOT_GROUPS.json":dump(plots),"EVENT_INDEX.csv":csv_bytes(events),
        "WRITE_INDEX.csv":csv_bytes([dict(preset="Data" if a["s"] else "none",
                                        source_ps=80 if a["s"] else "",expected_initial=a["s"],forced_ic=False)])})
    src.update(case=case,base=head,workflow_sha256={k:sha((HERE/k).read_bytes()) for k in
       ("v2","ct_v9.py","ct_v9_measure.py","ct_v8.py","ct_v8_measure.py","ct_v1.py","ct_measure.py",
        "ct_v5_measure.py","ct_v6_measure.py","a4.py","a5.py","workflow.py","registry.py","postprocess.py","vault.py")},
       preregistration_sha256={k:sha(files[k]) for k in ("PREFLIGHT.md","experiment.yaml")})
    files["SOURCE_MANIFEST.json"]=dump(src)
    pins={k:sha(v) for k,v in files.items() if "/" not in k and k not in src["preregistration_sha256"]}
    pins["run.sh"]=src["runner_sha256"]
    files["CASE_MANIFEST.json"]=dump(dict(case=case,base=head,revision="CT",series=ROOT.name,
        delivery="server-local",experiment_risk_level="NORMAL",physical_review="PENDING",
        dt_ps=.01,stop_ps=350,columns=len(rows),signals=len(rows)-1,topology=top,
        sources_V=["V("+s.split()[1]+")" for s in stim],input_sha256=pins,
        default_pages=plots["default_pages"],receiver_boundaries=boundary,theory=a,calibration=proof,**stats))
    return files
