"""Independent CT-V1 fixtures and the fixed CT06 dual-input matrix."""
from collections import Counter
import csv
import json
import os
from pathlib import Path
import subprocess

from a4 import csv_bytes
from a5 import HERE, TREE, dump
from vault import BASE, CT, CT06, CT_SERIES, TS, A2_SERIES, SERIES, need, record, sha

PARENT=TS[6]
PIN="4e93c81f699a8b48e7bd71ed934ef32e9df88a45"
RUN="20261224_162750_x4J2CW"
SOURCE=Path(A2_SERIES)/PARENT
STOP=1000
T=500
READ=800
PRESET=200
DATA="LB_LINK_3_C1"
CARRY="LB_TS_CARRY_B1"
TARGET="XLB_T1_B1"
ARMS=("XLB_CB_3_C1","XLB_CB_CARRY_B1","XLB_CB_SHIFT_B1")
BOUNDARY="""B1 SUM retains jtl2 -> D2FF. B0 D2FF Q_SHIFT -> jtl2 -> SHIFT CB
remains connected and inactive. B1 Q_SHIFT still feeds the B2 shift arm.
B1 Carry retains the complete TS07 six sJTL -> CB -> B2 T1 chain.
B1 and B2 retain the original READ branches behind an ideal common source.
SHIFT, DONE and SAMPLE are held low. Preserve the B0/B1 Result paths.
Fixture 12 ohm shunts only at the remote cuts: quiet B0 SUM JTL input,
quiet B2 last column sJTL input, B0/B1 output JTL ends, B2 SUM JTL exit
and first B2-to-B3 sJTL exit. No equivalence claim for cut boundaries.
No BVM array, reducer, other bits or other ideal-source fanout branches.
Data and Carry each reuse a 2 ohm feed, dcsfq2 and jtl2 followed by
the respective original single-JJ final stage. The last sJTL output
is the actual CB input. There is no direct voltage drive at the merge."""


def parent(f):
    return subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never",
                                    "show",f"{PIN}:{SOURCE}/{f}"])


def circuit():
    rec,_=record(BASE,PARENT,RUN)
    need(rec["execution_head"]==PIN and rec["mechanical"]=="PASS")
    def verified(f):
        data=parent(f)
        need(sha(data)==rec["files"][f]["sha256"],"CT_PARENT_"+f)
        return data
    src=verified("deck.cir").decode().splitlines()
    drive=verified("stimulus.inc").decode().splitlines()
    files={}
    models={}
    lines=["* CT-V1 isolated TS07 Local B / B1 with matched independent launchers"]
    for row in src:
        if row.startswith(".param "):
            lines.append(row)
        if row.startswith(".include sources_work/"):
            path=row.split()[1]
            if "bvm_cell" in path or "02_BQ" in path:
                continue
            files[path]=verified(path)
            lines.append(row)
            body=[s.split() for s in files[path].decode().splitlines() if s.strip()]
            for r in body:
                if r[0].lower()==".subckt":
                    models[r[1]]=(r[2:],{w[0]:w[1:3] for w in body if w[0][0] in "BL"})
    need(len(files)==8 and len(models)==7)
    lines.append(".include stimulus.inc")
    original={s.split()[0]:s for s in src if s.startswith(("XLB_","RLB_"))}
    picked=set(ARMS)
    for b in (0,1):
        picked.update(f"XLB_{key}_B{b}" for key in (
            "JTL_SUM","D2","JTL_RESULT","RESULT","JTL_OUT","DC_SAMPLE",
            "JTL_SAMPLE","JTL_SHIFT","JTL_DONE"))
        picked.add(f"RLB__SAMPLE_B{b}")
    for b in (1,2):
        picked.update(f"XLB_{key}_B{b}" for key in ("T1","DC_READ","JTL_READ","JTL_SHIFT_PATH"))
        picked.add(f"RLB__READ_B{b}")
    picked.update(["XLB_CB_3_C2","XLB_SJTL_3_C2","XLB_CB_CARRY_B2","XLB_CB_SHIFT_B2",
                   "XLB_JTL_SUM_B2","XLB_SJTL_CARRY_B3","XLB_TS_CARRY_B2_S1",
                   "XLB_SJTL_CARRY_B2",*(f"XLB_SJTL_CARRY_B2_S{k}" for k in range(2,6))])
    need(picked<=original.keys(),"CT_CLOSURE")
    lines.extend(v for k,v in original.items() if k in picked)
    for side,stage in (("D","XLB_SJTL_3_C1"),("C","XLB_TS_CARRY_B1_S1")):
        _,_,end,kind=original[stage].split()
        need(kind=="sJTL" and end==(DATA if side=="D" else CARRY))
        lines.extend([f"RCT_{side} CT_{side} CT_{side}_IN 2",
                      f"XCT_DC_{side} CT_{side}_IN CT_{side}_DRV dcsfq2",
                      f"XCT_JTL_{side} CT_{side}_DRV CT_{side}_LINK jtl2",
                      f"{stage} CT_{side}_LINK {end} sJTL"])
    for n in ("LB_S_B0","LB_MERGE_3_C2","B_B0","B_B1","LB_A_D2_B2","LB_CARRY_B3_LINK_1"):
        lines.append(f"RCT_END_{n} {n} 0 12")
    cells={s.split()[0]:s.split()[1:] for s in lines if s.startswith("X")}
    taps=[k for k,r in cells.items() if "LB_T1_I_B1" in r]
    need(set(taps)==set(ARMS)|{TARGET} and len(cells)==sum(s.startswith("X") for s in lines))
    need([cells[k][:2] for k in ARMS]==[[n,"LB_T1_I_B1"] for n in (DATA,CARRY,"LB_SHIFT_MID_B1")])
    for r in cells.values():
        need(len(models[r[-1]][0])==len(r)-1,"CT_PINS")
    counts=Counter(r[-1] for r in cells.values())
    unit={k:sum(d.startswith("B") for d in v[1]) for k,v in models.items()}
    need(unit["T1"]==11 and unit["CB"]==2 and unit["sJTL"]==1)
    stats=dict(counts=dict(counts),jj_per_instance=unit,JJ=sum(n*unit[k] for k,n in counts.items()))
    biases=[s.replace("6100p","1000p") for s in drive if s.startswith("V_LB_BIAS") and s.split()[0].endswith(("_B1","_B2"))]
    need(len(biases)==6 and any(s.startswith("V_READ_B LB_CTRL_READ_RAW 0 PWL(0 0 980p 0 981p 1.2m 983p 1.2m 984p 0") for s in drive))
    return files,lines,cells,models,biases,stats


def schedule(case,correction_fs):
    k=CT.index(case)
    s=int("_S1" in case)
    target=20 if k>=4 else None
    if case in CT06:
        need(correction_fs==0,"CT06_NO_RETIMING")
        target=int(case[-2:])*(-1 if "_M" in case else 1)
        need(target in (-8,-4,-2,-1,1,2,4,8))
    elif k>=8:
        target=(-20,0,20)[(k-8)%3]
    need(type(correction_fs)==int and abs(correction_fs)<=5000 and correction_fs%10==0)
    need(k>=8 or correction_fs==0)
    d=[T] if k<2 or 4<=k<6 or k>=8 else []
    c=[T] if 2<=k<4 or 6<=k<8 else []
    if k>=8:
        c=[T+target+correction_fs/1000]
    if 4<=k<=7:
        (d or c).append(T+20)
    n=s+len(d)+len(c)
    return dict(s=s,data_ps=d,carry_ps=c,preset_ps=[PRESET] if s else [],read_ps=READ,
                Nd=len(d),Nc=len(c),target_interval_ps=target,correction_fs=correction_fs,
                interval_kind="C-D" if k>=8 else ("second-first" if k>=4 else "single"),
                count_state=n%2,carry_count=n//2,sum_count=n%2,after_read=0)


def stimulus(biases,a):
    rows=list(biases)
    for name,node,times in (("D","CT_D",a["preset_ps"]+a["data_ps"]),("C","CT_C",a["carry_ps"]),
                           ("READ_B","LB_CTRL_READ_RAW",[READ]),("SHIFT_B","LB_CTRL_SHIFT_RAW",[]),
                           ("DONE_B","LB_CTRL_DONE_RAW",[]),("SAMPLE_B","LB_CTRL_SAMPLE_RAW",[])):
        edges="".join(f" {t:g}p 0 {t+1:g}p 1.2m {t+3:g}p 1.2m {t+4:g}p 0" for t in times)
        rows.append(f"V_{name} {node} 0 PWL(0 0{edges} {STOP}p 0)")
    return rows


def events(case,a):
    rows=[]
    def add(phase,start,end,lo,hi,op="",role="",time="",state="",carry="",out=""):
        rows.append(dict(case=case,phase=phase,start_ps=start,end_ps_exclusive=end,
                    checkpoint_start_ps=lo,checkpoint_end_ps_exclusive=hi,operation=op,
                    role=role,source_start_ps=time,expected_T1=state,expected_carry=carry,
                    expected_sum=out,observed="",physical_review="PENDING"))
    add("BIAS",0,180,140,180,state=0)
    add("PREP",180,400,350,400,"COUNT" if a["s"] else "","preset D" if a["s"] else "quiet",
        PRESET if a["s"] else "",a["s"],0)
    add("INITIAL",400,460,400,460,state=a["s"])
    pulses={}
    for key,sig in (("data_ps","D"),("carry_ps","C")):
        for t in a[key]:
            pulses.setdefault(t,[]).append(sig)
    for t,tags in sorted(pulses.items()):
        add("COUNT",460,650,t,t+60,"COUNT","+".join(tags),t)
    add("SETTLE",650,800,720,780,state=a["count_state"],carry=a["carry_count"])
    add("READ",800,930,860,925,"READ","CLK",READ,0,out=a["sum_count"])
    add("FINAL",930,1000,940,990,state=0)
    return csv_bytes(rows)


def probes(cells,models,stim):
    rows={}
    def add(sig,a,b,group,desc):
        if sig in rows:
            need((a,b)==(rows[sig]["positive_from"],rows[sig]["negative_to"]))
            return
        rows[sig]=dict(ordinal=len(rows),signal=sig,probe_expression=sig,
                       unit={"t":"s","P":"rad","V":"V","I":"A"}[sig[0]],
                       group=group,meaning=desc,positive_from=a,negative_to=b)
    add("time","","","grid","Native JoSIM time")
    nets={n for pins in cells.values() for n in pins[:-1]}
    for line in stim:
        src,n,z=line.split()[:3]
        need(z=="0")
        add(f"V({n})",n,"0","source",src+" ideal PWL")
    for n in [DATA,CARRY,"LB_SHIFT_MID_B1","LB_T1_I_B1","LB_C_B1","LB_S_B1",
              "LB_READ_IN_B1","LB_READ_LINK_B1","LB_READ_B1","LB_A_D2_B1",
              "LB_Q_SHIFT_B0","LB_Q_SHIFT_B1","LB_Q_OUT_B1","LB_T1_I_B2","LB_READ_B2",
              "LB_SHIFT_D2_B0","LB_SHIFT_D2_B1","LB_DONE_D2_B0","LB_DONE_D2_B1",
              "LB_CARRY_MID_B2","LB_TS_CARRY_B2","LB_C_B2","LB_S_B2",
              *(f"LB_CARRY_B2_LINK_{k}" for k in range(1,5)),
              *(f"CT_{x}_{s}" for x in "DC" for s in ("IN","DRV","LINK"))]:
        need(n in nets,"CT_NET_"+n)
        add(f"V({n})",n,"0","node",n+" to ground"+(" / last sJTL output and CB input" if n in (DATA,CARRY) else ""))
    def dev(x,k,group):
        *nets,model=cells[x]
        ports,devices=models[model]
        pins=dict(zip(ports,nets))
        a,b=[pins.get(n,"0" if n=="0" else f"{n}|{x}") for n in devices[k]]
        for op in ("VP" if k.startswith("B") else "I"):
            desc={"V":"junction voltage","P":"raw phase rad, not event count","I":"branch current"}[op]
            add(f"{op}({k}|{x})",a,b,group,f"{x} {k} {desc}")
    for x in (*ARMS,TARGET):
        for k in models[cells[x][-1]][1]:
            dev(x,k,"merge")
    for x in ("XCT_DC_D","XCT_DC_C","XCT_JTL_D","XCT_JTL_C","XLB_SJTL_3_C1",
              "XLB_TS_CARRY_B1_S1","XLB_DC_READ_B1","XLB_JTL_READ_B1",
              "XLB_JTL_SUM_B1","XLB_SJTL_CARRY_B2","XLB_JTL_SHIFT_PATH_B1"):
        for k in models[cells[x][-1]][1]:
            if k.startswith("B") or k in ("L04","L6","L2"):
                dev(x,k,"interface")
    for b in (0,1):
        for k in ("B3","B4","L5","L7"):
            dev(f"XLB_D2_B{b}",k,"receiver")
        dev(f"XLB_RESULT_B{b}","L3","receiver")
    for k in ("L1","L9","B_J1"):
        dev("XLB_T1_B2",k,"receiver")
    ports=[f"V({DATA})",f"V({CARRY})"]
    common="V(LB_T1_I_B1)"
    store=f"I(L9|{TARGET})"
    carry="V(LB_C_B1)"
    groups=[]
    def page(name,title,signals,lo,hi):
        need(len(set(signals))==len(signals) and set(signals)<=set(rows))
        groups.append(dict(filename=name,title=title,signals=signals,window_ps=[lo,hi],
                           merge_exact_plateaus=False,a5_scale=name[:-5],ct_triggers=True))
    page("res.html","Overview | trigger markers / actual pins",[*ports,"V(LB_SHIFT_MID_B1)",
         common,store,carry,"V(LB_CTRL_READ_RAW)","V(LB_READ_B1)","V(LB_S_B1)"],0,STOP)
    page("res_collision.html","COUNT | CB arms and T1 | phase rad",[*ports,
         *(f"I(L4|{x})" for x in ARMS),common,f"I(L1|{TARGET})",f"V(B_J1|{TARGET})",
         f"P(B_J1|{TARGET})",store,carry],450,650)
    jj=[s for s,r in rows.items() if r["group"]=="merge" and s[0] in "PV"]
    need(len(jj)==34)
    page("res_junction.html","COUNT | CB x3 and T1 junction pairs | mV and rad",jj,450,650)
    for r in rows.values():
        pages="|".join(g["filename"] for g in groups if r["signal"] in g["signals"])
        r.update(default_page=pages,analysis_page=pages,generated_by_default=str(bool(pages)).lower())
    return list(rows),csv_bytes(list(rows.values())),dict(
        default_pages=[g["filename"] for g in groups],plot_groups=groups)


def build(case,head,calibration):
    if case.startswith("CT18_"):
        from ct_v10 import build as triple
        return triple(case,head,calibration)
    if case.startswith(("CT16_","CT17_")):
        from ct_v9 import build as isolated
        return isolated(case,head,calibration)
    if case.startswith("CT15_"):
        from ct_v8 import build as dual_pwl
        return dual_pwl(case,head,calibration)
    if case.startswith(("CT13_","CT14_")):
        from ct_v7 import build as train
        return train(case,head,calibration)
    if case.startswith("CT12_"):
        from ct_v6 import build as pwl_jtl
        return pwl_jtl(case,head,calibration)
    if case.startswith(("CT09_","CT10_","CT11_")):
        from ct_v5 import build as nocb
        return nocb(case,head,calibration)
    if case.startswith(("CT07_","CT08_")):
        from ct_short import build as short_build
        return short_build(case,head,calibration)
    files,lines,cells,models,biases,stats=circuit()
    need(stats["JJ"]==134)
    a=schedule(case,calibration.get("correction_fs",0))
    if CT.index(case)>=8:
        need(calibration["state"]==a["s"] and
             calibration["correction_fs"]==calibration["data_delay_fs"]-calibration["carry_delay_fs"])
    else:
        need(not calibration)
    if case in CT06:
        need(calibration["data_delay_fs"]==calibration["carry_delay_fs"]==(24750 if a["s"] else 24730))
        a["count_end_B2_expected"]=1
    stim=stimulus(biases,a)
    header,mapping,plots=probes(cells,models,stim)
    if case in CT06:
        bounds={"res.html":dict(V=[-1,1.6],I=[-60,250]),
                "res_collision.html":dict(V=[-1.5,2.2],I=[-200,450],P=[-3,25]),
                "res_junction.html":dict(V=[-2.5,2.5],P=[-30,30])}
        for g in plots["plot_groups"]:
            g["display_bounds"]=bounds[g["filename"]]
            if g["filename"]!="res.html":
                need(g["window_ps"]==[450,650])
                g["initial_ps"]=[500,580]
    lines+=[".tran 0.01p 1000p 0 0.01p 0"]+[".print "+n for n in header[1:]]+[".end"]
    src=dict(case=case,base=head,baseline_commit=PIN,baseline_run=RUN,parent=PARENT,
             sources={k.split("/")[1]:dict(sha256=sha(v),origin=str(SOURCE/k)) for k,v in files.items()},
             baseline_hashes={k:sha(parent(k)) for k in ("deck.cir","stimulus.inc")},
             workflow_sha256={f:sha((HERE/f).read_bytes()) for f in
                ("v2","ct_v1.py","workflow.py","postprocess.py","a5.py","vault.py","registry.py","a4.py")})
    for k,path in dict(runner=TREE/SERIES/"run_full_state.sh",driver=BASE/"josim",solver=BASE/"solver/josim-cli",
                       runtime_manifest=BASE/"solver.sha256",plotter=TREE/"scripts/josim-plot2.py").items():
        src[k+"_sha256"]=sha(path.read_bytes())
        need(src[k+"_sha256"]==json.loads(parent("SOURCE_MANIFEST.json"))[k+"_sha256"],"CT_TOOL")
    theory=dict(experiment_id=case,experiment_risk_level="NORMAL",delivery="server-local",
                question="How do loaded CB arrival intervals and preset affect T1 reception?",
                source_class="exploratory",authority_boundary="Driver and initialization screen only",
                parent=PARENT,run_set=[case],changed=["D/C trigger times","normal Data preset"],
                frozen=["topology","all device parameters","biases","receiver cuts","READ time","step"],
                topology=stats,probe_map="PROBE_MAP.csv",windows="EVENT_INDEX.csv",theory=a,
                calibration=calibration,raw="results/<ID>/raw.csv",physical_review="PENDING",
                diagnostic_authorization="SCIENTIFIC_REVIEW_AUTHORIZED",next_step_authorized=False)
    text=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {case}
base_head: {head}
diagnostic_authorization: SCIENTIFIC_REVIEW_AUTHORIZED
physical_review: PENDING

CT-V1 single independent transient at 0.01 ps, 0..1000 ps, all samples.
Source {PARENT}/{RUN} at {PIN}. See SOURCE_MANIFEST.json and sources_work.
{BOUNDARY}
{stats}
Theoretical only {a}
PWL voltage 1.2 mV 1/2/1 ps, positive source to ground. READ at 800 ps.
Bias ramps retained, ideal sources held through end. No forced initial state.
Zero-program and active controls via independent CT01 and CT02 S0/S1 cases.
Preload [180,400), static [400,460), formal [460,650), settled [720,780),
readout [800,930), final [940,990) ps. Trigger markers exclude quiet windows.
CT01/02 serve as single-launch timing anchors. Same-path source target 20 ps.
For paired launches subtract the isolated C-D delay skew at matched s.
Calibration provenance {calibration}. Actual peaks stored separately.
Required nonloading traces and signs in PROBE_MAP.csv. Missing evidence UNKNOWN.
Keep results/<ID>/raw.csv, logs and three native stacked pages in V2.
Mechanical: solver exit zero and clean log, {len(header)} ordered finite columns,
monotonic samples, step residual <=1e-5, registered 0.17..0.19 ps gap only,
PWL error <=1e-9 V, independent plot roundtrip, input and raw digests.
Read-only platform checks only. L9 initial band uses A4 T1 centers
20.274/191.4931 uA +/- one third separation, all samples. Check receiver
and quiet ports separately. Candidate times: native positive maxima in
>=0.30 mV regions on actual last sJTL outputs (first maximum on tie).
Independent launch evidence: driver/JTL/last-stage phase (unwrap raw rad),
paired signed V trapezoids on identical times / Phi0 2.067833848e-15 Wb,
net turns and terminal area within 0.20 of expected, phase-area difference
<=0.03; ordered activity, no extra winding. No conversion of any single
metric to SFQ count. No formal physical acceptance, margin, convergence,
or mechanism judgment. Stop on platform faults. No automatic retries,
parameter tuning, additional solves or scans. AWAITING_SCIENTIFIC_REVIEW.
"""
    if case in CT06:
        text+="""
CT06 dual-input matrix. Independent cold start. Reference S0/S1 CT05 Z00.
Keep full [450,650) ps stacked traces with initial viewport [500,580).
Same minimum axes per view and unit, expanding only if needed.
Interval from signed Carry minus Data positive activity peak times.
Keep all candidate peaks. Missing or ambiguous pairs are UNKNOWN.
Only a platform configuration or initialization fault pauses other cases.
Count/output anomalies and load interaction are retained, never retried.
"""
    files.update({"PREFLIGHT.md":text.encode(),"experiment.yaml":dump(theory),
                  "deck.cir":("\n".join(lines)+"\n").encode(),"stimulus.inc":("\n".join(stim)+"\n").encode(),
                  "PROBE_MAP.csv":mapping,"PLOT_GROUPS.json":dump(plots),"EVENT_INDEX.csv":events(case,a),
                  "WRITE_INDEX.csv":csv_bytes([dict(preset="Data" if a["s"] else "none",
                      source_ps=PRESET if a["s"] else "",expected_initial=a["s"],forced_ic=False)])})
    if case in CT06:
        ref_case,ref_run,ref_pin=(
            ("CT05_DC_S0_Z00","20261224_180920_Z7XhOx","cdb2616b9cd50cabc8d195b2bf7343ae8f836c89"),
            ("CT05_DC_S1_Z00","20261224_181124_cxTgG6","65bf7a66c3950ff29ae25ddec08f61afbd519c80"))[a["s"]]
        ref,_=record(BASE,ref_case,ref_run)
        need(ref["execution_head"]==ref_pin and ref["mechanical"]=="PASS","CT06_REFERENCE")
        for f in ("deck.cir","PROBE_MAP.csv","WRITE_INDEX.csv",*(k for k in files if k.startswith("sources_work/"))):
            need(sha(files[f])==ref["files"][f]["sha256"],"CT06_CHANGED_"+f)
        path=ref["files"]["stimulus.inc"]
        from vault import fetch
        original=fetch(BASE,path["path"],pin=path).decode().splitlines()
        need([s for s in original if not s.startswith("V_C ")]==
             [s for s in stim if not s.startswith("V_C ")],"CT06_OTHER_SOURCES")
        src["timing_reference"]=dict(case=ref_case,run_id=ref_run,input_commit=ref_pin)
    src["preregistration_sha256"]={k:sha(files[k]) for k in ("PREFLIGHT.md","experiment.yaml")}
    files["SOURCE_MANIFEST.json"]=dump(src)
    pins={k:sha(v) for k,v in files.items() if "/" not in k and k not in src["preregistration_sha256"]}
    pins["run.sh"]=src["runner_sha256"]
    files["CASE_MANIFEST.json"]=dump(dict(case=case,base=head,revision="CT",series="cb_t1_collision_v1",
        delivery="server-local",experiment_risk_level="NORMAL",physical_review="PENDING",
        dt_ps=.01,stop_ps=STOP,columns=len(header),signals=len(header)-1,
        sources_V=["V("+s.split()[1]+")" for s in stim],input_sha256=pins,
        default_pages=plots["default_pages"],receiver_boundaries=BOUNDARY,
        theory=a,calibration=calibration,**stats))
    return files


def prepare(case,head,calibration):
    files=build(case,head,calibration)
    dest=TREE/CT_SERIES/case
    dest.mkdir(mode=0o700,parents=True)
    (dest/"sources_work").mkdir()
    (dest/"run.sh").symlink_to(os.path.relpath(TREE/SERIES/"run_full_state.sh",dest))
    for k,v in files.items():
        with (dest/k).open("xb") as f:
            f.write(v)


def check_case(case,m,header):
    files=build(case.name,m["base"],m["calibration"])
    for k,v in files.items():
        need((case/k).read_bytes()==v,"CT_CONTENT_"+k)
    need(header[1:]==[r.split()[1] for r in files["deck.cir"].decode().splitlines() if r.startswith(".print ")])
