"""Six predeclared A4 inputs, using the A3 S2 deck and the V2 snapshot contract."""
import argparse
from collections import Counter, defaultdict
import csv
import io
import json
import os
from pathlib import Path
import subprocess as sp
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vault import BASE, SERIES, A2_SERIES, A1_STATES, A4, need, sha
from a2_dot8 import CELLS

PARENT = "2a270c65b14434ece41d20b19d36b8b03f438d05"
PARENT_CASE = "A3_S2_SEQ1107_990_1107"
PARENT_RUN = "20261223_213535_3mKCwS"
MODEL = "eb974b40059423d82cf608d8cfaa92e4bbca4b21"
TREE = BASE / "active"
SOURCE = Path(A2_SERIES) / PARENT_CASE
CASES = {d["case"]:d for d in json.loads((HERE/"a4_cases.json").read_bytes())}
need(tuple(CASES)==A4, "A4_CASES")
STATES = [s+".html" for s in A1_STATES]
OUTPUTS = ["res_first.html","res_second.html","res_third.html","res_fourth.html"]


def pretty(d):
    return (json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode()


def csv_bytes(rows):
    f = io.StringIO()
    w = csv.DictWriter(f,rows[0].keys(),lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def original(filename):
    return sp.check_output(["git","--no-optional-locks","-C",str(TREE),"-c","protocol.allow=never",
                            "show",PARENT+":"+str(SOURCE/filename)])


def bits(word, width):
    return [(word>>i)&1 for i in range(width)]


def ripple(initial, direct):
    """Count *new* inputs, not the resident bit. C_i is outgoing, not incoming."""
    outgoing, arrivals, result = [], [], 0
    carry = 0
    for i,n in enumerate(direct):
        arrivals.append(n+carry)
        total = arrivals[-1] + ((initial>>i)&1)
        result |= (total&1)<<i
        carry = total//2
        outgoing.append(carry)
    need(carry==0 and result==initial+sum(n<<i for i,n in enumerate(direct)), "A4_WIDTH")
    return arrivals,outgoing,result


def dependency(a,b):
    """A generate restarts a chain. Count generate plus successive propagates."""
    depth = longest = 0
    for u,v in zip(bits(a,10),bits(b,10)):
        depth = 1 if u and v else depth+1 if depth and u!=v else 0
        longest = max(longest, depth)
    return longest


def predict(spec):
    case, stop = spec["case"], spec["stop_ps"]
    policy = spec["strategy"]
    ii, skew = {"S0":(2640,0), "S2":(1530,400), "S3":(1530,0)}[policy]
    rows, transactions, local_checks = [], [], []
    need(len(spec["inputs"])==len(spec["expected"]), "A4_TASK_COUNT")
    need(all(len(v)==4 and all(type(b) is int and 0<=b<16 for b in v)
             for pair in [spec["weights"],*spec["inputs"]] for v in pair), "A4_VECTOR")

    def add(module, op, t, duration, label, plane="", **extra):
        end = t+duration
        tag = "R" if module=="Reducer" else module[-1]
        role = plane or (op[-1] if op.startswith("ACCEPT_") else "OUT" if tag=="R" else tag)
        row = dict(case=case, event=0, transaction=tx, module=module, operation=label,
                   action=op, entry=tag+str(tx), role=role, plane=plane, source_start_ps=t,
                   end_ps_exclusive=end, next_related_ps="", checkpoint_start_ps=end-40,
                   checkpoint_end_ps_exclusive=end-10, hold_check_start_ps="", hold_check_end_ps_exclusive="",
                   SE_R0_to_R3="", columns_C0_to_C3="", expected_plane_sum="", initial_T1="",
                   direct_LSB="", arrivals_LSB="", carry_out_LSB="", expected_T1="", expected_D2="",
                   expected_RESULT="", expected_handoff="", expected_REDUCER="", expected_OUT="",
                   expected_spill_or_overflow=0, observed_state="", observed_OUT="", measured_pin_time_ps="",
                   physical_review="PENDING", simulation_stop_ps=stop)
        for k,val in extra.items():
            row[k] = ";".join(map(str,val)) if isinstance(val,list) else val
        rows.append(row)

    for tx, pair in enumerate(spec["inputs"],1):
        start = 400+(tx-1)*ii
        sa,sb,read = start+1440,start+1840,start+2240
        values = [sum(x*w for x,w in zip(v,weights)) for v,weights in zip(pair,spec["weights"])]
        a,b = values
        need([a,b,a+b]==spec["expected"][tx-1], "A4_ORACLE")
        banks = {}
        for side, x, w, value, begin, sample in zip("AB",pair,spec["weights"],values,(start,start+skew),(sa,sb)):
            chain = "Local"+side
            reg = "Result"+side
            t1, arithmetic = 0, []
            for p in (3,2,1,0):
                t = begin+(3-p)*360
                mask = [(v>>p)&1 for v in x]
                cols = [sum(en*((wt>>j)&1) for en,wt in zip(mask,w)) for j in range(4)]
                contribution = sum(wt*en for wt,en in zip(w,mask))
                direct = cols+[0]*6
                arrivals,carry,acc = ripple(t1,direct)
                need(acc==t1+contribution, "A4_COLUMN_ORDER")
                add(chain,f"COUNT_P{p}",t,180,"PLANE_COUNT",f"P{p}",SE_R0_to_R3="".join(map(str,mask)),
                    columns_C0_to_C3=cols,expected_plane_sum=contribution,initial_T1=t1,direct_LSB=direct,
                    arrivals_LSB=arrivals,carry_out_LSB=carry,expected_T1=acc,expected_D2=0)
                add(chain,f"READ_P{p}",t+180,90,"READ_T1",f"P{p}",initial_T1=acc,
                    direct_LSB=[0]*10,arrivals_LSB=[0]*10,carry_out_LSB=[0]*10,expected_T1=0,expected_D2=acc)
                t1 = acc*2 if p else 0
                if p:
                    need(t1<1024,"A4_SHIFT_SPILL")
                    add(chain,f"SHIFT_P{p}",t+270,90,"SHIFT",f"P{p}",initial_T1=0,
                        direct_LSB=bits(t1,10),arrivals_LSB=bits(t1,10),carry_out_LSB=[0]*10,
                        expected_T1=t1,expected_D2=0)
                arithmetic.append(dict(plane=p,mask="".join(map(str,mask)),columns=cols,
                                       plane_sum=contribution,count=acc,shift=t1 if p else None))
            done = begin+1350
            need(acc==value and done+90<=sample, "A4_CAPTURE")
            add(chain,"DONE",done,90,"DONE",initial_T1=0,direct_LSB=[0]*10,arrivals_LSB=[0]*10,
                carry_out_LSB=[0]*10,expected_T1=0,expected_D2=0,expected_handoff=value)
            # The same DONE source captures this word on a DIFFERENT storage resource.
            add(reg,"DONE",done,90,"DONE",expected_RESULT=value)
            add(reg,"SAMPLE_"+side,sample,90,"SAMPLE",expected_RESULT=0,expected_handoff=value)
            banks[side] = dict(inputs=x,planes=arithmetic,expected_result=value,
                               chain_ps=[begin,done+90],result_reservation_ps=[done,sample+90])
            local_checks.append((chain,tx,begin,done+90,reg,done,sample+90))
        for side, t, stored, value in (("A",sa,0,a),("B",sb,a,b)):
            direct = bits(value,11)
            arrivals,carry,total = ripple(stored,direct)
            add("Reducer","ACCEPT_"+side,t,400,"SAMPLE",initial_T1=stored,direct_LSB=direct,
                arrivals_LSB=arrivals,carry_out_LSB=carry,expected_REDUCER=total,expected_handoff=value)
        add("Reducer","REDUCE_READ",read,400,"READ",initial_T1=total,direct_LSB=[0]*11,
            arrivals_LSB=[0]*11,carry_out_LSB=[0]*11,expected_REDUCER=0,expected_OUT=total)
        transactions.append(dict(tx=tx,start_A_ps=start,start_B_ps=start+skew,sample_A_ps=sa,
            sample_B_ps=sb,read_ps=read,release_ps=read+400,expected_A=a,expected_B=b,expected_OUT=total,
            nominal_peak_fs=read*1000+27540 if total else None,local=banks,
            reducer_states=[0,a,total,0],longest_carry_dependency=dependency(a,b)))
    need(transactions[-1]["release_ps"]==stop, "A4_STOP")
    free = {}
    for chain,tx,begin,release,reg,done,clear in local_checks:
        need(begin>=free.get(chain,0) and done>=free.get(reg,0), "A4_OWNERSHIP")
        free[chain],free[reg] = release,clear
    rows.sort(key=lambda r:(r["source_start_ps"],r["module"]))
    by_resource = defaultdict(list)
    for n,r in enumerate(rows,1):
        r["event"]=n
        by_resource[r["module"]].append(r)
    for group in by_resource.values():
        for i,r in enumerate(group):
            nxt = group[i+1]["source_start_ps"] if i+1<len(group) else stop
            need(r["end_ps_exclusive"]<=nxt, "A4_OVERLAP")
            r["next_related_ps"]=nxt
            if nxt > r["end_ps_exclusive"]:
                r["hold_check_start_ps"],r["hold_check_end_ps_exclusive"] = nxt-40,nxt-10
    return dict(**spec,interval_ps=ii,skew_ps=skew,transactions=transactions,
                evidence="theory only, S3 uses independent chain and result ownership",
                policy_reference=MODEL,producer="A4 case arithmetic and fixed source offsets",
                source_peak_offset_fs=27540),rows


def drives(pred,rows):
    """One CLEAR per bank. No WL/BL write pulse on an all-zero row."""
    from collections import defaultdict
    pulses=defaultdict(list)
    writes=[]
    for side,weights in zip("AB",pred["weights"]):
        programmed=[0]*4
        for i in range(-1,4):
            clear=i<0
            if not clear and not weights[i]:
                continue
            t=15+50*(i+1)
            cols=list(range(4)) if clear else [b for b in range(4) if weights[i]>>b&1]
            amp="-400u" if clear else "400u"
            for r in range(4) if clear else (i,):
                pulses[f"I_WL_{side}_R{r}"].append((t,amp,10))
            for j in cols:
                pulses[f"I_BL_{side}_C{j}"].append((t,amp,10))
            if not clear:
                programmed[i]=weights[i]
            writes.append(dict(local=side,operation="CLEAR" if clear else "WRITE",source_start_ps=t,
                end_ps=t+11,WL="all" if clear else f"R{i}",
                BL="all" if len(cols)==4 else ";".join(f"C{j}" for j in cols),
                source_uA=-400 if clear else 400,
                expected_W_R0_to_R3="/".join(f"{v:04b}"[::-1] for v in programmed)))
    for r in rows:
        module,act,t = r["module"],r["action"],r["source_start_ps"]
        side=module[-1]
        if act.startswith("COUNT_"):
            for i,b in enumerate(r["SE_R0_to_R3"]):
                if b=="1":
                    pulses[f"I_SE_{side}_R{i}"].append((t,"480u",6))
        elif module=="Reducer":
            if act=="REDUCE_READ":
                pulses["V_REDUCE_READ"].append((t,"1.2m",3))
        elif module.startswith("Local"):
            op=act.split("_")[0]
            amp,end=("1.2m",3) if op=="READ" else ("1.033916924m",2)
            pulses[f"V_{op}_{side}"].append((t,amp,end))
        elif act.startswith("SAMPLE"):
            pulses["V_SAMPLE_"+side].append((t,"1.2m",3))
    stim=[]
    actual={}
    stop=pred["stop_ps"]
    for row in original("stimulus.inc").decode().splitlines():
        name=row.split()[0]
        if "BIAS" in name:
            need(row.endswith("6100p 1.8m)"),"A4_RAIL")
            stim.append(row.replace("6100p",f"{stop}p"))
            continue
        seq=pulses.pop(name,[])
        actual[name]=[v[0] for v in seq]
        transitions="".join(f" {t}p 0 {t+1}p {amp} {t+d}p {amp} {t+d+1}p 0" for t,amp,d in seq)
        stim.append(row.split("PWL(")[0]+"PWL(0 0"+transitions+f" {stop}p 0)")
    need(not pulses and len(stim)==126 and len(actual)==33, "A4_SOURCES")
    need(sum(len(v) for k,v in actual.items() if k.startswith("V_"))==19*len(pred["inputs"]), "A4_CLOCKS")
    return ("\n".join(stim)+"\n").encode(),csv_bytes(writes),actual


def plotting(pred):
    n=len(pred["inputs"])
    spec=json.loads(original("PLOT_GROUPS.json"))
    pages=STATES+OUTPUTS[:n]
    groups=spec["plot_groups"]
    outputs=[]
    for name,w in zip(pages[3:],pred["transactions"]):
        t=w["read_ps"]
        outputs.append(dict(groups[3],filename=name,title=f"TX{w['tx']} REDUCE_READ / theory {w['expected_OUT']}",
                            window_ps=[t-60,t+60],a3_markers="all"))
    groups=groups[:3]+outputs+groups[6:]
    for g in groups:
        if g["window_ps"]==[0,6100]:
            g["window_ps"]=[0,pred["stop_ps"]]
    for g,mod in zip(groups,("ResultA","ResultB","Reducer")):
        g["a3_markers"]=mod
    probes=list(csv.DictReader(original("PROBE_MAP.csv").decode().splitlines()))
    for r in probes:
        for field in ("default_page","analysis_page"):
            r[field]=r[field].replace("|".join(OUTPUTS[:3]),"|".join(OUTPUTS[:n]))
    return dict(default_pages=pages,plot_groups=groups),csv_bytes(probes)


def definitions(case):
    pred,rows=predict(CASES[case])
    stim,writes,times=drives(pred,rows)
    template=original("deck.cir")
    old=b".tran 0.01p 6100p 0 0.01p 0"
    need(template.count(old)==1,"A4_PARENT_TRAN")
    deck=template.replace(old,f".tran 0.01p {pred['stop_ps']}p 0 0.01p 0".encode())
    plots,probes=plotting(pred)
    files={"deck.cir":deck,"stimulus.inc":stim,"WRITE_INDEX.csv":writes,"EVENT_INDEX.csv":csv_bytes(rows),
           "PLOT_GROUPS.json":pretty(plots),"PROBE_MAP.csv":probes,"PREDICTION.json":pretty(pred)}
    return pred,rows,times,files


def closure():
    sources=json.loads(original("SOURCE_MANIFEST.json"))["sources"]
    cells={}
    files={}
    for f,item in sources.items():
        name="sources_work/"+f
        raw=original(name)
        need(sha(raw)==item["sha256"], "A4_SOURCE")
        files[name]=raw
        lines=[v.strip().split() for v in raw.decode().splitlines() if v.strip() and not v.strip().startswith("*")]
        names=[v[1] for v in lines if v[0].lower()==".subckt"]
        if names:
            need(len(names)==1 and names[0] not in cells,"A4_SUBCKT")
            cells[names[0]]=sum(v[0][0].upper()=="B" for v in lines)
    instances=Counter(l.split()[-1] for l in original("deck.cir").decode().splitlines() if l.startswith("X"))
    need(len(files)==10 and instances==CELLS and sum(cells[c]*n for c,n in instances.items())==1780,"A4_JJ")
    return files


def check_case(case,m,header,pages,spec):
    pred,rows,times,files=definitions(case.name)
    need(m["prediction"]==pred and m["event_count"]==len(rows) and m["pwl_rising_ps"]==times
         and m["physical_review"]=="PENDING" and m["weights"]==pred["weights"]
         and m["stop_ps"]==pred["stop_ps"] and m["dt_ps"]==0.01 and m["JJ"]==1780 and m["counts"]==CELLS,
         "A4_MANIFEST")
    for n,b in {**files,**closure()}.items():
        need((case/n).read_bytes()==b,"A4_CONTENT_"+n)
    need(len(header)==325 and header[1:]==[l.split()[1] for l in files["deck.cir"].decode().splitlines()
                                          if l.startswith(".print ")], "A4_PROBES")
    need(pages==STATES+OUTPUTS[:len(pred["inputs"])], "A4_PAGES")
    source=json.loads((case/"SOURCE_MANIFEST.json").read_bytes())
    need(source["baseline_commit"]==PARENT and source["model_commit"]==MODEL,"A4_PARENT")
    for f in ("PREDICTION.json","experiment.yaml","PREFLIGHT.md"):
        need(sha((case/f).read_bytes())==source["preregistration_sha256"][f],"A4_PREREG")
    for f in ("a4.py","a4_cases.json","a4_rules.json","a4_reference.json","a4_diagnostics.py","workflow.py"):
        need(sha((HERE/f).read_bytes())==source["workflow_sha256"][f],"A4_TOOLS")
    if case.name in A4[:3]:
        need(m["diagnostics"]==json.loads((HERE/"a4_rules.json").read_bytes()), "A4_RULES")
    else:
        need(m["diagnostics"] is None, "A4_RECORD_ONLY")
    return sha(files["PREDICTION.json"])


def prepare(name):
    """Materialize one case from its frozen S2 parent. Never starts a solve."""
    need(name in A4, "A4_CASE")
    base = sp.check_output(["git","-C",str(TREE),"rev-parse","HEAD"],text=True).strip()
    case = TREE/A2_SERIES/name
    need(not case.exists() and not case.is_symlink(), "A4_EXISTS")
    pred,rows,times,files = definitions(name)
    count, stop = len(pred["inputs"]),pred["stop_ps"]
    group = json.loads(files["PLOT_GROUPS.json"])
    diagnostics = name in A4[:3]
    rules = json.loads((HERE/"a4_rules.json").read_bytes()) if diagnostics else None
    authorization = "SCIENTIFIC_REVIEW_AUTHORIZED" if diagnostics else "NOT_GRANTED"
    parts = closure()
    ref = json.loads(original("CASE_MANIFEST.json"))
    ref.pop("samples")
    ref.pop("prediction")
    sources = {p.split("/")[1]:dict(origin=str(SOURCE/p),sha256=sha(v)) for p,v in parts.items()}
    shared = TREE/SERIES/"run_full_state.sh"
    ctrl = dict(local_each=dict(READ=40*count,SHIFT=30*count,DONE=10*count,SAMPLE=10*count),
                REDUCE_READ=11*count)
    spec = f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {name}
base_head: {base}
physical_review: PENDING
diagnostic_authorization: {authorization}

A4 targeted exploration, one continuous JoSIM transient. No rerun, search,
topology or device change. Prior A3 input {PARENT}.
Question for joint review: are the directed partial words, carries and
resource owners preserved in the {pred['strategy']} source schedule?
A/B unsigned weights {pred['weights']}, inputs {pred['inputs']}.
Theoretical (A,B,sum) {pred['expected']}. Only the declared stimulus and
stop differ. deck.cir except stop, all 10 sources, 1780 JJ and all 324
ordered probes fixed. C2 per-cell BQ, J1221, Local 557111111, reducer
5571111111 with carry-only B10. No intermediate 12 ohm shunts. Original
driver, two 747 JJ Locals and 286 JJ reducer. No 4x7 or direct-input
array baseline used. Conditions, positions and directions in
SOURCE_MANIFEST.json, PROBE_MAP.csv and PREDICTION.json.

One CLEAR at 15 ps, then 65/115/165/215 ps only for nonempty row writes.
C0 LSB. WL/BL -400/+400 uA, 1/9/1 ps. Selected SE 480 uA per row, 1/5/1 ps.
All current drives from ground into named nodes. No inter-task rewrite,
restart, reset or skipped clock. T1 bias +1.8 mV at 10 ps through stop.
Independent A/B READ, SHIFT, DONE, SAMPLE, REDUCE_READ unchanged: 1.2 mV
1/2/1 ps for READ and SAMPLE via 2 ohm/dcsfq2/jtl2, 1.033916924 mV
1/1/1 ps for SHIFT/DONE via jtl2. See stimulus.inc and WRITE_INDEX.csv.
.tran 0.01p {stop}p 0 0.01p 0
COUNT_A 400 ps then II {pred['interval_ps']} ps, B offset {pred['skew_ps']} ps.
Planes every 360 ps, READ +180, SHIFT or DONE +270. A/B sample and
reduction READ +1440/+1840/+2240 ps from A, 400 ps read guard.
Nominal nonzero peak +27.54 ps from reduction READ. Zero has no marker.
EVENT_INDEX.csv separates Local chain, Result and Reducer by transaction.
A single DONE has distinct chain and capture entries. A single SAMPLE
also triggers ACCEPT. Windows never clip at unrelated resource edges.

Mechanical QA: frozen runner, source hashes, solver exit 0, clean log,
raw.csv unchanged and finite with time + 324 unique probes. Original
V2 native grid checks, monotone 0 to stop within two steps (1e-8 ps
tolerance), <=1e-5 step residual, sole allowed gap [0.17,0.19] ps.
All 24 drive currents within 1e-12 A of PWL. Pinned voltage source times.
Classic stacked dark state pages full time, joint exact plateau merging
only, 17-digit roundtrip. One OUT page per read [-60,+60) ps, shared
voltage axis. Check all displayed samples, labels, 5% axis pads and hashes.
Preserve results/<ID>/raw.csv, snapshots, traces, logs, registration and
gallery. Repair postprocessing only against the retained raw. No ZIP/Drive.

Read-only evidence only per CASE_MANIFEST.json diagnostics and frozen
a4_rules.json, a4_reference.json. Same signed native time axis. State
windows [end-40,end-10) ps plus hold to next relevant operation. Full
BVM retention and read disturbance from 350 ps. Compare slot areas to
predicted input/carry counts within 0.10 Phi0. Port-specific thresholds
in manifest, no adjustment on A4. Missing data never imply zero. No JJ
phase, QB individual output, transmission, margin, or physical verdict.
A diagnostic disagreement is not a solver failure. Retain all evidence.
No new action implied by this run. STOP / AWAITING_SCIENTIFIC_REVIEW.
"""
    if not diagnostics:
        spec = spec.split("Read-only evidence only per")[0] + (
            "Record only per owner update. No waveform audit, decoding, integration or interpretation.\n"
            "Keep the theoretical resource windows, native data and default plots as declared.\n"
            "Physical review remains with the owner and ChatGPT. AWAITING_SCIENTIFIC_REVIEW.\n")
    files["PREFLIGHT.md"] = spec.encode()
    files["experiment.yaml"] = pretty(dict(experiment_id=name,experiment_risk_level="NORMAL",
        delivery="server-local",source_class="exploratory",strategy=pred["strategy"],
        question="Compare directed stress, timing and transaction ownership against the preregistered reference",
        run_set=[dict(condition=name,transient_count=1,continuous=True)],
        changed=["weights","input vectors","source schedule","stop"],
        frozen=["circuit","sources","load","bias","pulse shapes","time step","probe set","tools"],
        source="SOURCE_MANIFEST.json",timing_ps=dict(step=0.01,stop=stop),
        windows=["EVENT_INDEX.csv","PLOT_GROUPS.json"],probes=["PROBE_MAP.csv"],
        expected_qa=["identity","JJ","labels","finite","grid","PWL","roundtrip","publication"],
        scientific_review_authorization=authorization,
        interpretation_ceiling="Documented diagnostics only" if diagnostics else "mechanical QA only",
        human_gate=dict(state="AWAITING_SCIENTIFIC_REVIEW",next_step_authorized=False)))
    parent=dict(case=PARENT_CASE,run_id=PARENT_RUN,actual_inputs_commit=PARENT)
    tools=["v2","workflow.py","registry.py","vault.py","postprocess.py","index_run.py","a3_pipeline.py",
           "a4.py","a4_cases.json","a4_rules.json","a4_reference.json","a4_diagnostics.py"]
    src=dict(case=name,base=base,parents=[parent],design_revision="A4",baseline_commit=PARENT,
             circuit_revision="A2",model_commit=MODEL,sources=sources,
             runner_sha256=sha(shared.read_bytes()),driver_sha256=sha((BASE/"josim").read_bytes()),
             runtime_manifest_sha256=sha((BASE/"solver.sha256").read_bytes()),
             solver_sha256=sha((BASE/"solver/josim-cli").read_bytes()),
             plotter_sha256=sha((TREE/"scripts/josim-plot2.py").read_bytes()),
             workflow_sha256={f:sha((HERE/f).read_bytes()) for f in tools},
             helpers={f:sha((TREE/"scripts/bvmtools"/f).read_bytes()) for f in ("sfq.py","waveform.py")},
             preregistration_sha256={f:sha(files[f]) for f in ("PREFLIGHT.md","PREDICTION.json","experiment.yaml")})
    files["SOURCE_MANIFEST.json"]=pretty(src)
    pins={n:sha(v) for n,v in files.items() if n not in src["preregistration_sha256"]}
    pins["run.sh"]=src["runner_sha256"]
    ref.update(case=name,revision="A4",base=base,parents=[parent],prediction=pred,weights=pred["weights"],
        weight_loads_per_local=1,initialization="one CLEAR; only set requested one bits",
        stop_ps=stop,event_count=len(rows),expected_result_sequence=[v[2] for v in pred["expected"]],
        default_pages=group["default_pages"],pwl_rising_ps=times,expected_control_receptions=ctrl,
        source_ps={mod:[r["source_start_ps"] for r in rows if r["module"]==mod]
                   for mod in ("LocalA","LocalB","ResultA","ResultB","Reducer")},
        timing_ps=dict(period=pred["interval_ps"],first_count=400,B_skew=pred["skew_ps"],
                       plane=360,count_to_read=180,ctrl=90,sample_a_to_b=400,sample_b_to_reduce_read=400,reduce_read_guard=400),
        nominal_peak_ps=[v["nominal_peak_fs"]/1000 if v["nominal_peak_fs"] is not None else None
                         for v in pred["transactions"]],diagnostics=rules,input_sha256=pins,
        checkpoints=dict(reference="separate resource reservation",offsets_ps=[-40,-10],interval="[start,end)"))
    files["CASE_MANIFEST.json"]=pretty(ref)
    case.mkdir(mode=0o700)
    (case/"sources_work").mkdir()
    (case/"run.sh").symlink_to(os.path.relpath(shared,case))
    for n,v in {**files,**parts}.items():
        with (case/n).open("xb") as f:
            f.write(v)
    print(name,stop,len(rows),"resource events",len(group["default_pages"]),"pages")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case",choices=A4)
    prepare(parser.parse_args().case)
