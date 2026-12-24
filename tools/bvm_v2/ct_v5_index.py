"""CT-V5 registration and native-grid measurement index, no solver."""
import csv
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vault import BASE, STORE, CT_SERIES, CT_V5, record, need, fetch
from ct_v5 import continuation, SINGLES, JJ, INDEX, branch, theory
from ct_v5_measure import measure, B1, B2, OUT, marks


def save(path,rows):
    with path.open("x",newline="") as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def seq(values):
    return "|".join(str(v) for v in values) or "NONE"


def reference_rows():
    seen=set()
    for v in range(1,5):
        path=BASE/f"active/research/run-index/CT_V{v}_20261224/INDEX.csv"
        for r in csv.DictReader(path.read_text().splitlines()):
            c=r["case"]
            if c in seen or not r["run_id"]:continue
            seen.add(c)
            rec,_=record(BASE,c,r["run_id"])
            need(rec["execution_head"]==r.get("input_commit",r.get("input_sha")) and
                 rec["raw_sha256"]==r["raw_sha256"] and int(r["JJ"])==134)
            yield dict(case=c,origin=f"CT-V{v}",JJ=134,run_id=r["run_id"],
                input_commit=rec["execution_head"],raw_sha256=rec["raw_sha256"],
                group=rec["group"],bridge_path=f"{c}/{r['run_id']}/raw.csv",
                original_index="../"+path.parent.name+"/INDEX.csv")


def generate(out,read=measure):
    gates=json.loads((BASE/"active"/INDEX/"SINGLE_GATES.json").read_bytes())["topologies"]
    out.mkdir(parents=True,exist_ok=False)
    save(out/"REFERENCES.csv",list(reference_rows()))
    rows=[]
    static=[]
    activity=[]
    stages=[]
    for c in CT_V5:
        top=c[:4]
        gate=gates[top]
        single=c in SINGLES[top]
        a=theory(c)
        r=dict(case=c,topology=top,JJ=JJ[top],initial_expected=a["s"],D_expected=a["Nd"],C_expected=a["Nc"],
            preset_ps=seq(a["preset_ps"]),data_source_ps=seq(a["data_ps"]),carry_source_ps=seq(a["carry_ps"]),
            delta_source_ps=a["delta_source_ps"] if not single else "N/A",
            expected_B1=a["count_B1"],expected_B2=a["count_B2"],expected_carry=a["carry_count"],
            SUM_readout="N/A",read_clear="N/A",release_doubles=gate["allow_doubles"],physical_review="PENDING",
            mechanical="NOT_RUN",single_gate="N/A",platform_screen="NOT_RUN",reason="",
            run_id="",input_commit="",raw_sha256="",signals="",rows="",raw_bytes="",group="",
            html_directory="",html_files="",bridge_path="",diagnostic="",initial_B1="",initial_B2="",
            final_B1="",final_B2="",pwl_D_peaks_ps="",pwl_C_peaks_ps="",D_last_ps="",C_last_ps="",
            delta_last_stage_ps="",T1_B_J1_ps="",delta_T1_ps="",B_J11_ps="",B2_B_J1_ps="",
            shift_BJ2_turns="",platform_flags="",comparison_flags="",late_activity="")
        rows.append(r)
        path=BASE/"active/research/run-index"/c
        if continuation(c):
            r["reason"]="Owner-authorized dual-input continuation. Original single gate HOLD retained."
        elif not single and not gate["allow_doubles"]:
            need(not list(path.glob("*.json")) and not (BASE/STORE/"attempts"/c).exists())
            r["reason"]="Single gate HOLD: "+seq([k for k,v in gate["cases"].items() if v["gate"]!="PASS"])
            continue
        ix,=path.glob("*.json")
        rid=ix.stem
        index=json.loads(ix.read_bytes())
        rec,seal=record(BASE,c,rid)
        d=read(c,rid)
        g=d["plot_group"]
        pub=json.loads(fetch(BASE,f"{STORE}/publications/{c}/{rid}/{g}.json"))
        need(d["case"]==c and d["run_id"]==rid and d["theory"]==a and d["JJ"]==JJ[top])
        need(d["seal"]==pub["registry_sha256"]==seal and d["input_commit"]==index["git_input_commit"])
        need(d["raw_sha256"]==rec["raw_sha256"]==index["raw"]["sha256"]==pub["raw_sha256"])
        need(rec["mechanical"]==d["mechanical"]=="PASS" and rec["physical_review"]=="PENDING")
        need(pub["windows_ps"]==dict(zip(["res.html","res_collision.html","res_junction.html"],
                                        [[0,350],[165,300],[165,300]])))
        if single:
            need(gate["cases"][c]["gate"]==d["single_gate"])
        with (out/(c+".json")).open("x") as f:
            json.dump(d,f,allow_nan=False,separators=(",",":"))
            f.write("\n")
        formal=d["formal"]
        sources=d["source_peaks"]
        states=d["state"]
        for side in ("D" if top=="CT11" else "DC"):
            for slot in ("preset","test"):
                tag=slot+"_"+side
                marks_by_device=d["branch_activity"][tag]
                coil=marks_by_device["coil"]
                extremum=marks_by_device["coil_uA"]
                window=d["preset" if slot=="preset" else "formal"]
                def times(sig):
                    return seq(marks(window,sig)) if sig in window["junctions"] else "N/A"
                stages.append(dict(case=c,window=slot,branch=side,
                    source_peaks_ps=seq(z[0] for z in d["source_peaks"][tag]),
                    B01_ps=times(f"B01|XCT_DC_{side}"),B02_ps=times(f"B02|XCT_DC_{side}"),
                    B03_ps=times(f"B03|XCT_DC_{side}"),
                    jtl2_B01_ps=times(f"B01|XCT_JTL_{side}"),jtl2_B02_ps=times(f"B02|XCT_JTL_{side}"),
                    sJTL_BJ1_ps=times(f"BJ1|"+("XLB_SJTL_3_C1" if side=="D" else "XLB_TS_CARRY_B1_S1")),
                    output_coil=coil,min_uA=extremum["min"],min_ps=extremum["min_ps"],
                    max_uA=extremum["max"],max_ps=extremum["max_ps"]))
        r.update(mechanical=d["mechanical"],single_gate=d["single_gate"],platform_screen=d["platform"],
            run_id=rid,input_commit=d["input_commit"],raw_sha256=d["raw_sha256"],signals=d["signals"],
            rows=rec["rows"],raw_bytes=rec["files"]["raw.csv"]["size"],group=g,
            html_directory=f"{CT_SERIES}/{c}/results/{rid}/{g}/",html_files="|".join(pub["windows_ps"]),
            bridge_path=f"{c}/{rid}/raw.csv",diagnostic=c+".json",
            initial_B1=states["initial"]["bands"][0],initial_B2=states["initial"]["bands"][1],
            final_B1=states["final"]["bands"][0],final_B2=states["final"]["bands"][1],
            pwl_D_peaks_ps=seq(x[0] for x in sources["test_D"]),
            pwl_C_peaks_ps=seq(x[0] for x in sources["test_C"]) if "test_C" in sources else "N/A",
            D_last_ps=seq(marks(formal,branch("D",top)[0][-1])),
            C_last_ps=seq(marks(formal,branch("C",top)[0][-1])) if top!="CT11" else "N/A",
            delta_last_stage_ps=d["delta_last_stage_ps"],T1_B_J1_ps=seq(marks(formal,B1)),
            delta_T1_ps=d["delta_T1_ps"],B_J11_ps=seq(marks(formal,OUT)),B2_B_J1_ps=seq(marks(formal,B2)),
            shift_BJ2_turns=d["shift_screen"]["test"]["BJ2_observed_turns"],
            platform_flags="|".join(d["platform_flags"]),comparison_flags="|".join(d["comparison_flags"]),
            late_activity="|".join(d["late_voltage_activity"]))
        for window in ("bias","initial","final","tail"):
            for field,unit in (("current_uA","uA"),("phase_rad","rad")):
                for sig,(low,median,high) in states[window][field].items():
                    static.append(dict(case=c,window=window,signal=sig,unit=unit,minimum=low,median=median,maximum=high))
        for window in ("preset","formal"):
            w=d[window]
            for k,p in w["junctions"].items():
                v=w["voltage_mV"][k]
                activity.append(dict(case=c,window=window,junction=k,delta_rad=p["delta_rad"],net_turns=p["turns"],
                    area_phi0=v["area_phi0"],phase_minus_area=p["residual"],pos_area=v["pos_phi0"],neg_area=v["neg_phi0"],
                    positive_peaks_ps=seq(z[0] for z in v["positive"]),negative_peaks_ps=seq(z[0] for z in v["negative"]),
                    crossings_ps_from_to=seq(f"{t}:{b}>{e}" for t,b,e in p["crossings"])))
    save(out/"INDEX.csv",rows)
    save(out/"STAGES.csv",stages)
    for top in JJ:
        save(out/(top+"_STATIC.csv"),[r for r in static if r["case"].startswith(top)])
    save(out/"ACTIVITY.csv",activity)
    return rows


if __name__=="__main__":
    generate(Path(sys.argv[1]))
