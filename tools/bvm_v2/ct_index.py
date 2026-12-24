"""Regenerate the compact CT-V1 comparison on the lab server using the frozen cases."""
import csv
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vault import BASE, CT_V1 as CT, CT_SERIES, STORE, fetch, need
from ct_measure import measure
from ct_v1 import schedule

def generate(out,cases,prior=None):
    # CT05 continues after the same-path hold. Preserve the original eight
    # rows without revisiting their raw data or inferring missing executions.
    if prior is None:
        need(tuple(cases)==CT[:len(cases)] and cases)
    else:
        need(tuple(cases)==CT[8:] and tuple(r["case"] for r in prior)==CT[:8])
        need(prior[4]["platform_screen"]=="REVIEW" and
             all(r["mechanical"]=="NOT_RUN" and not r["run_id"] for r in prior[5:]))
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    rows=list(prior or [])
    join=lambda xs:"|".join(str(x) for x in xs)
    for c in cases:
        index,=(BASE/"active/research/run-index"/c).glob("*.json")
        ix=json.loads(index.read_bytes())
        rid=ix["run_id"]
        data=measure(c,rid)
        a=data["theory"]
        if c in CT[8:]:
            need(a==schedule(c,0) and data["JJ"]==134 and ix["raw"]["columns"]==185)
            data["count_end_B2_expected"]=1
            # Only report a paired timing for unambiguous, ordered traces.
            if data["flags"] or any(len(p)!=1 for p in (data["data_peaks_ps"],data["carry_peaks_ps"])):
                data["measured_interval_ps"]=None
        g=data["plot_group"]
        entry=json.loads(fetch(BASE,f"{STORE}/publications/{c}/{rid}/{g}.json"))
        need(entry["registry_sha256"]==data["registration_sha256"] and
             entry["raw_sha256"]==data["raw_sha256"]==ix["raw"]["sha256"] and
             set(entry["windows_ps"])==set(data["pages"]) and ix["git_input_commit"]==data["input_commit"])
        (out/(c+".json")).write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+"\n")
        row=dict(case=c,run_id=rid,input_sha=data["input_commit"],JJ=data["JJ"],initial_expected=a["s"],
                 data_expected=a["Nd"],carry_in_expected=a["Nc"],preset_data_ps=join(a["preset_ps"]),
                 data_source_ps=join(a["data_ps"]),carry_source_ps=join(a["carry_ps"]),read_source_ps=a["read_ps"],
                 interval_kind=a["interval_kind"],target_CB_ps=a["target_interval_ps"],
                 data_CB_peaks_ps=join(data["data_peaks_ps"]),carry_CB_peaks_ps=join(data["carry_peaks_ps"]),
                 measured_CB_ps=data["measured_interval_ps"],L9_initial_median_uA=round(data["initial_uA"]["I(L9|XLB_T1_B1)"][1],6),
                 count_end_expected=a["count_state"],carry_out_expected=a["carry_count"],sum_expected=a["sum_count"],
                 after_read_expected=0,raw_sha256=data["raw_sha256"],rows=ix["raw"]["rows"],
                 columns=ix["raw"]["columns"],raw_bytes=ix["raw"]["bytes"],mechanical=data["mechanical"],
                 platform_screen=data["screen"],flags=join(data["flags"]),physical_review="PENDING",
                 group=g,html_directory=f"{CT_SERIES}/{c}/results/{rid}/{g}/",
                 html_files=join(data["pages"]),bridge_path=f"{c}/{rid}/raw.csv")
        rows.append(row)
        print(c,data["screen"],row["measured_CB_ps"],flush=True)
    for c in CT[len(rows):]:
        a=schedule(c,0)
        rows.append(dict(case=c,initial_expected=a["s"],data_expected=a["Nd"],
            carry_in_expected=a["Nc"],preset_data_ps=join(a["preset_ps"]),data_source_ps=join(a["data_ps"]),
            carry_source_ps=join(a["carry_ps"]),read_source_ps=a["read_ps"],
            interval_kind=a["interval_kind"],target_CB_ps=a["target_interval_ps"],
            count_end_expected=a["count_state"],carry_out_expected=a["carry_count"],
            sum_expected=a["sum_count"],after_read_expected=0,mechanical="NOT_RUN",
            platform_screen="HOLD",physical_review="PENDING"))
    with (out/"INDEX.csv").open("x",newline="") as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

if __name__=="__main__":
    if sys.argv[2:]==["--ct05"]:
        root=BASE/"active/research/run-index/CT_V1_20261224"
        with (root/"INDEX.csv").open(newline="") as f:
            previous=list(csv.DictReader(f))
        need(tuple(r["case"] for r in previous)==CT)
        generate(Path(sys.argv[1]),CT[8:],previous[:8])
    else:
        generate(Path(sys.argv[1]),CT[:int(sys.argv[2])] if len(sys.argv)>2 else CT)
