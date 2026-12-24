"""Read-only CT15 dual-CB tables and matched CT-V4 comparisons."""
import csv
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vault import BASE, STORE, CT_SERIES, CT15, record, fetch, need
from ct_v8 import INPUT, ARMS, COMMON, LAST, TARGET, INDEX, NA, theory, B1, B2, C1
from ct_v8_measure import measure, UNK
from ct_v5_index import save, seq

BRANCH={"D":ARMS[0],"C":ARMS[1],"Shift":ARMS[2]}
STATIC_KEYS=[*(f"I(L{i}|{x})" for x in ARMS for i in range(1,5)),
             *(f"I(L{i}|{TARGET})" for i in (1,2,9)),"I(L9|XLB_T1_B2)",
             "I(L7|XLB_D2_B1)","I(L3|XLB_RESULT_B1)",
             *("I(L2|"+x+")" for x in LAST.values())]
IMPORTANT={(0,x) for x in (0,2,3,4,6,8)}|{(1,x) for x in (0,4,6,8)}


def delta(x,y):
    return x-y if all(isinstance(q,(int,float)) for q in (x,y)) else UNK


def arm(d,x):
    a=d["theory"]
    shape=d["shape"][x]
    r=shape["main"]
    src=a["data_ps" if x=="D" else "carry_ps"]
    v=d["formal"]["voltage_mV"][INPUT[x]]
    n="BJ1|"+LAST[x]
    jj=d["formal"]["junctions"][n]
    current=d["formal"]["current_uA"]["L2|"+LAST[x]]
    return dict(case=d["case"],branch=x,source_ps=src[0] if src else NA,port=INPUT[x],
        peak_ps=r["ps"] if r else UNK,peak_mV=r["mV"] if r else UNK,
        delay_ps=round(r["ps"]-src[0],5) if r and src else UNK if src else NA,
        FWHM_ps=r["half"]["width_ps"] if r else UNK,
        half_start_ps=r["half"]["start_ps"] if r else UNK,half_end_ps=r["half"]["end_ps"] if r else UNK,
        pos_area=v["pos_phi0"],neg_area=v["neg_phi0"],signed_area=v["area_phi0"],
        threshold_positive_ps=seq(z[0] for z in v["positive"]),threshold_negative_ps=seq(z[0] for z in v["negative"]),
        candidates_ps=seq(z["ps"] for z in shape["candidates"]),sJTL_BJ1_turns=jj["turns"],
        sJTL_BJ1_crossings=seq(f"{t}:{i}>{j}" for t,i,j in jj["crossings"]),
        L2_min_uA=current["min"],L2_min_ps=current["min_ps"],L2_max_uA=current["max"],L2_max_ps=current["max_ps"])


def basic(d):
    c=d["case"]
    rid=d["run_id"]
    g=d["plot_group"]
    rec,seal=record(BASE,c,rid)
    pub=json.loads(fetch(BASE,f"{STORE}/publications/{c}/{rid}/{g}.json"))
    need(seal==d["seal"]==pub["registry_sha256"] and rec["raw_sha256"]==d["raw_sha256"]==pub["raw_sha256"])
    need(rec["execution_head"]==d["input_commit"] and rec["mechanical"]==d["mechanical"]=="PASS")
    a=d["theory"]
    branch={x:arm(d,x) for x in "DC"}
    source=a["carry_ps"][0]-a["data_ps"][0] if a["carry_ps"] and a["data_ps"] else NA
    eq=d["common"]["full_identity"]
    q=dict(case=c,run_id=rid,input_commit=d["input_commit"],JJ=d["JJ"],signals=d["signals"],
        initial_expected=a["s"],data_source_ps=seq(a["data_ps"]),carry_source_ps=seq(a["carry_ps"]),
        delta_source_ps=source,D_peak_ps=branch["D"]["peak_ps"],C_peak_ps=branch["C"]["peak_ps"],
        D_FWHM_ps=branch["D"]["FWHM_ps"],C_FWHM_ps=branch["C"]["FWHM_ps"],**d["overlap"],
        delta_T1_ps=d["delta_T1_ps"],B_J1_times_ps=seq(z[0] for z in d["formal"]["junctions"][B1]["crossings"]),
        common_signed_area_phi0=eq["measured_phi0"],KCL_max_uA=d["common"]["formal"]["max_abs_uA"],
        max_abs_identity_error_phi0=max(abs(z["residual_phi0"]) for z in eq["branches"].values()),
        initial_B1=d["state"]["initial"]["bands"][0],initial_B2=d["state"]["initial"]["bands"][1],
        expected_B1=(a["s"]+a["Nd"]+a["Nc"])%2,expected_B2=(a["s"]+a["Nd"]+a["Nc"])//2,
        final_B1=d["state"]["final"]["bands"][0],final_B2=d["state"]["final"]["bands"][1],
        B1_Carry_area=d["formal"]["voltage_mV"]["LB_C_B1"]["area_phi0"],
        B2_input_area=d["formal"]["voltage_mV"]["LB_T1_I_B2"]["area_phi0"],
        mechanical=d["mechanical"],single_gate=d["single_gate"],platform=d["platform"],
        platform_flags="|".join(d["platform_flags"]),comparison_flags="|".join(d["comparison_flags"]),
        physical_review="PENDING",raw_sha256=d["raw_sha256"],rows=rec["rows"],columns=rec["columns"],
        raw_bytes=rec["files"]["raw.csv"]["size"],plot_group=g,
        html_directory=f"{CT_SERIES}/{c}/results/{rid}/{g}/",html_files=seq(pub["windows_ps"]),
        bridge_path=f"{c}/{rid}/raw.csv")
    for side,x in BRANCH.items():
        for j in (1,2):
            q[f"{side}_BJ{j}_turns"]=d["formal"]["junctions"][f"BJ{j}|{x}"]["turns"]
    for key,n in (("T1_in",B1),("B1_out",C1),("B2_in",B2)):
        q[key+"_turns"]=d["formal"]["junctions"][n]["turns"]
    return q


def compare_history(d,h):
    z=basic(d)
    a=basic(h)
    item=dict(case=d["case"],reference=h["case"],reference_id=h["run_id"],
        reference_sha256=h["raw_sha256"],reference_commit=h["input_commit"],
        state=z["initial_expected"],delta_source_ps=z["delta_source_ps"],
        focus=(z["initial_expected"],z["delta_source_ps"]) in IMPORTANT)
    need(z["initial_expected"]==a["initial_expected"] and z["delta_source_ps"]==a["delta_source_ps"])
    for k in ("delta_CB_input_ps","delta_T1_ps","half_intersection_ps","normalized_overlap",
              "common_signed_area_phi0","initial_B1","initial_B2","final_B1","final_B2",
              "B1_Carry_area","B2_input_area","T1_in_turns","B1_out_turns","B2_in_turns",
              *(f"{side}_BJ{j}_turns" for side in BRANCH for j in (1,2))):
        item[k+"_CT15"]=z[k]
        item[k+"_CT_V4"]=a[k]
    for x in "DC":
        u,v=arm(d,x),arm(h,x)
        for k in ("delay_ps","peak_mV","FWHM_ps","pos_area","neg_area","signed_area","sJTL_BJ1_turns"):
            item[f"{x}_{k}_CT15"]=u[k]
            item[f"{x}_{k}_CT_V4"]=v[k]
            item[f"{x}_{k}_change"]=delta(u[k],v[k])
    return item


def common_pairs(d):
    """Summarize the valley cut for every pair. Keep multi-lobed waveforms explicit."""
    x=d["common"]
    peaks=x["peaks"]
    ranked=sorted(range(len(peaks)),key=lambda j:-peaks[j]["mV"])
    rows=[]
    for i,p in enumerate(peaks):
        for j in range(i+1,len(peaks)):
            q=peaks[j]
            # Each intermediate cut is the native minimum between adjacent candidates.
            cut=min(range(i+1,j+1),key=lambda k:x["boundaries"][k]["mV"])
            b=x["boundaries"][cut]
            h1,h2=p["half"] or {},q["half"] or {}
            primary=sorted(ranked[:2])==[i,j]
            distinct=(h1 and h2 and h1["end_ps"]<h2["start_ps"] and
                (len(peaks)==2 or peaks[ranked[2]]["mV"]<.8*min(p["mV"],q["mV"])))
            rows.append(dict(case=d["case"],peak1_ps=p["ps"],peak1_mV=p["mV"],peak2_ps=q["ps"],
                peak2_mV=q["mV"],width1_ps=h1.get("width_ps",UNK),width2_ps=h2.get("width_ps",UNK),
                two_largest=primary,dominant_pair=("RESOLVED" if distinct else UNK) if primary else "CANDIDATE",
                valley_ps=b["ps"],valley_mV=b["mV"],boundary_index=cut,
                left_phi0=sum(e["measured_phi0"] for e in x["segments"][:cut]),
                right_phi0=sum(e["measured_phi0"] for e in x["segments"][cut:])))
    return rows


def write_json(out,d):
    with (out/(d["case"]+".json")).open("x") as f:
        json.dump(d,f,allow_nan=False,separators=(",",":"))


def profiles(d):
    """Use raw peak-centered samples only for shape, leaving absolute times intact."""
    import numpy as np
    import pandas as pd
    from vault import opened
    rec,seal=record(BASE,d["case"],d["run_id"])
    pin=rec["files"]["raw.csv"]
    need(pin["sha256"]==d["raw_sha256"] and seal==d["seal"])
    keys=["time",*(f"V({n})" for n in INPUT.values())]
    with opened(BASE,pin["path"],pin) as (f,_):
        df=pd.read_csv(f,usecols=keys,float_precision="round_trip")
    ticks=np.rint(df.time.to_numpy()*1e14).astype(int)
    values={}
    for x,node in INPUT.items():
        r=d["shape"][x]["main"]
        if not r:
            values[x]=None
            continue
        dt=ticks-round(r["ps"]*100)
        sel=(dt>=-600)&(dt<1000)
        need(np.array_equal(dt[sel],np.arange(-600,1000)),"CT15_TIMING_GRID")
        v=df[f"V({node})"].to_numpy()[sel]*1e3
        need(abs(v[600]-r["mV"])<1e-9)
        values[x]=v
    return values


def shape_change(current,ref):
    import numpy as np
    if current is None or ref is None:
        return dict(rms_mV=UNK,max_abs_mV=UNK,peak_normalized_rms=UNK)
    rms=lambda u:float(np.sqrt(np.mean(u**2)))
    return dict(rms_mV=rms(current-ref),max_abs_mV=float(np.max(np.abs(current-ref))),
                peak_normalized_rms=rms(current/current[600]-ref/ref[600]))


def generate(out,read=measure,profile=profiles):
    gate=json.loads((BASE/"active"/INDEX/"GATE.json").read_bytes())
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    hist=out/"CT_V4"
    hist.mkdir()
    history={}
    for r in csv.DictReader((BASE/"active/research/run-index/CT_V4_20261224/INDEX.csv").open()):
        s,dt=int(r["initial_expected"]),int(r["target_delta_ps"])
        if dt not in (0,1,2,3,4,6,8,20):continue
        d=read(r["case"],r["run_id"])
        need(d["raw_sha256"]==r["raw_sha256"] and d["input_commit"]==r["input_commit"])
        history[s,dt]=d
        write_json(hist,d)
    need(len(history)==16)
    singles={}
    single_profiles={}
    tables={k:[] for k in ("INDEX","INPUTS","BALANCE","SEGMENTS","COMMON_PAIRS","JUNCTIONS","CURRENTS","HISTORY","STATIC","NODES")}
    for c in CT15:
        single=c in CT15[:4]
        if not single and not gate["release"]:
            a=theory(c)
            tables["INDEX"].append(dict(case=c,JJ=128,initial_expected=a["s"],
                delta_source_ps=a["delta_source_ps"],mechanical="NOT_RUN",platform="SINGLE_GATE_HOLD",
                physical_review="PENDING",SUM_readout=NA,after_read=NA))
            continue
        ix,=(BASE/"active/research/run-index"/c).glob("*.json")
        d=read(c,ix.stem)
        need(d["case"]==c and d["run_id"]==ix.stem and d["theory"]==theory(c))
        z=basic(d)
        z.update(SUM_readout=NA,after_read=NA,diagnostic=c+".json")
        tables["INDEX"].append(z)
        write_json(out,d)
        s=d["theory"]["s"]
        current=profile(d)
        if single:
            side="D" if d["theory"]["Nd"] else "C"
            singles[s,side]=arm(d,side)
            single_profiles[s,side]=current[side]
            need(d["single_gate"]==gate["cases"][c]["gate"])
        for x in "DC":
            q=arm(d,x)
            ref=None if single else singles[s,x]
            q["matched_single"]=ref["case"] if ref else NA
            for k in ("peak_mV","delay_ps","FWHM_ps","pos_area","neg_area","signed_area"):
                q["change_"+k]=delta(q[k],ref[k]) if ref else NA
            q.update(shape_change(current[x],None if single else single_profiles[s,x]))
            tables["INPUTS"].append(q)
        h=history.get((s,z["delta_source_ps"]))
        if h:
            detail=compare_history(d,h)
            old=profile(h)
            for x in "DC":
                detail.update({x+"_"+key:value for key,value in shape_change(current[x],old[x]).items()})
            tables["HISTORY"].append(detail)
        for window in ("bias","initial","final","tail"):
            for k in STATIC_KEYS:
                lo,md,hi=d["state"][window]["current_uA"][k]
                old=h["state"][window]["current_uA"][k][1] if h else NA
                tables["STATIC"].append(dict(case=c,window=window,signal=k,minimum_uA=lo,median_uA=md,
                    maximum_uA=hi,reference=h["case"] if h else NA,reference_median_uA=old,
                    change_uA=md-old if h else NA))
        for slot in ("preset","formal"):
            w=d[slot]
            for k,p in w["junctions"].items():
                v=w["voltage_mV"][k]
                tables["JUNCTIONS"].append(dict(case=c,window=slot,junction=k,
                    initial_rad=p["baseline_rad"],delta_rad=p["delta_rad"],net_turns=p["turns"],
                    signed_phi0=v["area_phi0"],residual=p["residual"],
                    crossings=seq(f"{t}:{b}>{e}" for t,b,e in p["crossings"]),
                    positive=seq(p[0] for p in v["positive"]),negative=seq(p[0] for p in v["negative"])))
            for k,r in w["current_uA"].items():
                tables["CURRENTS"].append(dict(case=c,window=slot,branch=k,**r))
            for k in (COMMON,*INPUT.values(),"LB_C_B1","LB_T1_I_B2"):
                v=w["voltage_mV"][k]
                tables["NODES"].append(dict(case=c,window=slot,node=k,area=v["area_phi0"],
                    positive=v["pos_phi0"],negative=v["neg_phi0"],
                    positive_ps_mV=seq(f"{t}:{y}" for t,y in v["positive"]),
                    negative_ps_mV=seq(f"{t}:{-y}" for t,y in v["negative"])))
        tables["COMMON_PAIRS"].extend(common_pairs(d))
        kcl=d["common"]
        for section,segments in (("full",[kcl["full_identity"]]),("split",kcl["segments"])):
            for j,r in enumerate(segments):
                for x,u in r["branches"].items():
                    tables["BALANCE"].append(dict(case=c,section=section,segment=j,arm=x,
                        start_ps=r["start_ps"],last_ps=r["last_ps"],KCL_max_full_uA=kcl["full"]["max_abs_uA"],
                        KCL_max_formal_uA=kcl["formal"]["max_abs_uA"],KCL_rms_formal_uA=kcl["formal"]["rms_uA"],
                        n_BJ1=u["n_BJ1"],n_BJ2=u["n_BJ2"],delta_I234_uA=seq(u["delta_I234_uA"]),
                        inductive_phi0=u["inductive_phi0"],predicted=u["predicted_phi0"],
                        measured=r["measured_phi0"],residual=u["residual_phi0"]))
        for j,r in enumerate(kcl["segments"]):
            peak=kcl["peaks"][j] if kcl["peaks"] else {}
            half=peak.get("half") or {}
            tables["SEGMENTS"].append(dict(case=c,segment=j,start_ps=r["start_ps"],last_ps=r["last_ps"],
                start_mV=kcl["boundaries"][j]["mV"],end_mV=kcl["boundaries"][j+1]["mV"],
                split_phi0=r["measured_phi0"],peak_ps=peak.get("ps",UNK),peak_mV=peak.get("mV",UNK),
                half_start_ps=half.get("start_ps",UNK),half_end_ps=half.get("end_ps",UNK),
                FWHM_ps=half.get("width_ps",UNK)))
    for k,items in tables.items():
        if items:save(out/(k+".csv"),items)
    return tables


if __name__=="__main__":
    generate(Path(sys.argv[1]))
