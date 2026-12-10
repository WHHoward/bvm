"""Inspect the sealed inputs, physical pins and PWL independent of the renderer."""
import csv
import json
import sys
from pathlib import Path

import yaml

STAGE = Path(__file__).resolve().parent
ROOT = STAGE.parents[2]
sys.path.insert(0,str(ROOT/"scripts"))
from cim import check_frozen, sha, check, load, SOURCE, binaries


def audit(run, entry):
    cfg, signals, hashes = check_frozen(run)
    deck = (run/"deck.cir").read_text().splitlines()
    instances = {}
    devices = {}
    for path in (run/"sources_frozen").glob("*.cir"):
        model, pins = None, []
        for line in path.read_text().splitlines():
            s=line.split()
            if not s: continue
            if s[0].lower()==".subckt":
                model,pins=s[1],s[2:]
                devices[model]=(pins,{})
            elif model and s[0][0].upper() in "BLR":
                devices[model][1][s[0].upper()]=s[1:3]
    for s in map(str.split,deck):
        if s and s[0][0] in "XR":
            check(s[0] not in instances,"duplicate")
            instances[s[0]]=s[1:]
    expected={}
    for c in range(4):
        for r in range(4):
            cell=f"R{r}C{c}"
            m=f"MERGE_{r}_C{c}"; link=f"LINK_{r}_C{c}"; mid=f"SJTL_MID_{r}_C{c}"
            expected[f"XBVM_{cell}"]=[f"WL_R{r}",f"BL_C{c}",f"SE_R{r}",f"SL_{cell}","BVM"]
            expected[f"XBQ_{cell}"]=[f"SL_{cell}",m,"BQ"]
            expected[f"XSJTL_{r}_C{c}"]=[m,mid if r==1 else link,"sJTL"]
            if r==1: expected[f"XSJTL_1_S2_C{c}"]=[mid,link,"sJTL"]
            expected[f"XCB_{r}_C{c}"]=[link,f"MERGE_{r+1}_C{c}" if r<3 else f"OUT_C{c}","CB"]
        expected[f"R_TERM_C{c}"]=[f"OUT_C{c}","0","2"]
    check(instances==expected,"physical graph")
    probes=list(csv.DictReader((run/"probe_manifest.csv").open()))
    check(len(signals)==len(set(signals))==96 and [p["signal"] for p in probes]==signals,"probe mapping")
    for p in probes:
        sig=p["signal"]; dev=sig[2:-1]
        if "|" in dev:
            name,inst=dev.split("|")
            *ports,model=instances[inst]
            formals,parts=devices[model]
            pins=dict(zip(formals,ports))
            ends=[pins.get(n,"0" if n=="0" else f"{n}|{inst}") for n in parts[name]]
        else:
            ends=[dev,"0"] if sig.startswith("V") else ["0",dev.removeprefix("I_")]
        check(ends==[p["positive_from"],p["negative_to"]] and p["unit"]==dict(I="A",V="V",P="rad")[sig[0]],sig)
    events=load(run/"event_schedule.json")["events"]
    initial=int(cfg["CASE"]=="U1")
    exp=[{f"{pin}{i}":(400 if initial else -400) for pin in ("WL_R","BL_C") for i in range(4)}]
    weights=entry["weights"]; xs=entry["inputs"]
    if not initial:
        exp += [{f"WL_R{r}":400,f"BL_C{c}":400} for r,w in enumerate(weights) for c in range(4) if w>>c & 1]
    exp += [{f"SE_R{i}":460 for i,b in enumerate(x) if b=="1"} for x in xs]
    check([e["source_uA"] for e in events]==exp and len(events)*100+15==int(cfg["STOP_PS"]),"drive schedule")
    reads=events[-len(xs):]
    check(reads[0]["start_ps"]==int(cfg["FIRST_READ_PS"]), "read start")
    for x,e in zip(xs,reads):
        counts=[sum((w>>c)&1 for w,b in zip(weights,x) if b=="1") for c in range(4)]
        check(e["label"]==x and e["expected_counts"]==counts and sum(n<<i for i,n in enumerate(counts))==e["expected_y"],"expectation")
    expected_pwl=[]
    for prefix in ("WL_R","BL_C","SE_R"):
        for i in range(4):
            n=f"{prefix}{i}"; points=["0 0"]
            for j,amps in enumerate(exp):
                if n not in amps: continue
                t=15+100*j; end=t+(6 if prefix=="SE_R" else 10)
                points += [f"{t}p 0",f"{t+1}p {amps[n]}u",f"{end}p {amps[n]}u",f"{end+1}p 0"]
            points.append(f"{cfg['STOP_PS']}p 0")
            expected_pwl.append(f"I_{n} 0 {n} PWL("+" ".join(points)+")")
    check(expected_pwl==(run/"stimulus.inc").read_text().splitlines(),"actual PWL")
    return events


if __name__=="__main__":
    binaries()
    cfg=yaml.safe_load((STAGE/"experiment.yaml").read_text())
    rows=[]
    for entry in cfg["matrix"]:
        run=ROOT/"runs"/entry["run"]
        for e in audit(run,entry):
            rows.append([run.name,e["number"],e["kind"],e["label"],e["start_ps"],e["end_ps"],"/".join(e["expected_rows"]),
                         " ".join(map(str,e.get("expected_counts",[]))),e.get("expected_y","")])
    file=STAGE/"EVENT_INDEX.csv"; header="run_id,event,kind,label,start_ps,end_ps_exclusive,expected_physical_rows,expected_C0_C1_C2_C3,expected_Y".split(",")
    if not file.exists():
        with file.open("x",newline="") as f: csv.writer(f,lineterminator="\n").writerows([header,*rows])
    check(list(csv.reader(file.open()))==[header,*[list(map(str,r)) for r in rows]],"index")
    print("PASS: graph, frozen decks, probe endpoints, PWL, event index;",len(rows),"events")
