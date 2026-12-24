"""Fixed Local time-separation circuits. No solver or waveform analysis."""
from collections import Counter
import csv
from functools import lru_cache
import json
import os
from pathlib import Path
import subprocess

from a4 import csv_bytes
from a5 import HERE, TREE, dump
from vault import BASE, A2_SERIES, SERIES, A5, TS, need, record, sha

PARENTS=(
    (A5[1],"20261224_120138_cRtEQd","236dde89eccbf8ecc6f27a764e43f520ed3e6c78"),
    (A5[0],"20261224_115440_45kl7O","2f2f707fc044a0c934755a685fa6b69e07d5c7b2"),
)
CARRY=[5,5,7,1,1,1,1,1,1]
# (parent index, data-delay variant, added carry stages per selected path)
VARIANTS=((0,0,4),(0,1,0),(1,0,4),(1,1,0),(0,0,2),(1,0,2),(0,0,1),(1,0,1))
CARRY_REFERENCES=(
    (TS[0],"20261224_130338_NFKH9x","e7b75148524cac40e00c74648d13221d9a6ae48e"),
    (TS[2],"20261224_142609_hmsHCd","0f5ef66cfe8d86fee183a0d2e84e0754bb9a82e1"),
)
TWO_STAGE_REFERENCES=(
    (TS[4],"20261224_154834_yA6wO3","cf07459414e6f27e104c066b265d5acde9ca3e22"),
    (TS[5],"20261224_155718_lOAtWR","a7ecf7f8f14410c2e90da774fe9e6cec5da332a3"),
)
LONG_PATHS=(((1880,"B",513),(2290,"A",129),(3050,"B",259)),((3010,"A",540),))



@lru_cache(None)
def frozen(pin,source,name):
    return subprocess.check_output(["git","-C",TREE,"-c","protocol.allow=never",
                                    "show",f"{pin}:{source}/{name}"])


def plans(i,extra):
    for side in "AB":
        l=f"L{side}_"
        if i==0:
            for b in range(1,4):
                yield (f"X{l}CB_CARRY_B{b}",l+f"CARRY_MID_B{b}",l+f"TS_CARRY_B{b}",extra)
        else:
            for b,n in enumerate((12,8,4)):
                yield (f"X{l}CB_3_C{b}",l+f"LINK_3_C{b}",l+f"TS_DATA_C{b}",n)


def change(i,original,extra):
    deck=original("deck.cir").decode().splitlines()
    for target,old,end,n in plans(i,extra):
        j,=[j for j,s in enumerate(deck) if s.startswith(target+" ")]
        inst,src,out,cell=deck[j].split()
        need(src==old and cell=="CB" and not any(end in r for r in deck),"TS_TARGET")
        chain=[src]+[f"{end}_D{k}" for k in range(1,n)]+[end]
        stages=[f"X{end}_S{k} {a} {b} sJTL" for k,(a,b) in enumerate(zip(chain,chain[1:]),1)]
        deck[j:j+1]=stages+[f"{inst} {end} {out} CB"]
    return deck


def verify(i,deck,files,original,extra):
    # Reverse only the designated sJTL insertions at the six CB inputs.
    # Every existing device, load, source, include and analysis line must match.
    stripped=[s for s in deck if not s.startswith(".print ")]
    for target,old,end,n in plans(i,extra):
        j,=[j for j,s in enumerate(stripped) if s.startswith(target+" ")]
        x,node,out,cb=stripped[j].split()
        need(node==end and cb=="CB")
        for k in range(n,0,-1):
            name,a,b,kind=stripped[j-n+k-1].split()
            need(name==f"X{end}_S{k}" and b==node and kind=="sJTL")
            need(sum(r.split().count(node) for r in stripped)==2,"TS_TAP")
            node=a
        need(node==old)
        stripped[j-n:j+1]=[f"{x} {old} {out} CB"]
    need(stripped==[r for r in original("deck.cir").decode().splitlines()
                    if not r.startswith(".print ")],"TS_REVERSE_DIFF")
    units={}
    for path in [s.split()[1] for s in deck if s.startswith(".include sources_work/")]:
        rows=[s.split() for s in files[path].decode().splitlines() if s.strip()]
        if path=="sources_work/00_jjmit.cir":
            need(not any(r[0][0].upper() in ("X","B") for r in rows))
            continue
        cell,=[r[1] for r in rows if r[0].lower()==".subckt"]
        need(not any(r[0].upper().startswith("X") for r in rows),"TS_NESTED")
        units[cell]=sum(r[0].upper().startswith("B") for r in rows)
    instances=[s.split() for s in deck if s.startswith("X")]
    counts=Counter(r[-1] for r in instances)
    need(len({r[0].upper() for r in instances})==len(instances))
    totals={k:v*units[k] for k,v in counts.items()}
    parts=Counter()
    for r in instances:
        parts["local_"+r[0][2] if r[0].startswith(("XLA_","XLB_")) else "reducer"]+=units[r[-1]]
    added=48 if i else 6*extra
    local=747+added//2
    need(parts==dict(local_A=local,local_B=local,reducer=286) and units["sJTL"]==1
         and counts["sJTL"]==118+added and sum(totals.values())==1780+added,"TS_EXPANSION")
    return dict(counts=dict(counts),JJ_by_cell=totals,partition_JJ=dict(parts),JJ=sum(totals.values()),
                jj_per_instance=units,carry_local_sjtl=[v+extra if k<3 else v for k,v in enumerate(CARRY)],
                data_delay_sjtl=[0]*4 if i==0 else [12,8,4,0],added_sjtl=added)


def instruments(i,deck,original,long9,short):
    extended=long9 or short
    target="A" if long9 else "B"
    rows=list(csv.DictReader(original("PROBE_MAP.csv").decode().splitlines()))
    mapped={r["signal"]:r for r in rows}
    need(len(rows)==len(mapped)==345)
    devices={s.split()[0]:s.split()[1:] for s in deck if s.startswith("X")}
    def probe(name,a,b,desc):
        if name not in mapped:
            row=dict(ordinal=len(rows),signal=name,probe_expression=name,
                     unit=dict(I="A",V="V",P="rad")[name[0]],group="ts_path",
                     positive_from=a,negative_to=b,meaning=desc)
            rows.append(row)
            mapped[name]=row
        else:
            mapped[name]["meaning"]=desc
        return name
    def node(n,meaning):
        return probe(f"V({n})",n,"0",meaning)
    def arm(dev,x,a,b,desc):
        return probe(f"I({dev}|{x})",a,b,desc)
    def jj(dev,x,a,b):
        return [probe(f"{op}({dev}|{x})",a+"|"+x,b+"|"+x if b!="0" else b,
                      f"{x} {dev} {a} to {b}") for op in "VP"]
    pages=[]
    def page(key,title,signals,start=0,stop=6100,selector="all",family=None,flat=False,**extra):
        pages.append(dict(filename="res_"+key+".html",title=title,signals=list(dict.fromkeys(signals)),
                          window_ps=[start,stop],merge_exact_plateaus=flat,a3_markers=selector,
                          a5_scale=family or key,**extra))
    if extended:
        # Keep both A5 diagnostic sets regardless of the stimulus parent.
        other,bit=("B",1) if long9 else ("A",2)
        for n in range(1,5):
            node(f"L{other}_CARRY_B{bit}_LINK_{n}",f"Original B{bit-1} to B{bit} sJTL output")
        node(f"L{other}_SHIFT_MID_B{bit}","SHIFT CB input")
        branch=f"XL{other}_CB_SHIFT_B{bit}"
        arm("L4",branch,"4|"+branch,f"L{other}_T1_I_B{bit}","SHIFT CB output")
        sources={r[0]:r[1:3] for r in map(str.split,original("stimulus.inc").decode().splitlines()) if r}
        controls={"V_REDUCE_READ":"SRC_REDUCE_READ"}
        for side in "AB":
            for op in ("READ","SHIFT","DONE","SAMPLE"):
                controls[f"V_{op}_{side}"]=f"L{side}_CTRL_{op}_RAW"
        for src,net in controls.items():
            need(sources[src]==[net,"0"],"TS_SOURCE_ENDPOINT")
            node(net,src+" PWL source, not the loaded receiver")
    collision=[]
    focus=[]
    for side in "AB":
        l=f"L{side}_"
        x="X"+l
        local=[]
        for b in range(4):
            for r in range(4):
                qb=x+f"BQ_R{r}C{b}"
                sl,merge,cell=devices[qb]
                need(cell=="BQ" and sl==l+f"SL_R{r}C{b}" and merge==l+f"MERGE_{r}_C{b}")
                local.append(arm("L3",qb,"4|"+qb,merge,"Individual QB output arm into "+merge))
                node(merge,"QB output voltage at merge node, may include upstream CB")
            data=x+f"CB_3_C{b}"
            tail=node(l+f"LINK_3_C{b}","J1221 tail before optional data delay")
            di=node(devices[data][0],data+" input after delay" if i and b<3 else
                    "J1221 tail and actual "+data+" input (same net)")
            local.extend([tail,di])
            if not b:
                continue
            carry=x+f"CB_CARRY_B{b}"
            cell=x+f"T1_B{b}"
            common=l+f"T1_I_B{b}"
            need(devices[data][1]==devices[carry][1]==devices[cell][0]==common)
            pre=node(l+f"CARRY_MID_B{b}","Original carry tail before extra stages")
            ci=node(devices[carry][0],carry+" input after delay" if not i else
                    "Original carry tail and actual "+carry+" input (same net)")
            arms=[]
            for branch in (data,carry):
                jj("BJ1",branch,"1","0")
                jj("BJ2",branch,"2","3")
                arms.append(arm("L4",branch,"4|"+branch,common,branch+" output arm"))
            voltage,phase=jj("B_J1",cell,"N2","0")
            arm("L1",cell,common,"N1|"+cell,cell+" input arm")
            if not extended or side==target:
                offset=len(collision)
                collision.extend([tail,di,f"V({l}C_B{b-1})",pre,ci])
                if extended:
                    collision.extend(f"{op}(BJ{k}|{branch})" for branch in (data,carry)
                                     for k in (1,2) for op in "PV")
                collision.extend([*arms,f"V({common})",voltage,phase])
                if extended:
                    collision.extend([f"I(L1|{cell})",f"V({l}READ_B{b})"])
                collision.extend([f"I(L9|{cell})",f"V({l}C_B{b})"])
                if extended and b==(2 if long9 else 1):
                    focus=collision[offset:]
                    del collision[offset:]
        if extended:
            for b in range(10):
                inp,clk,_,carry,*_=devices[x+f"T1_B{b}"]
                need((inp,clk,carry)==(l+f"T1_I_B{b}",l+f"READ_B{b}",l+f"C_B{b}"))
                required=[f"V({n})" for n in (inp,clk,carry)]
                required.extend([f"I(L9|{x}T1_B{b})",f"I(L7|{x}D2_B{b})",f"I(L3|{x}RESULT_B{b})"])
                need(set(required)<=mapped.keys(),"TS_BIT_PROBES")
            need({f"V({l}OVF_OUT)",f"V({l}SHIFT_SPILL)"}<=mapped.keys(),"TS_LIMITS")
        local.extend(f"I(I_SE_{side}_R{r})" for r in range(4))
        t1=[f"I(L9|{x}T1_B{b})" for b in range(10)]
        for j in (0,5):
            page(f"overview_{side}_t1_b{j}",f"Overview | {side} T1 B{j}..B{j+4}",t1[j:j+5],
                 selector="Local"+side,family="accumulator")
        page(f"dff_{side.lower()}_state",f"Overview | {side} Result",
             [f"I(L3|{x}RESULT_B{b})" for b in range(10)],selector="Result"+side,family="result",flat=True)
        timing=t1+[f"V({l}C_B{j})" for j in range(10)]
        timing.extend(f"V({l}{op}_B0)" for op in ("READ","SHIFT_D2","DONE_D2","SAMPLE_RESULT"))
        for tx in range(3):
            start=(400 if side=="A" else 800)+1530*tx
            page(f"local_{side}_tx{tx+1}",f"Local {side} TX{tx+1} | QB L3, tail, CB input, SE",
                 local,start-10,start+1260,"Local"+side,"front")
            page(f"timing_{side}_tx{tx+1}",f"Timing {side} TX{tx+1} | B0 control receivers",
                 timing,start,start+1530,"all","timing")
    page("t1_state","Overview | Reducer T1",[f"I(L9|XT1_B{b})" for b in range(11)],
         selector="Reducer",flat=True)
    for a,z in ((0,6),(6,11)):
        page(f"overview_out_b{a}",f"Overview | OUT B{a}..B{z-1}",
             [f"V(OUT_B{b})" for b in range(a,z)],selector="Reducer",family="out")
    if extended:
        need("V(OVF_OUT)" in mapped)
        need(all(f"I(L9|XT1_B{b})" in mapped and f"V(OUT_B{b})" in mapped for b in range(11)))
        bit=2 if long9 else 1
        for t in ((1480,4540) if long9 else (800,1520,2330)):
            page(f"collision_{t}",f"Collision | {target} B{bit} first | COUNT {t} ps | autoscale x for READ | phase rad",
                 [*focus,f"V(L{target}_CTRL_READ_RAW)",*collision],t-10,t+360,"all","collision",
                 initial_ps=[t-10,t+(120 if long9 else 100)])
        if short:
            events=list(csv.DictReader(original("EVENT_INDEX.csv").decode().splitlines()))
            for t,side,word in LONG_PATHS[long9]:
                e,=[r for r in events if r["module"]=="Local"+side and int(r["source_start_ps"])==t]
                need(e["operation"]=="PLANE_COUNT" and int(e["expected_T1"])==word and
                     int(e["end_ps_exclusive"])==t+180,"TS_LONG_PATH")
                l=f"L{side}_"
                path=[f"V({l}C_B8)",f"V({l}T1_I_B9)",f"I(L9|X{l}T1_B9)",
                      f"V({l}CTRL_READ_RAW)",f"V({l}READ_B9)",f"V({l}C_B9)"]
                for j in range(8,-1,-1):
                    path.extend([f"V({l}T1_I_B{j})",f"I(L9|X{l}T1_B{j})",f"V({l}C_B{j})",f"V({l}READ_B{j})"])
                page(f"timing_carry_{t}",f"Timing | {side} COUNT {t} ps | B8 to B9 and loaded READ",
                     path,t-10,t+360,"all","long_carry")
        read=[]
        for side in "AB":
            read.append(f"V(L{side}_CTRL_READ_RAW)")
            read.extend(f"V(L{side}_READ_B{b})" for b in range(10))
        for tx in range(3):
            t=400+1530*tx
            page(f"timing_read_tx{tx+1}",f"Timing | TX{tx+1} | READ source and loaded pins A/B",
                 read,t+130,t+1750,"all","read")
    else:
        collision=collision[len(collision)//2:]+collision[:len(collision)//2]
        for t in (800,1520,2330):
            page(f"collision_{t}",f"Collision | B COUNT {t} ps | autoscale x for paired A/B slots | phase rad",
                 collision,t-410,t+180,"all","collision",initial_ps=[t-10,t+100])
    pages.sort(key=lambda g: next(j for j,s in enumerate(("Collision","Overview","Local","Timing"))
                                  if g["title"].startswith(s)))
    for p in pages:
        need(set(p["signals"])<=mapped.keys(),"TS_LABELS")
    for r in rows:
        labels="|".join(g["filename"] for g in pages if r["signal"] in g["signals"])
        r.update(default_page=labels,analysis_page=labels,generated_by_default=str(bool(labels)).lower())
    if extended:
        need(len(controls)==9 and len(mapped)==500)
    for row in rows[345:]:
        deck.insert(-1,".print "+row["signal"])
    return csv_bytes(rows),dict(default_pages=[g["filename"] for g in pages],plot_groups=pages),list(mapped)


def build(index,head):
    name=TS[index]
    long9,i,extra=VARIANTS[index]
    short=extra in (1,2)
    PARENT,RUN,PIN=PARENTS[long9]
    SOURCE=Path(A2_SERIES)/PARENT
    def original(name):
        return frozen(PIN,SOURCE,name)
    ref=json.loads(original("CASE_MANIFEST.json"))
    source=json.loads(original("SOURCE_MANIFEST.json"))
    ancestor=dict(case=PARENT,run_id=RUN,actual_inputs_commit=PIN)
    baseline,_=record(BASE,PARENT,RUN)
    need(baseline["mechanical"]=="PASS" and baseline["execution_head"]==PIN)
    runner=TREE/SERIES/"run_full_state.sh"
    for file,pin in ref["input_sha256"].items():
        if file=="run.sh":
            need(sha(runner.read_bytes())==pin)
        else:
            need(pin==sha(original(file))==baseline["files"][file]["sha256"],"TS_PARENT")
    files={}
    for f,item in source["sources"].items():
        key="sources_work/"+f
        item["origin"]=str(SOURCE/key)
        files[key]=original(key)
        need(sha(files[key])==item["sha256"]==baseline["files"][key]["sha256"],"TS_SOURCE")
    deck=change(i,original,extra)
    probes,plots,header=instruments(i,deck,original,long9,short)
    stats=verify(i,deck,files,original,extra)
    if short:
        c,rid,pin=(TWO_STAGE_REFERENCES if extra==1 else CARRY_REFERENCES)[long9]
        prior,_=record(BASE,c,rid)
        need(prior["execution_head"]==pin and prior["mechanical"]=="PASS","TS_REFERENCE")
        reference=Path(A2_SERIES)/c
        for f in ("stimulus.inc","WRITE_INDEX.csv",*files):
            need(sha(original(f))==prior["files"][f]["sha256"]==sha(frozen(pin,reference,f)),"TS_FROZEN")
        old_deck=frozen(pin,reference,"deck.cir")
        need(sha(old_deck)==prior["files"]["deck.cir"]["sha256"])
        electrical=lambda rows:[r for r in rows if not r.startswith(".print ")]
        need(electrical(change(i,original,2*extra))==electrical(old_deck.decode().splitlines()),"TS_REFERENCE_CHAIN")
        total,depth=(1786,[6,6,8]) if extra==1 else (1792,[7,7,9])
        need(stats["JJ"]==total and stats["carry_local_sjtl"]==depth+[1]*6,"TS_SHORT")
        if extra==1:
            # Nothing in the probe projection, native plot windows or schedule may drift.
            need([s for s in deck if s.startswith(".print ")]==
                 [s for s in old_deck.decode().splitlines() if s.startswith(".print ")],"TS_PRINT")
            for f,data in (("PROBE_MAP.csv",probes),("PLOT_GROUPS.json",dump(plots)),
                           ("EVENT_INDEX.csv",original("EVENT_INDEX.csv").replace(PARENT.encode(),c.encode()))):
                need(sha(data)==prior["files"][f]["sha256"]==sha(frozen(pin,reference,f)),"TS_MISMATCH_"+f)
        _,_,probe_pin=CARRY_REFERENCES[1]
        ts03=frozen(probe_pin,Path(A2_SERIES)/TS[2],"PROBE_MAP.csv")
        need(set(header)=={r["signal"] for r in csv.DictReader(ts03.decode().splitlines())},"TS_PROBES")
        source["carry_reference"]=dict(case=c,run_id=rid,input_commit=pin,deck_sha256=sha(old_deck))
    need(header[1:]==[s.split()[1] for s in deck if s.startswith(".print ")] and
         len(header)==len(set(header))==(500 if long9 or short else 485) and deck[-1]==".end")
    files.update({"deck.cir":("\n".join(deck)+"\n").encode(),"PROBE_MAP.csv":probes,
                  "PLOT_GROUPS.json":dump(plots),"WRITE_INDEX.csv":original("WRITE_INDEX.csv"),
                  "stimulus.inc":original("stimulus.inc"),
                  "EVENT_INDEX.csv":original("EVENT_INDEX.csv").replace(PARENT.encode(),name.encode())})
    pred=json.loads(original("PREDICTION.json"))
    pred.update(case=name,evidence="Inherited S2 theoretical arithmetic and schedule only. Peak offsets are unverified for TS.")
    files["PREDICTION.json"]=dump(pred)
    changes=[dict(cb=x,before=u,after=v,stages=n) for x,u,v,n in plans(i,extra)]
    question="Can data and carry be separated by the specified sJTL paths with the existing COUNT budget?"
    config=dict(experiment_id=name,experiment_risk_level="NORMAL",delivery="server-local",
                source_class="exploratory",authority_boundary="mechanical QA only",
                question=question,parent=ancestor,run_set=[name],changed=changes,
                frozen=["10 includes","stimulus.inc","bias and loads","J1221","Reducer","S2","solver","grid"],
                topology=stats,probes="PROBE_MAP.csv",windows="PLOT_GROUPS.json",
                inputs="SOURCE_MANIFEST.json",events="EVENT_INDEX.csv",raw="results/<ID>/raw.csv",
                physical_review="PENDING",next_step_authorized=False)
    if short:
        config.update(carry_reference=source["carry_reference"],long_carry_ps=LONG_PATHS[long9])
    files["experiment.yaml"]=dump(config)
    condition="active and quiet branches, TX1/TX3 P0 comparison" if long9 else "dense and silent branches, final zero"
    extent="[T-10,T+360) including the READ stage. T=1480 or 4540 ps" if long9 else "paired A/B full COUNT intervals"
    if short:
        extent="[T-10,T+360) for each collision and long carry window, including READ"
    text=f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {name}
base_head: {head}
physical_review: PENDING

{question}
One continuous JoSIM solve. Parent {PARENT} / {RUN} at {PIN}.
Restore exact A5 connectivity by collapsing only the inserted stages before
the six designated CB inputs. Identical existing devices, initial conditions,
loads, J1221, terminal resistors, ten includes, 5571111111 reducer and PWL.
Each new sJTL is the unchanged single-JJ cell including its 190 uA bias.
Insertions (CB, old node, new node, count) {list(plans(i,extra))}
Expanded partition {stats['partition_JJ']}, total {stats['JJ']} JJ.
Both Local carry depths {stats['carry_local_sjtl']}. Column additions C0..C3
{stats['data_delay_sjtl']}. Unchanged outputs and S2 control loads.
Weights {ref['weights']}, programmed once. Inputs {pred['inputs']}.
No reset or repowering. Theoretical outputs only {json.dumps(ref["expected_result_sequence"],separators=(",",":"))}.
Use the original {condition} and registered
controls. See WRITE_INDEX.csv, stimulus.inc, EVENT_INDEX.csv for polarity,
timing and per-module checkpoints. {ref['timing_ps']}
.tran 0.01p 6100p 0 0.01p 0

All 344 A5 probes plus {len(header)-345} non-loading traces. Required focus B1..B3
on both sides, BQ L3 (individual) and MERGE voltage (shared), original
LINK_3 and CARRY_MID kept at the original locations. Actual CB inputs
in experiment.yaml; unchanged endpoints have one trace for both roles.
No additional fanout loads. See PROBE_MAP.csv for units and orientation.
Device P in rad and V reference the identical junction endpoints, including
BJ2 2 to 3. No inference from net phase, area or extrema.
Classic stacked, shared scales per family/unit. Overview covers 0..6100
including OUT, split by bit bank for page size. Only DFF and reducer state
pages merge exact constant interiors. All other pages retain every native
sample. Timing per Local service interval uses B0 control receivers;
all ten receivers in raw. Collision opens at the A5 zoom, autoscale x
for {extent}. Shared signals displayed once.
See PLOT_GROUPS.json. No smoothing, interpolation or decimation.

QA requires exact input hashes, clean solver exit and log, {len(header)} ordered
finite columns, native monotone time, 1e-5 grid residual, only registered
gap 0.17 to 0.19 ps, PWL tolerance 1e-12 A, source markers, plot values,
hashes and registration. Keep results/<ID>/raw.csv, logs, snapshots and
plots. Preserve failed output; no solver retry, sweep, diagnosis or parameter
change. Missing evidence means UNKNOWN. No integration, event counts,
phase processing, convergence test, physical review or acceptance here.
STOP / AWAITING_SCIENTIFIC_REVIEW.
"""
    if long9:
        need(ref["expected_result_sequence"]==[1026,990,1026])
        text+="""
A5 LONG9 evidence reference 5df66a6b02efa06e705f7dce3758928a85cfa43b.
First and third Local A P0 theoretical words 615 and 675. No measured
results copied. Nine voltage source nodes other than bias are recorded.
READ source markers are not receiver arrival times. Timing READ pages
compare both raw sources to all twenty loaded clock pins by transaction.
No functional classification or pulse diagnostics.
"""
    if short:
        text+=f"""
Reference {c} / {rid} at {pin}. Same six Carry CB inputs as the
{"two" if extra==1 else "four"}-stage reference. {"One" if extra==1 else "Two"} new sJTL per path after the original Carry tail.
No data delay. Confirm the unchanged stimulus and 499 TS03 signal names.
Long carry windows (COUNT ps, Local, theoretical word) {LONG_PATHS[long9]}.
Record voltage sources separately from all ten loaded READ pins per Local.
Timing pages include propagation beyond the source boundary. All labels
are theoretical, no physical inference or additional solves authorized.
"""
    files["PREFLIGHT.md"]=text.encode()
    prereg={k:sha(files[k]) for k in ("PREFLIGHT.md","experiment.yaml","PREDICTION.json")}
    code=("v2","time_separation.py","workflow.py","registry.py","vault.py","postprocess.py",
          "a5.py","a4.py","a3_pipeline.py")
    source.update(case=name,base=head,parents=[ancestor],baseline_commit=PIN,baseline_run=RUN,
                  circuit_revision=name,design_revision="TS",preregistration_sha256=prereg,
                  workflow_sha256={k:sha((HERE/k).read_bytes()) for k in code},
                  reference_hashes={str(SOURCE/k):v for k,v in ref["input_sha256"].items()})
    for k,path in dict(runner=runner,driver=BASE/"josim",solver=BASE/"solver/josim-cli",
                       runtime_manifest=BASE/"solver.sha256",plotter=TREE/"scripts/josim-plot2.py").items():
        need(sha(path.read_bytes())==source[k+"_sha256"],"TS_TOOL_"+k)
    files["SOURCE_MANIFEST.json"]=dump(source)
    pins={k:sha(v) for k,v in files.items() if "/" not in k and k not in prereg}
    pins["run.sh"]=source["runner_sha256"]
    ref.update(case=name,base=head,parents=[ancestor],revision="TS",circuit_revision=name,
               added_probes=header[345:],signals=len(header)-1,columns=len(header),
               input_sha256=pins,prediction=pred,default_pages=plots["default_pages"],
               diagnostics=dict(physical_review="PENDING",scope="mechanical only"),
               focus=question,insertions=changes,**stats)
    files["CASE_MANIFEST.json"]=dump(ref)
    return files


def prepare(i):
    head=subprocess.check_output(["git","-C",TREE,"rev-parse","HEAD"],text=True).strip()
    files=build(i,head)
    case=TREE/A2_SERIES/TS[i]
    case.mkdir(mode=0o700)
    (case/"sources_work").mkdir()
    (case/"run.sh").symlink_to(os.path.relpath(TREE/SERIES/"run_full_state.sh",case))
    for k,data in files.items():
        with (case/k).open("xb") as out:
            out.write(data)


def check_case(case,m,header,pages,spec):
    i=TS.index(case.name)
    files=build(i,m["base"])
    for k,data in files.items():
        need((case/k).read_bytes()==data,"TS_CONTENT_"+k)
    need(m["dt_ps"]==0.01 and m["stop_ps"]==6100 and m["physical_review"]=="PENDING")
    expected=((485,24),(485,24),(500,26),(500,26),(500,30),(500,27),(500,30),(500,27))
    need((len(header),len(pages))==expected[i] and set(pages)==set(spec))
    return sha(files["PREDICTION.json"])
