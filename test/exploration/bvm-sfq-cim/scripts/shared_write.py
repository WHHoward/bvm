"""Registered C2 shared WL/BL write experiment."""
import csv
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
from decimal import Decimal
from types import SimpleNamespace

import yaml

LAYOUT = "C2_SHARED_WRITE_2X4"
ADDRESSES = {"A": (0, 0), "B": (0, 1), "C": (1, 0), "D": (1, 1)}
CASES = {
    "S00": (0, ()), "S11": (1, ()), "W01": (0, ("A1",)), "W10": (1, ("A0",)),
    "W00": (0, ("A0",)), "W11": (1, ("A1",)),
    "P_PLUS": (0, "A1 B1 B0 C1 C0 D1 D0".split()),
    "P_MINUS": (1, "A0 B0 B1 C0 C1 D0 D1".split()),
}
BUSES = ["WL_R0", "WL_R1", *(f"BL_C{i}" for i in range(4)), "SE_R0", "SE_R1"]


LAYOUT4 = "C2_SHARED_WRITE_4X4"
ADDRESSES4 = dict(A=(0, 0), B=(0, 3), C=(3, 0), D=(3, 3), E=(1, 1), F=(2, 2))
CASES4 = {
    "U0": (0, ()), "U1": (1, ()),
    "S_PLUS": (0, "A1 A1 B1 B0 C1 C0 D1 D0 E1 F1".split()),
    "S_MINUS": (1, "A0 A0 B0 B1 C0 C1 D0 D1 E0 F0".split()),
}
BUSES4 = [f"{prefix}{i}" for prefix in ("WL_R", "BL_C", "SE_R") for i in range(4)]


def stop_time(case):
    if case in CASES4:
        return 515 + 100 * len(CASES4[case][1])
    return 1015 if case.startswith("P_") else 415


def validate(config):
    case = config.get("CASE")
    four = config.get("LAYOUT") == LAYOUT4
    if case not in (CASES4 if four else CASES) or config != {"CASE": case, "LAYOUT": LAYOUT4 if four else LAYOUT, "DT_PS": "0.01",
            "STOP_PS": str(stop_time(case)), "WRITE_START_PS": "15", "FIRST_READ_PS": str(stop_time(case)-(400 if four else 200))}:
        raise ValueError("unregistered shared-write case or timing")


def schedule(case):
    four = case in CASES4
    rows = 4 if four else 2
    bl = 400 if four else 200
    buses = BUSES4 if four else BUSES
    init, ops = (CASES4 if four else CASES)[case]
    stop = stop_time(case)
    state = [[init]*4 for _ in range(rows)]
    events = []

    def event(kind, start, label, drive):
        events.append({"kind": kind, "label": label, "start_ps": start, "source_uA": drive,
                       "expected_rows": ["".join(map(str, row)) for row in state],
                       "pre_ps": [start-15, start-5], "post_ps": [start+40, start+80]})
        if kind == "read":
            events[-1]["read_window_ps"] = [start, start+100]

    sign = 1 if init else -1
    event("initialize", 15, f"INIT{init}", {bus:sign*(400 if bus.startswith("WL") else bl)
                                             for bus in buses if not bus.startswith("SE")})
    if not ops and not four:
        event("idle", 115, "IDLE", {})
    for i, operation in enumerate(ops):
        r,c = (ADDRESSES4 if four else ADDRESSES)[operation[0]]
        bit = int(operation[1])
        state[r][c] = bit
        sign = 1 if bit else -1
        event("write", 115+100*i, operation, {f"WL_R{r}":sign*400, f"BL_C{c}":sign*bl})
    for r in range(rows):
        event("read", stop-100*rows+100*r, f"READ_R{r}", {f"SE_R{r}":460})
    return {"unit":"ps", "interval":"left_closed_right_open", "startup_ps":[0,10],
            "zero_source_default_uA":0, "events":events}


def render(config):
    from cim import ROOT, REPO, ATTEMPT_SCRIPT, check, encode_probes, pwl

    from local_array import LAYOUT as LOCAL, add_chains, schedule as local_schedule, validate as validate_local
    local = config["LAYOUT"] == LOCAL
    (validate_local if local else validate)(config)
    stage = yaml.safe_load((ROOT/"BVM_STAGE_BASELINE.yaml").read_text())["frozen_sources"]
    sources = {}
    for kind in ("jj_model","bvm","qb"):
        info = stage[kind]
        path = REPO/info["path"]
        data = path.read_bytes()
        check(hashlib.sha256(data).hexdigest() == info["sha256"], f"frozen source mismatch: {path}")
        sources["sources_frozen/"+path.name] = data
    check(stage["bvm"]["sha256"] == "f130b9bf8b86073fd8e29354bfb1aace8e90807077429d9871b427b461da4c39",
          "unexpected C2 identity")
    timeline = (local_schedule if local else schedule)(config["CASE"])
    lines, pulses, probes = [], [], []
    panels = {"storage":[], "buses":[], "outputs":[]}

    def probe(sig, a, b, role, panel=None):
        probes.append(dict(signal=sig, positive_from=a, negative_to=b,
                           unit={"I":"A","V":"V","P":"rad"}[sig[0]], role=role))
        if panel:
            panels[panel].append(sig)

    four = local or config["LAYOUT"] == LAYOUT4
    for bus in (BUSES4 if four else BUSES):
        events = [(Decimal(e["start_ps"]),str(e["source_uA"][bus])+"u") for e in timeline["events"] if bus in e["source_uA"]]
        pin, suffix = bus.split("_")
        pulses.append(pwl(pin, suffix, events, Decimal(config["STOP_PS"]), hold_ps=5 if pin=="SE" else 9))
        if local and pin=="SE":
            probe(f"I(I_{bus})","0",bus,"actual shared row SE source")
        if four:
            continue
        probe(f"I(I_{bus})","0",bus,"total bus source current","buses")
        probe(f"V({bus})",bus,"0","bus voltage","buses")

    components = {}
    for model,kind in (("BVM","bvm"),("BQ","qb")):
        data = sources["sources_frozen/"+Path(stage[kind]["path"]).name].decode()
        components[model] = {s[0].upper():s[1:3] for line in data.splitlines()
                             if (s:=line.split()) and s[0][0] in "BLR"}

    for r in range(4 if four else 2):
        for c in range(4):
            cell = f"R{r}C{c}"
            bvm,qb,sl,out = (prefix+cell for prefix in ("XBVM_","XBQ_","SL_","OUT_"))
            if local:
                out = f"MERGE_{r}_C{c}"
            pins = {"WL":f"WL_R{r}", "BL":f"BL_C{c}", "SE":f"SE_R{r}", "SL":sl, "IN":sl, "OUT":out}
            lines.extend((f"{bvm} {pins['WL']} {pins['BL']} {pins['SE']} {sl} BVM",
                          f"{qb} {sl} {out} BQ"))
            if not local:
                lines.append(f"R_TERM_{cell} {out} 0 2")

            def branch(model, dev, kinds):
                inst = bvm if model=="BVM" else qb
                a,b = [pins.get(n, "0" if n=="0" else f"{n}|{inst}") for n in components[model][dev]]
                for k in kinds:
                    sig=f"{k}({dev}|{inst})"
                    panel=None
                    if dev in ("R_WL","R_BL","R_SE"): panel="buses"
                    if dev in ("L_M1","L_M2","L_M3") or (dev in ("B_JM1","B_JM2") and k=="P"): panel="storage"
                    if (dev=="BJ2" and k in "VP") or (dev=="L3" and k=="I"): panel="outputs"
                    probe(sig,a,b,cell+" "+dev,panel)

            if four:
                branch("BVM", "L_M2", "I")
                for dev in ("B_JM1", "B_JM2"):
                    branch("BVM", dev, "P")
                branch("BQ", "BJ3", "P")
                if not local:
                    probe(f"V({out})", out, "0", cell+" QB OUT")
                if cell == "R0C0":
                    for dev in ("L_M1", "L_M3", "L_PM", "B_JS1", "B_JS2", "B_SE", "R_SE", "L_SL"):
                        branch("BVM", dev, "P" if dev.startswith("B_") else "I")
                continue

            for dev in ("R_WL","R_BL","R_SE","L_M1","L_M2","L_M3","L_SL","R_S","L_S3","R_BSE"):
                branch("BVM",dev,"I")
            for dev in ("B_JM1","B_JM2","B_JS1","B_JS2","B_SE"):
                branch("BVM",dev,"IVP" if dev=="B_SE" else "VP")
            probe(f"V({sl})",sl,"0",cell+" BVM SL / QB IN")
            for dev in ("BJ1","BJ2","BJ3"): branch("BQ",dev,"VP")
            for dev in ("LIN","L3"): branch("BQ",dev,"I")
            probe(f"V({out})",out,"0",cell+" QB OUT","outputs")
    if local:
        add_chains(config,sources,lines,probe)
    signals=[p["signal"] for p in probes]
    check(len(signals)==len(set(signals))==(96 if local else 88 if four else 264),"probe closure mismatch")
    deck=["* C2 shared WL/BL "+("Local " if local else "")+("4x4" if four else "2x4"),*(f".include {n}" for n in sources),".include stimulus.inc",*lines,
          f".tran 0.01p {config['STOP_PS']}p",*(f".print {s}" for s in signals),".end",""]
    files={"deck.cir":"\n".join(deck),"stimulus.inc":"\n".join(pulses)+"\n","probe_manifest.csv":encode_probes(probes),
           "config.snapshot.env":"".join(f"{k}={config[k]}\n" for k in sorted(config)),
           "plot_panels.json":json.dumps(panels,indent=2)+"\n","event_schedule.json":json.dumps(timeline,indent=2)+"\n",
           "run.sh":ATTEMPT_SCRIPT}
    if four:
        del files["plot_panels.json"]
    return {**sources,**{n:s.encode() for n,s in files.items()}},signals


def review_raw(run, raw, digest, schedule, plotter):
    """Full-grid classic plots and descriptive window tables bound to the solver CSV."""
    import numpy as np
    import pandas as pd
    from cim import check, sha

    panels=json.loads((run/"plot_panels.json").read_text())
    cols=list(dict.fromkeys(["time",*(s for group in panels.values() for s in group)]))
    df=pd.read_csv(run/"raw.csv",usecols=cols,float_precision="round_trip")
    t=df["time"].to_numpy()
    module_path=plotter.ROOT/"fixture/josim-plot2.py"
    spec=importlib.util.spec_from_file_location("classic_cim_plots",module_path)
    classic=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(classic)
    viz={}
    for name,signals in panels.items():
        path=run/("res.html" if name=="outputs" else f"res_{name}.html")
        check(not path.exists(),f"existing HTML: {path}")
        fig=classic.seperate_combined_layout(df,SimpleNamespace(subset=signals,jump="2pi"))
        fig.update_layout(template="plotly_dark",title=f"{run.name} | {name} | raw SHA-256 {digest}")
        # Full arrays, plotly legend selection and zoom; WebGL suits long traces.
        import plotly.graph_objects as go
        traces=[]
        for trace in fig.data:
            values=trace.to_plotly_json()
            values.pop("type")
            traces.append(go.Scattergl(**values))
        fig=go.Figure(data=traces,layout=fig.layout)
        fig.write_html(path,include_plotlyjs=True,auto_open=False,config={"scrollZoom":True})
        html=path.read_text()
        import re
        check(not re.search(r"<script\b[^>]*\bsrc\s*=",html,re.I),"external script")
        payload=html[html.rindex("Plotly.newPlot(")+len("Plotly.newPlot("):].lstrip()
        dec=json.JSONDecoder()
        _,end=dec.raw_decode(payload)
        parsed,end2=dec.raw_decode(payload[end:].lstrip().removeprefix(",").lstrip())
        check({x["name"] for x in parsed}==set(signals) and len(parsed)==len(signals) and digest in html,"plot schema")
        for trace in parsed:
            label=trace["name"]
            for axis,vector in (("x",t),("y",df[label].to_numpy())):
                size,val=plotter.html_sample(trace[axis],int(len(t)//2))
                expected=vector[len(t)//2]
                if axis=="y" and label.startswith("P("): expected/=2*math.pi
                check(size==raw["rows"] and math.isclose(val,expected,abs_tol=1e-18,rel_tol=1e-12),"plot QA")
        viz[name]={"status":"PASS","output_file":path.name,"html_sha256":sha(path),"input_raw_sha256":digest,
                   "plot_signals":signals,"renderer_sha256":sha(module_path),"phase_display":"rad/(2*pi)"}
        del fig, html, parsed, payload, traces
    stats=[]
    def describe(event,window,bounds):
        a,b=bounds
        mask=(t>=a/1e12)&(t<b/1e12)
        check(mask.any(),"empty event window")
        for r in range(2):
            for c in range(4):
                sig=f"I(L_M2|XBVM_R{r}C{c})"
                values=df[sig][mask]
                stats.append([digest,event,window,a,b,sig,"A",len(values),values.mean(),values.min(),values.max()])
    describe("STARTUP","startup",[0,10])
    for event in schedule["events"]:
        for side in ("pre","post"): describe(event["label"],side,event[side+"_ps"])
    path=run/"window_stats.csv"
    with path.open("x",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("raw_sha256","event","window","start_ps","end_ps_exclusive","signal","unit","samples","mean","min","max"))
        writer.writerows(stats)
    residuals={}
    for bus in BUSES:
        pin,part=bus.split("_")
        branches=[f"I(R_{pin}|XBVM_R{r}C{c})" for r in range(2) for c in range(4)
                  if (part[0]=="R" and int(part[1:])==r) or (part[0]=="C" and int(part[1:])==c)]
        residuals[bus]={"source":f"I(I_{bus})","branches":branches,"max_abs_residual_A":float(
            np.max(np.abs(df[f"I(I_{bus})"].to_numpy()-df[branches].sum(axis=1).to_numpy())))}
    check(sha(run/"raw.csv")==digest,"raw changed during plotting")
    return viz,{"file":path.name,"sha256":sha(path),"rows":len(stats),"raw_sha256":digest,
                "kcl":residuals}
