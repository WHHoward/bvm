"""Regenerate CT-V7 compact evidence from registered runs, without launching JoSIM."""
import csv
import json
import sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"scripts")]
from vault import BASE, STORE, CT_SERIES, CT13, CT14, record, fetch, need
from ct_v7 import ANCHORS, STAGES, C1, C2, B2, TAIL, OUTPUT
from ct_v7_measure import measure, source, delays, JJS, LINKS
from ct_v6_measure import registered
from ct_v5_measure import qualify, CURRENTS
from ct_v5_index import save

def join(seq):
    if isinstance(seq,str):
        return seq
    return "|".join(map(str,seq)) or "NONE"


def anchor(c,rid):
    # CT12 waveforms stay in the original location. Use only available signals.
    p=BASE/"active/research/run-index/CT_V6_20261224"/(c+".json")
    d=json.loads(p.read_bytes())
    rec,seal,m,df=registered(c,rid)
    need(seal==d["seal"] and d["run_id"]==rid and d["raw_sha256"]==rec["raw_sha256"])
    a=d["theory"]
    a.update(component_area_phi0=1,source_type="SEPARATED_SOURCE",delta_source_fs=4000,carry_B1=1,carry_B2=0)
    t=df.time.to_numpy()
    d["source"]=source(a,t,(t*1e12).round(8),df["V(CT_D_DRV)"].to_numpy())
    d["terminal_bands"]=d["state"]["final"]["bands"][:2]
    return d


def activity_rows(c,d,signals,stages):
    a=d["theory"]
    main=d["formal"]
    for window in ("preset","formal"):
        w=d[window]
        for node,v in w["voltage_mV"].items():
            p=w["junctions"].get(node,{})
            pos=[r[0] for r in p.get("crossings",[]) if r[2]>r[1]]
            neg=[r[0] for r in p.get("crossings",[]) if r[2]<r[1]]
            signals.append(dict(case=c,window=window,node_or_junction=node,
                pos_peaks_ps=join(z[0] for z in v["positive"]),pos_mV=join(z[1] for z in v["positive"]),
                neg_peaks_ps=join(z[0] for z in v["negative"]),neg_mV=join(-z[1] for z in v["negative"]),
                min_mV=v["min"],max_mV=v["max"],area_phi0=v["area_phi0"],
                pos_area_phi0=v["pos_phi0"],neg_area_phi0=v["neg_phi0"],
                delta_rad=p.get("delta_rad","N/A"),net_turns=p.get("turns","N/A"),
                relative_end_turns=p.get("end_from_initial_turns","N/A"),phase_minus_area=p.get("residual","N/A"),
                forward_count=len(pos) if p else "N/A",reverse_count=len(neg) if p else "N/A",
                forward_ps=join(pos),reverse_ps=join(neg),
                signed_transitions=join(f"{t}:{b}>{e}" for t,b,e in p.get("crossings",[]))))
    result={}
    for k in JJS:
        if k not in main["junctions"]:
            stages.append(dict.fromkeys(stages[0],"NOT_PROBED") | dict(case=c,junction=k))
            continue
        p=main["junctions"][k]
        v=main["voltage_mV"][k]
        forward=[z[0] for z in p["crossings"] if z[2]>z[1]]
        reverse=[z[0] for z in p["crossings"] if z[2]<z[1]]
        candidate=delays(forward)
        # Preserve both CT12 phase/area-support and the preregistered stricter peak-pair screen.
        supported=not reverse and qualify(main,k,len(forward))
        match=(supported and len(forward)==len(v["positive"]) and
               all(abs(t-q[0])<=2.0 for t,q in zip(forward,v["positive"])))
        paired=delays(forward if match else [])
        if c in CT13+CT14:
            need(paired==d["stage_timing"][k]["paired"])
        offsets="UNKNOWN"
        if k in STAGES and a["source_type"]=="SEPARATED_SOURCE" and match and len(forward)==a["N"]:
            z=np.round(np.array(forward)-a["data_ps"],2)
            if min(z)>0:
                offsets=join(z)
        stages.append(dict(case=c,junction=k,positive_crossings=len(forward),negative_crossings=len(reverse),
             forward_ps=join(forward),reverse_ps=join(reverse),positive_voltage_regions=len(v["positive"]),
             phase_area_support=supported,net_turns=p["turns"],integral_phi0=v["area_phi0"],residual=p["residual"],
             candidate_intervals_ps=join(candidate["intervals"]),candidate_min_ps=candidate["minimum"],
             candidate_max_ps=candidate["maximum"],candidate_mean_ps=candidate["mean"],
             paired_intervals_ps=join(paired["intervals"]),paired_min_ps=paired["minimum"],
             paired_max_ps=paired["maximum"],paired_mean_ps=paired["mean"],ordered_source_offsets_ps=offsets))
        # A separate CT12-compatible phase-marker series. Keep the stricter
        # pre-registered pairing (including UNKNOWN) unchanged alongside it.
        row=stages[-1]
        row["phase_area_intervals_ps"]=join(candidate["intervals"]) if supported else "UNKNOWN"
        row["source_relative_phase_ps"]="UNKNOWN"
        if k in STAGES and supported and a["source_type"]=="SEPARATED_SOURCE" and len(forward)==a["N"]:
            offsets=np.round(np.array(forward)-a["data_ps"],2)
            if min(offsets)>0:
                row["source_relative_phase_ps"]=join(offsets)
        result[k]=row
    return result


def extra_marks(case,rid,d):
    # Navigation only: additionally retain local extrema inside a long
    # above-threshold region. Never feed these into the pairing decision.
    rec,_,_,df=registered(case,rid)
    need(rec["raw_sha256"]==d["raw_sha256"])
    t=(df.time.to_numpy()*1e12).round(8)
    region=(t>=165)&(t<330)
    clock=t[region]
    details={}
    for node in d["formal"]["voltage_mV"]:
        if "BIAS" in node:continue
        v=df[f"V({node})"].to_numpy()[region]*1e3
        starts=np.r_[0,np.flatnonzero(v[1:]!=v[:-1])+1]
        levels=v[starts]
        centers=np.arange(1,len(levels)-1)
        up=centers[(levels[1:-1]>=.30)&(levels[1:-1]>levels[:-2])&(levels[1:-1]>levels[2:])]
        dn=centers[(levels[1:-1]<=-.30)&(levels[1:-1]<levels[:-2])&(levels[1:-1]<levels[2:])]
        details[node]=[[float(clock[i]),float(v[i])] for i in starts[np.sort(np.r_[up,dn])]]
    return details


def generate(out,group,read=measure):
    need(group in (13,14))
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    rows=[]
    signals=[]
    stages=[]
    storage=[]
    currents=[]
    sources=[]
    transition_rows=[]
    extrema=[]
    for c in (CT13+tuple(x[0] for x in ANCHORS) if group==13 else CT14):
        old=c in dict(ANCHORS)
        ix,=(BASE/"active/research/run-index"/c).glob("*.json")
        rid=ix.stem
        rec,seal=record(BASE,c,rid)
        if old:need(rid==dict(ANCHORS)[c])
        d=anchor(c,rid) if old else read(c,rid)
        g=rec["group"]
        pub=json.loads(fetch(BASE,f"{STORE}/publications/{c}/{rid}/{g}.json"))
        need(d["seal"]==seal==pub["registry_sha256"] and d["case"]==c and d["run_id"]==rid)
        need(rec["raw_sha256"]==d["raw_sha256"]==pub["raw_sha256"]==json.loads(ix.read_bytes())["raw"]["sha256"])
        need(rec["execution_head"]==d["input_commit"] and d["JJ"]==121 and d["physical_review"]=="PENDING")
        need(d["mechanical"]==rec["mechanical"]=="PASS" and d["signals"]==(223 if old else 250))
        need(pub["windows_ps"]=={"res.html":[0,350],"res_collision.html":[165,300],"res_junction.html":[165,300]})
        a=d["theory"]
        src=d["source"]
        state=d["state"]
        need(src["screen"]=="PASS")
        for node,values in extra_marks(c,rid,d).items():
            extrema.append(dict(case=c,node=node,local_extrema_ps_signed_mV=join(f"{t}:{y:.9g}" for t,y in values)))
        if not old:
            for bit in ("B1","B2"):
                for when,label in d["state"][bit+"_trace"]:
                    transition_rows.append(dict(case=c,bit=bit,first_sample_ps=when,reference_band=label))
            with (out/(c+".json")).open("x") as f:
                json.dump(d,f,allow_nan=False,separators=(",",":"))
        # One scope per PWL component count. No individual-area inference in the overlap region.
        sources.append(dict(case=c,source_type=a["source_type"],time_ps=join(a["data_ps"]),
            expected_components=a["N"],theory_each_phi0=1,expected_formal_phi0=a["N"],
            measured_formal_phi0=src["actual_formal_phi0"],measured_formal_Wb=src["actual_formal_Wb"],
            measured_preset_phi0=src["preset_phi0"],full_run_phi0=src["total_including_preset_phi0"],
            measured_separated_phi0=join(src["separate_areas_phi0"]),peak_mV=src["max_formal_mV"],
            max_error_V=src["max_error_V"],check=src["screen"],
            knots_fs_mV=join(f"{x}:{y}" for x,y,z in src["breakpoints_fs_expected_measured_mV"]+[[350000,0,None]]),
            sampled_at_knots_mV=join(z for x,y,z in src["breakpoints_fs_expected_measured_mV"])))
        summary=activity_rows(c,d,signals,stages)
        for k in ("preset","formal"):
            for name,stats in d[k]["current_uA"].items():
                currents.append(dict(case=c,window=k,device=name,**stats))
        for j in range(2):
            key=CURRENTS[j]
            for w in ("bias","initial","final","tail"):
                low,median,high=state[w]["current_uA"][key]
                storage.append(dict(case=c,bit=j+1,window=w,min_uA=low,median_uA=median,max_uA=high,
                                    current_band=state[w]["bands"][j],terminal=d["terminal_bands"][j]))
        z=dict(case=c,origin="CT12_anchor" if old else "CT"+str(group)+"_new",run_id=rid,
            input_commit=d["input_commit"],JJ=121,signals=d["signals"],step_ps=.01,stop_ps=350,
            initial_expected=a["s"],source_components=a["N"],delta_fs=a["delta_source_fs"],
            delta_source_ps=a["delta_source_ps"],source_type=a["source_type"],source_triggers_ps=join(a["data_ps"]),
            peak_mV=src["max_formal_mV"],formal_area_phi0=src["actual_formal_phi0"],max_error_V=src["max_error_V"],
            source_check=src["screen"],initial_B1=state["initial"]["bands"][0],initial_B2=state["initial"]["bands"][1],
            expected_B1=a["count_B1"],expected_Carry1=a["carry_B1"],expected_B2=a["count_B2"],expected_Carry2=a["carry_B2"],
            final_B1_band=d["terminal_bands"][0],final_B2_band=d["terminal_bands"][1])
        for name,k in zip(("JTL1","JTL2","sJTL","B1_input","B1_carry","B2_input","B2_carry","last_sJTL"),
                          (*STAGES,C1,B2,C2,"BJ1|"+TAIL)):
            z[name+"_forward_ps"]=summary.get(k,{}).get("forward_ps","NOT_PROBED")
            z[name+"_phase_area_intervals_ps"]=summary.get(k,{}).get("phase_area_intervals_ps","NOT_PROBED")
            z[name+"_paired_delta_ps"]=summary.get(k,{}).get("paired_intervals_ps","NOT_PROBED")
        for name in LINKS:
            z[name+"_area_phi0"]=d["formal"]["voltage_mV"].get(name,{}).get("area_phi0","NOT_PROBED")
        z.update(SUM_readout="N/A",read_clear="N/A",mechanical=d["mechanical"],platform_screen=d["platform"],
            platform_flags="|".join(d["platform_flags"]),observations="|".join(d["comparison_flags"]),
            late_activity="|".join(d["late_voltage_activity"]),physical_review="PENDING",raw_sha256=d["raw_sha256"],
            raw_bytes=rec["files"]["raw.csv"]["size"],rows=rec["rows"],columns=rec["columns"],plot_group=g,
            html_directory=f"{CT_SERIES}/{c}/results/{rid}/{g}/",html_files=join(pub["windows_ps"]),
            bridge_path=f"{c}/{rid}/raw.csv",diagnostics=("../CT_V6_20261224/" if old else "")+c+".json")
        rows.append(z)
    rows.sort(key=lambda z:(z["initial_expected"],z["delta_fs"],z["source_components"]))
    need(len(rows)==(18 if group==13 else 16))
    for name,items in (("INDEX",rows),("STAGES",stages),("SOURCE",sources),("STORAGE",storage),("CURRENTS",currents)):
        save(out/(name+".csv"),items)
    save(out/"BAND_TRACE.csv",transition_rows)
    save(out/"LOCAL_EXTREMA.csv",extrema)
    for s in (0,1):
        save(out/f"ACTIVITY_S{s}.csv",[r for r in signals if f"_S{s}_" in r["case"]])
    return rows


if __name__=="__main__":
    generate(Path(sys.argv[2]),int(sys.argv[1]))
