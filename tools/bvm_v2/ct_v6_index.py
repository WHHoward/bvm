"""CT12 compact index builder. Existing V2 registrations only; output must be new."""
import csv
import json
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vault import BASE, CT_V6, CT_SERIES, STORE, record, fetch, need
from ct_v6 import PARENTS, STAGES, INDEX, NA, theory
from ct_v6_measure import measure, static_reference
from ct_v5_measure import marks, OUT, B2, CHAIN, CURRENTS
from ct_v5_index import save, seq


def generate(out,read=measure):
    gate=json.loads((BASE/"active"/INDEX/"GATE.json").read_bytes())
    need(set(gate["cases"])==set(CT_V6[:2]))
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    anchors=[]
    for c,rid in PARENTS:
        rec,_=record(BASE,c,rid)
        anchors.append(dict(case=c,run_id=rid,JJ=124,input_commit=rec["execution_head"],
                     raw_sha256=rec["raw_sha256"],bridge_path=f"{c}/{rid}/raw.csv",
                     static_comparison=c in [r[0] for r in PARENTS[:2]]))
    save(out/"CT11_REFERENCES.csv",anchors)
    refs=[static_reference(s) for s in (0,1)]
    rows=[]
    static=[]
    quiet=[]
    activity=[]
    carry=[]
    for case in CT_V6:
        a=theory(case)
        ix,=(BASE/"active/research/run-index"/case).glob("*.json")
        rid=ix.stem
        index=json.loads(ix.read_bytes())
        rec,seal=record(BASE,case,rid)
        d=read(case,rid)
        g=d["plot_group"]
        pub=json.loads(fetch(BASE,f"{STORE}/publications/{case}/{rid}/{g}.json"))
        need(d["case"]==case and d["run_id"]==rid and d["theory"]==a and d["JJ"]==121)
        need(d["seal"]==pub["registry_sha256"]==seal and d["input_commit"]==index["git_input_commit"])
        need(d["raw_sha256"]==rec["raw_sha256"]==index["raw"]["sha256"]==pub["raw_sha256"])
        need(rec["mechanical"]==d["mechanical"]=="PASS" and rec["physical_review"]=="PENDING")
        need(pub["windows_ps"]==dict(zip(["res.html","res_collision.html","res_junction.html"],
                                        [[0,350],[165,300],[165,300]])))
        if a["N"]==1:
            need(gate["cases"][case]["gate"]==d["single_gate"])
        else:
            need(gate["release"] is True)
        with (out/(case+".json")).open("x") as f:
            json.dump(d,f,allow_nan=False,separators=(",",":"))
            f.write("\n")
        ref=refs[a["s"]]
        for w in ("bias","initial"):
            for group,unit in (("current_uA","uA"),("phase_rad","rad")):
                for sig,(low,med,high) in d["state"][w][group].items():
                    old=ref[w][group].get(sig)
                    static.append(dict(case=case,reference=ref["case"],window=w,signal=sig,
                        unit=unit,min_CT12=low,median_CT12=med,max_CT12=high,
                        min_CT11=old[0] if old else NA,median_CT11=old[1] if old else NA,
                        max_CT11=old[2] if old else NA,
                        median_current_difference_uA=med-old[1] if old and unit=="uA" else NA))
            for k,v in d["state"][w]["quiet_absmax_mV"].items():
                quiet.append(dict(case=case,reference=ref["case"],window=w,node=k,
                    CT12_absmax_mV=v,CT11_absmax_mV=ref[w]["quiet_absmax_mV"][k]))
        for slot in ("preset","formal"):
            w=d[slot]
            for k,p in w["junctions"].items():
                v=w["voltage_mV"][k]
                activity.append(dict(case=case,window=slot,junction=k,delta_rad=p["delta_rad"],net_turns=p["turns"],
                    area_phi0=v["area_phi0"],phase_minus_area=p["residual"],pos_area=v["pos_phi0"],neg_area=v["neg_phi0"],
                    positive_peaks_ps=seq(z[0] for z in v["positive"]),negative_peaks_ps=seq(z[0] for z in v["negative"]),
                    crossings_ps_from_to=seq(f"{t}:{b}>{e}" for t,b,e in p["crossings"])))
        formal=d["formal"]
        carry.append(dict(case=case,B_J11_ps=seq(marks(formal,OUT)),
            **{k+"_phi0":formal["voltage_mV"][k]["area_phi0"] for k in CHAIN},
            B2_B_J1_ps=seq(marks(formal,B2)),
            final_B2_L9_uA=d["state"]["final"]["current_uA"][CURRENTS[1]][1]))
        times=[z[0] for z in formal["voltage_mV"]["CT_D_DRV"]["positive"]]
        row=dict(case=case,run_id=rid,input_commit=d["input_commit"],JJ=121,signals=d["signals"],
            initial_expected=a["s"],inputs_expected=a["N"],source_triggers_ps=seq(a["data_ps"]),
            source_maxima_ps=seq(times),delta_source_ps=a["delta_source_ps"] if a["N"]==2 else NA,
            measured_source_peak_spacing_ps=round(times[1]-times[0],2) if len(times)==2 else (NA if a["N"]==1 else "UNKNOWN"),
            preset_area_phi0=seq(x["area_phi0"] for x in d["areas"]["preset"]),
            single_pulse_areas_Wb=seq(x["area_Wb"] for x in d["areas"]["test"]),
            single_pulse_areas_phi0=seq(x["area_phi0"] for x in d["areas"]["test"]),
            formal_area_phi0=formal["voltage_mV"]["CT_D_DRV"]["area_phi0"])
        for name,k in zip(("JTL1","JTL2","sJTL","T1"),STAGES):
            z=d["stage_timing"]["test"][k]
            row[name+"_crossings_ps"]=seq(z["times_ps"])
            row["delta_"+name+"_ps"]=z["delta_ps"]
        row.update(initial_B1=d["state"]["initial"]["bands"][0],
            initial_B2=d["state"]["initial"]["bands"][1],expected_B1=a["count_B1"],expected_B2=a["count_B2"],
            carry_expected=a["carry_count"],final_B1=d["state"]["final"]["bands"][0],
            final_B2=d["state"]["final"]["bands"][1],
            final_B1_L9_uA=d["state"]["final"]["current_uA"][CURRENTS[0]][1],
            final_B2_L9_uA=d["state"]["final"]["current_uA"][CURRENTS[1]][1],
            SUM_readout=NA,after_read=NA,single_gate=d["single_gate"],mechanical=d["mechanical"],
            platform=d["platform"],platform_flags="|".join(d["platform_flags"]),
            comparison_flags="|".join(d["comparison_flags"]),late_activity="|".join(d["late_voltage_activity"]),
            raw_sha256=d["raw_sha256"],rows=rec["rows"],columns=rec["columns"],raw_bytes=rec["files"]["raw.csv"]["size"],
            group=g,html_directory=f"{CT_SERIES}/{case}/results/{rid}/{g}/",html_files="|".join(pub["windows_ps"]),
            bridge_path=f"{case}/{rid}/raw.csv",physical_review="PENDING",diagnostic=case+".json")
        rows.append(row)
    for name,items in (("INDEX",rows),("STATIC",static),("QUIET",quiet),("ACTIVITY",activity),("CARRY",carry)):
        save(out/(name+".csv"),items)
    return rows


if __name__=="__main__":
    generate(Path(sys.argv[1]))
