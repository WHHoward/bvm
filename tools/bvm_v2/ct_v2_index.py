"""CT-V2 index builder. Read the six published CT05 anchors and 16 CT06 runs only.
No solve, waveform mutation, pulse counting or classifier.
"""
import csv
import json
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vault import BASE, CT_V1, CT06, CT_SERIES, STORE, record, fetch, need
from ct_measure import measure

BASELINE="66af823aa172a3ee331807c60b4f35ec4e3fa729"
ARCHIVE="research/run-index/CT_V1_20261224"
CASES=CT_V1[8:]+CT06
DELTAS=(-20,-8,-4,-2,-1,0,1,2,4,8,20)


def anchor(case):
    raw=subprocess.check_output(["git","-C",BASE/"active","-c","protocol.allow=never",
                                 "show",f"{BASELINE}:{ARCHIVE}/{case}.json"])
    return json.loads(raw)


def peaks_text(values):
    return "|".join(f"{v:.2f}" for v in values) or "NONE"


def paired(data):
    d,c=data["data_peaks_ps"],data["carry_peaks_ps"]
    if len(d)!=1 or len(c)!=1 or data["flags"]:
        return None
    measured=round(c[0]-d[0],2)
    need(measured==data["measured_interval_ps"],"CT06_PAIR")
    return measured


def row(case,out):
    old=case in CT_V1
    index,=(BASE/"active/research/run-index"/case).glob("*.json")
    ix=json.loads(index.read_bytes())
    rid=ix["run_id"]
    reg,seal=record(BASE,case,rid)
    group=reg["group"]
    pub=json.loads(fetch(BASE,f"{STORE}/publications/{case}/{rid}/{group}.json"))
    data=anchor(case) if old else measure(case,rid)
    a=data["theory"]
    need(data["case"]==case and data["run_id"]==rid and
         pub["registry_sha256"]==seal==data["registration_sha256"] and
         pub["raw_sha256"]==reg["raw_sha256"]==data["raw_sha256"]==ix["raw"]["sha256"])
    need(group==data["plot_group"]==ix["plot_group"] and
         reg["execution_head"]==ix["git_input_commit"]==data["input_commit"] and
         ix["mechanical_qa"]==data["mechanical"]=="PASS" and data["physical_review"]=="PENDING")
    need(data["JJ"]==134 and ix["raw"]["columns"]==185)
    need(pub["windows_ps"]=={"res.html":[0,1000],"res_collision.html":[450,650],
                            "res_junction.html":[450,650]})
    meta=reg["files"][group+"/PLOT_GROUPS.json"]
    plots=json.loads(fetch(BASE,meta["path"],pin=meta))["plot_groups"]
    if not old:
        need(all(g.get("initial_ps")==[500,580] for g in plots if g["filename"]!="res.html"))
    delta=a["target_interval_ps"]
    s=a["s"]
    need(a["data_ps"]==[500] and a["carry_ps"]==[500+delta] and a["preset_ps"]==([200] if s else [])
         and a["read_ps"]==800 and a["Nd"]==a["Nc"]==1 and a["count_state"]==a["sum_count"]==s
         and a["carry_count"]==1 and a["after_read"]==0)
    value=paired(data)
    label="UNKNOWN" if value is None else f"{value:.2f}"
    if not old:
        data.update(measured_interval_ps=value if value is not None else "UNKNOWN",
                    interval_rule="V(LB_TS_CARRY_B1) minus V(LB_LINK_3_C1), [460,650) ps, >=0.30 mV",
                    candidates="All positive contiguous regions, first maximum, unambiguous pairing only",
                    count_end_B2_expected=1)
        with (out/(case+".json")).open("x") as f:
            json.dump(data,f,indent=2,allow_nan=False)
            f.write("\n")
    return dict(case=case,origin="CT05_anchor" if old else "CT06_new",run_id=rid,
                input_commit=data["input_commit"],JJ=134,initial_expected=s,target_delta_ps=delta,
                data_source_ps=500,carry_source_ps=500+delta,preset_ps=200 if s else "",read_source_ps=800,
                data_CB_peaks_ps=peaks_text(data["data_peaks_ps"]),
                carry_CB_peaks_ps=peaks_text(data["carry_peaks_ps"]),measured_delta_ps=label,
                mechanical_qa=data["mechanical"],platform_screen=data["screen"],flags="|".join(data["flags"]),
                raw_sha256=data["raw_sha256"],raw_rows=ix["raw"]["rows"],raw_columns=ix["raw"]["columns"],
                raw_bytes=ix["raw"]["bytes"],plot_group=group,html_directory=f"{CT_SERIES}/{case}/results/{rid}/{group}/",
                html_files="|".join(data["pages"]),bridge_path=f"{case}/{rid}/raw.csv",
                count_B1_expected=s,count_B2_expected=1,carry_expected=1,sum_expected=s,read_B1_expected=0,
                physical_review="PENDING",diagnostics=("../CT_V1_20261224/" if old else "")+case+".json")


def generate(out):
    out.mkdir(parents=True,exist_ok=False)
    rows=sorted((row(c,out) for c in CASES),key=lambda r:(r["initial_expected"],r["target_delta_ps"]))
    need([(r["initial_expected"],r["target_delta_ps"]) for r in rows]==[(s,d) for s in (0,1) for d in DELTAS])
    with (out/"INDEX.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    return rows


if __name__=="__main__":
    generate(Path(sys.argv[1]))
