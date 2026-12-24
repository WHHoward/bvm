"""Read-only CT07 paired engineering index, or CT08 navigation after release."""
import csv
import json
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vault import BASE, STORE, CT07, CT08, CT_SERIES, need, record, fetch
from ct_short import references, REF, V3
from ct_compare import diagnostics, KEY, CURRENTS


def table(path,rows):
    with path.open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def write(path,obj):
    with path.open("x") as f:
        json.dump(obj,f,indent=2,allow_nan=False,ensure_ascii=False)
        f.write("\n")


def entry(case,rid):
    rec,seal=record(BASE,case,rid)
    g=rec["group"]
    pub=json.loads(fetch(BASE,f"{STORE}/publications/{case}/{rid}/{g}.json"))
    need(pub["registry_sha256"]==seal and pub["raw_sha256"]==rec["raw_sha256"])
    need(rec["mechanical"]=="PASS" and rec["physical_review"]=="PENDING")
    return rec,seal,pub


def row(d):
    case=d["case"]
    rid=d["run_id"]
    rec,seal,pub=entry(case,rid)
    need(seal==d["registration_sha256"] and rec["raw_sha256"]==d["raw_sha256"]==d["native"]["raw_sha256"])
    need(rec["execution_head"]==d["input_commit"] and d["JJ"]==134 and rec["columns"]==185)
    need(pub["windows_ps"]=={"res.html":[0,350],"res_collision.html":[165,300],"res_junction.html":[165,300]})
    a=d["theory"]
    need(a["read_ps"]==a["sum_count"]==a["after_read"]=="N/A")
    g=rec["group"]
    peaks=lambda seq:"|".join(f"{x:.2f}" for x in seq) or "NONE"
    return dict(case=case,origin="CT07_control" if case in CT07 else "CT08_new",run_id=rid,
                input_commit=d["input_commit"],JJ=134,initial_expected=a["s"],
                target_delta_ps=a["target_interval_ps"],data_source_ps=180,carry_source_ps=a["carry_ps"][0],
                preset_ps=80 if a["s"] else "",read_source_ps="N/A",
                data_CB_peaks_ps=peaks(d["data_peaks_ps"]),carry_CB_peaks_ps=peaks(d["carry_peaks_ps"]),
                measured_delta_ps=d["measured_interval_ps"],mechanical_qa=rec["mechanical"],
                platform_screen=d["screen"],flags="|".join(d["flags"]),raw_sha256=d["raw_sha256"],
                raw_rows=rec["rows"],raw_columns=rec["columns"],raw_bytes=rec["files"]["raw.csv"]["size"],
                plot_group=g,html_directory=f"{CT_SERIES}/{case}/results/{rid}/{g}/",
                html_files="|".join(d["pages"]),bridge_path=f"{case}/{rid}/raw.csv",
                count_B1_expected=a["s"],count_B2_expected=1,carry_expected=1,
                sum_expected="N/A",read_B1_expected="N/A",physical_review="PENDING",
                diagnostics=case+".json",stop_ps=350,step_ps=.01,sum_readout="N/A",after_read="N/A")


def compare_row(d):
    h=d["history"]
    u=d["delta"]
    check={
        "history_case":h["case"],"history_run":h["run_id"],"history_input":h["input_commit"],
        "history_raw_sha256":h["raw_sha256"],"history_delta_ps":h["measured_interval_ps"],
        "data_error_ps":u["data_peaks_ps"],"carry_error_ps":u["carry_peaks_ps"],
        "max_abs_net_error_turns":max(abs(u[k]) for k in KEY),
        "max_rms_fraction":max(r["relative_rms"] for r in d["differences"].values()),
        "same_crossing_order":d["checks"]["crossing order"],
        "engineering_equivalent":d["engineering_equivalent"],"failed_checks":"|".join(d["failed"])}
    for j,k in enumerate(CURRENTS[:2],1):
        check[f"B{j}_historical_uA"]=h["native"]["final"][k]["native_uA"][1]
        check[f"B{j}_new_uA"]=d["native"]["final"][k]["native_uA"][1]
        check[f"B{j}_median_error_uA"]=u[k]["median_uA"]
        check[f"B{j}_max_aligned_error_uA"]=u[k]["max_aligned_uA"]
        check[f"B{j}_span_uA"]=u[k]["span_uA"]
    return check


def generate(out,phase,read=diagnostics):
    need(phase in (3,4))
    out.mkdir(parents=True,exist_ok=False)
    gate={}
    rows=[]
    diffs=[]
    if phase==4:
        need(json.loads((BASE/"active"/V3/"GATE.json").read_bytes())["proceed"] is True)
        for r in references().values():
            rec,_,_=entry(r["case"],r["run_id"])
            need(rec["execution_head"]==r["input_commit"] and rec["raw_sha256"]==r["raw_sha256"])
            r.update(origin=r["case"][:4]+"_anchor",stop_ps=1000,step_ps=.01,
                     sum_readout="PENDING",after_read="PENDING",
                     diagnostics="../CT_V2_20261224/"+r["diagnostics"])
            rows.append(r)
    for case in (CT07 if phase==3 else CT08):
        ix,=(BASE/"active/research/run-index"/case).glob("*.json")
        rid=ix.stem
        d=read(case,rid)
        need(d["case"]==case and d["run_id"]==rid)
        z=row(d)
        write(out/(case+".json"),d)
        if phase==3:
            z.update(compare_row(d))
            need(d["engineering_equivalent"]==all(d["checks"].values()))
            gate[case]={"pass":d["engineering_equivalent"],"run_id":rid,
                        "registration_sha256":d["registration_sha256"],"raw_sha256":d["raw_sha256"],
                        "failed":d["failed"]}
            for sig,v in d["differences"].items():
                diffs.append(dict(case=case,signal=sig,**v))
        rows.append(z)
    rows.sort(key=lambda r:(int(r["initial_expected"]),int(r["target_delta_ps"])))
    if phase==3:
        table(out/"ALIGNED_DIFF.csv",diffs)
        write(out/"GATE.json",dict(baseline=REF,cases=gate,proceed=all(x["pass"] for x in gate.values()),
                                   physical_review="PENDING"))
    else:
        need(len(rows)==38 and {(int(r["initial_expected"]),int(r["target_delta_ps"])) for r in rows}==
             {(s,k) for s in (0,1) for k in (-20,*range(-8,9),20)})
    table(out/"INDEX.csv",rows)
    return rows


if __name__=="__main__":
    generate(Path(sys.argv[2]),int(sys.argv[1]))
