"""CT18 independent PWL branches. Exact approved matrix and pinned CT17 fixture."""
import csv
import json
from pathlib import Path
from collections import Counter
import subprocess

from a4 import csv_bytes
from a5 import HERE,TREE,dump
from ct_v8 import TARGET,COMMON,B1,C1,NA,pwl
from ct_v9 import TERM
from vault import BASE,CT_SERIES,CT18,record,need,sha

REF="3767f2c412a90f3c5617a1392735c20251ec0ee7"
PARENT="CT17_DUAL_PWL_CB_MINIMAL_D2_S0_T0000FS"
RID="20261225_005637_CavKs4"
INDEX=Path("research/run-index/CT_V10_CT18_20261225")
ARMS=("XLB_CB_3_C1","XLB_CB_CARRY_B1","XCT_CB_X")
INPUT=("LB_LINK_3_C1","LB_TS_CARRY_B1","CT_X_CB_IN")
LAST=("XLB_SJTL_3_C1","XLB_TS_CARRY_B1_S1","XCT_SJTL_X")
KEYS=("data_ps","carry_ps","extra_ps")
SLOTS=[(k+"1",tuple(0 if j==k else None for j in "DCX")) for k in "DCX"]
DUAL=(0,2500,4000,4250,6000,20000)
TRIPLE=((0,0),(0,6000),(0,20000),(4250,8500),(6000,12000),(20000,40000))


def matrix():
    prefix="CT18_TRIPLE_PWL_CB_"
    for tag,times in SLOTS:
        for s in range(2):yield prefix+tag+f"_S{s}",s,times
    for s in range(2):
        for t in DUAL:yield prefix+f"D2_S{s}_T{t:04}FS",s,(0,t,None)
    for s in range(2):
        for c,x in TRIPLE:yield prefix+f"D3_S{s}_C{c}_X{x}FS",s,(0,c,x)


def theory(case):
    need(tuple(c for c,_,_ in matrix())==CT18 and len(set(CT18))==30)
    _,s,times=next(row for row in matrix() if row[0]==case)
    n=sum(t is not None for t in times)
    return dict(s=s,preset_ps=[80] if s else [],offsets_fs=times,formal_inputs=n,
                count_B1=(s+n)%2,carry_count=(s+n)//2,count_B2=NA,read_ps=NA,
                sum_count=NA,after_read=NA,**{k:[] if t is None else [180+t/1000] for k,t in zip(KEYS,times)})


def extra(text):
    for u,v in [(ARMS[0],ARMS[2]),(LAST[0],LAST[2]),(INPUT[0],INPUT[2]),
                ("XCT_JTL_D","XCT_JTL_X"),("CT_D_","CT_X_"),("V_D","V_X")]:
        text=text.replace(u,v)
    return text


def hardware(case,a):
    reg,_=record(BASE,PARENT,RID)
    need(reg["mechanical"]=="PASS")
    def frozen(k):
        b=subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never","show",f"{REF}:{CT_SERIES}/{PARENT}/{k}"])
        need(sha(b)==reg["files"][k]["sha256"],"CT17_PIN_"+k)
        return b
    src=json.loads(frozen("SOURCE_MANIFEST.json"))
    src.pop("gate_sha256",None)
    src["reference_index"]=f"research/run-index/{PARENT}/{RID}.json"
    src.update(driver_sha256=sha((BASE/"josim").read_bytes()),runtime_manifest_sha256=sha((BASE/"solver.sha256").read_bytes()))
    deck=frozen("deck.cir").decode().splitlines()
    stim=frozen("stimulus.inc").decode().splitlines()
    files={"sources_work/"+k:frozen("sources_work/"+k) for k in src["sources"]}
    need(stim[-2:]==[pwl(k,[180]) for k in "DC"])
    need(stim[:-2]==[f"V_LB_BIAS{j}_B1 LB_BIAS{j}_B1 0 PWL(0 0 10p 1.8m 350p 1.8m)" for j in range(1,4)])
    stim=stim[:-2]+[pwl(s,(a["preset_ps"] if s=="D" else [])+a[k]) for s,k in zip("DCX",KEYS)]
    old=[l for l in deck if l.startswith("X")]
    added=[extra(l) for l in old if l.split()[0] in ("XCT_JTL_D",LAST[0],ARMS[0])]
    cells={l.split()[0]:l.split()[1:] for l in old+added}
    need(len(cells)==10 and len(added)==3)
    for side,mid,cb,net in zip("DCX",LAST,ARMS,INPUT):
        need(cells["XCT_JTL_"+side]==[f"CT_{side}_DRV",f"CT_{side}_LINK","jtl2"])
        need(cells[mid]==[f"CT_{side}_LINK",net,"sJTL"] and cells[cb]==[net,COMMON,"CB"])
    need({k for k,p in cells.items() if COMMON in p}=={TARGET,*ARMS})
    need(cells[TARGET][:4]==[COMMON,*TERM.values()])
    need([l for l in deck if l.startswith("R")]==[f"RTERM_{k} {v} 0 12" for k,v in TERM.items()])
    rows={r['signal']:r for r in csv.DictReader(frozen("PROBE_MAP.csv").decode().splitlines())}
    need(len(rows)==116)
    for name,rec in list(rows.items()):
        if extra(name)!=name:
            rows[extra(name)]={k:extra(v) for k,v in rec.items()}
    need(len(rows)==149,"CT18_PROBE_COUNT")
    units={}
    for raw in files.values():
        for line in raw.decode().splitlines():
            words=line.split()
            if not words:continue
            if words[0].lower()==".subckt":kind=words[1];units[kind]=0
            if words[0].startswith("B"):units[kind]+=1
            need(not words[0].startswith("X"))
    counts=Counter(p[-1] for p in cells.values())
    jj=sum(units[k]*n for k,n in counts.items())
    need(counts==dict(CB=3,sJTL=3,jtl2=3,T1=1) and jj==26 and units["T1"]==11)
    for cb in ARMS:
        for j,(u,v) in enumerate([("1|"+cb,"0"),("2|"+cb,"3|"+cb)],1):
            for what in "PV":
                r=rows[f"{what}(BJ{j}|{cb})"]
                need((r["positive_from"],r["negative_to"])==(u,v))
        need(rows["I(L4|"+cb+")"]["negative_to"]==COMMON)
    lines=[l for l in deck if not l.startswith(".print ") and l!=".end"]
    need(lines[-1]==".tran 0.01p 350p 0 0.01p 0")
    lines[0]="* CT18 | CT17 plus independent third PWL, jtl2, sJTL, CB"
    files["deck.cir"]=("\n".join(lines[:-1]+added+[lines[-1]]+[".print "+k for k in list(rows)[1:]]+[".end"])+"\n").encode()
    files["stimulus.inc"]=("\n".join(stim)+"\n").encode()
    src.update(case=case,parent=PARENT,baseline_commit=reg["execution_head"],baseline_run=RID,reference_commit=REF,
               baseline_hashes={k:reg["files"][k]["sha256"] for k in ("deck.cir","PROBE_MAP.csv","stimulus.inc")})
    src["sources"]={Path(k).name:dict(sha256=sha(v),origin=f"{CT_SERIES}/{PARENT}/{k}") for k,v in files.items() if "/" in k}
    return files,src,rows,stim,dict(JJ=jj,counts=dict(counts),jj_per_instance=units,added=added)


def pages(rows):
    groups=[]
    def page(key,title,signals):
        need(len(signals)==len(set(signals)) and set(signals)<=rows.keys())
        groups.append(dict(filename=key+".html",title=title,signals=signals,
            window_ps=[0 if key=="res" else 165,350],merge_exact_plateaus=False,
            a5_scale=key,ct_triggers=True,unwrap_rad=True,
            display_bounds=dict(V=[-2.5,2.5],I=[-400,550],P=[-35,35])))
    drive=[f"V(CT_{s}_DRV)" for s in "DCX"]
    pins=[f"V({n})" for n in INPUT]
    t1=[f"V({COMMON})",f"I(L9|{TARGET})","V(LB_C_B1)"]
    page("res","Independent inputs, T1 and Carry",drive+pins+t1)
    page("res_collision","Three CB branches and T1 input",pins+[f"I(L4|{x})" for x in ARMS]+[f"I(L1|{TARGET})"]+t1)
    jj=[f"BJ{j}|{x}" for x in ARMS for j in (1,2)]+[f"B_J{j}|{TARGET}" for j in (1,5,6,4,7,10,11)]
    page("res_junction","Junction voltage and phase",[f"{k}({x})" for x in jj for k in "VP"])
    for i,(k,r) in enumerate(rows.items()):
        names="|".join(g["filename"] for g in groups if k in g["signals"])
        r.update(ordinal=i,default_page=names,analysis_page=names,generated_by_default=str(bool(names)).lower())
    return csv_bytes(list(rows.values())),dict(default_pages=[g["filename"] for g in groups],plot_groups=groups)


def build(case,head,proof):
    need(not proof and case in CT18)
    a=theory(case)
    files,src,rows,stim,stats=hardware(case,a)
    mapping,plots=pages(rows)
    events=[]
    def slot(phase,l,h,t="",role="",state="",carry=""):
        events.append(dict(case=case,phase=phase,start_ps=l,end_ps_exclusive=h,checkpoint_start_ps=l,
            checkpoint_end_ps_exclusive=h,operation="COUNT" if role else "",role=role,source_start_ps=t,
            expected_T1=state,expected_carry=carry,observed="",physical_review="PENDING"))
    slot("INIT",50,75,state=0)
    slot("PREP",75,150,80 if a["s"] else "","Data preset" if a["s"] else "",a["s"],0)
    slot("INITIAL",150,165,state=a["s"])
    for t in sorted(set(sum([a[k] for k in KEYS],[]))):
        slot("COUNT",165,300,t,"+".join(side for side,k in zip("DCX",KEYS) if t in a[k]))
    slot("INTEGRAL",165,330,carry=a["carry_count"])
    slot("FINAL",300,340,state=a["count_B1"])
    slot("TAIL",340,350)
    boundary="CT17 plus third PWL branch. Voltage-zero X retains all biased stages. No Shift path. Three unchanged 12 ohm loads."
    cfg=dict(experiment_id=case,experiment_risk_level="NORMAL",delivery="server-local",source_class="exploratory",
             question="Compare one, two and three inputs at the loaded T1 node",reference=REF,topology="CT18",
             run_set=[case],expanded=stats,changed=boundary,theory=a,windows="EVENT_INDEX.csv",probes="PROBE_MAP.csv",
             raw="results/<ID>/raw.csv",physical_review="PENDING",diagnostic_authorization="SCIENTIFIC_REVIEW_AUTHORIZED",
             next_step_authorized=False)
    text=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {case}
base_head: {head}
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

One independent .tran 0.01p 350p 0 0.01p 0. CT17 {PARENT}/{RID} at {REF}.
{boundary} Same models, 26 JJ, independent 1.033916924 mV 1/1/1 ps PWL.
Theory only {a}. No READ, reset or parameter adjustment.
Keep raw, logs and three stacked pages. Full 0..350, local 165..350 ps.
149 ordered finite columns, monotone native grid, only gap 0.17..0.19 ps,
grid residual <=1e-5 step, source errors <=1e-9 V, source area tolerance 1e-5 Phi0.
Half-open ps windows: bias 50..75, preset 75..150, initial 150..165,
COUNT 165..300, integration 165..330, final 300..340, tail 340..350.
Data, Carry and Extra activity and silence controls in the six single-input cases.
Use stored time, signed trapezoids, Phi0=2.067833848e-15 Wb, 0.30 mV markers.
Unwrap raw radians independently, use median initial phase and signed half-integer
crossings. Compare each JJ to its own voltage area, tolerance 0.20 vs reference,
residual <=0.03 turn. L9 bands 20.274/191.4931 uA +/- separation/3 throughout.
Compare B_J1 and B_J11, common and Carry areas, V/12 and KCL. Keep all anomalies.
Last state entry and last Carry markers are distinct. Mark late activity.
No automatic retry or physical acceptance. AWAITING_SCIENTIFIC_REVIEW.
"""
    files.update({"PREFLIGHT.md":text.encode(),"experiment.yaml":dump(cfg),"PROBE_MAP.csv":mapping,
        "PLOT_GROUPS.json":dump(plots),"EVENT_INDEX.csv":csv_bytes(events),
        "WRITE_INDEX.csv":csv_bytes([dict(preset="Data" if a["s"] else "none",
                                        source_ps=80 if a["s"] else "",expected_initial=a["s"],forced_ic=False)])})
    src.update(base=head,workflow_sha256={k:sha((HERE/k).read_bytes()) for k in
       ("v2","ct_v10.py","ct_v9.py","ct_v8.py","ct_v1.py","a4.py","a5.py","workflow.py","registry.py","postprocess.py","vault.py")},
       preregistration_sha256={k:sha(files[k]) for k in ("PREFLIGHT.md","experiment.yaml")})
    files["SOURCE_MANIFEST.json"]=dump(src)
    pins={k:sha(v) for k,v in files.items() if "/" not in k and k not in src["preregistration_sha256"]}
    pins["run.sh"]=src["runner_sha256"]
    files["CASE_MANIFEST.json"]=dump(dict(case=case,base=head,revision="CT",series=Path(CT_SERIES).name,
        delivery="server-local",experiment_risk_level="NORMAL",physical_review="PENDING",
        dt_ps=.01,stop_ps=350,columns=len(rows),signals=len(rows)-1,topology="CT18",
        sources_V=["V("+s.split()[1]+")" for s in stim],input_sha256=pins,
        default_pages=plots["default_pages"],receiver_boundaries=boundary,theory=a,calibration=proof,**stats))
    return files
