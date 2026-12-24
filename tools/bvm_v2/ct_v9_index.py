"""Build CT-V9 portable tables. Use registered evidence only, never a solve."""
import csv
import json
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from vault import BASE, CT_SERIES, STORE, record, fetch, need
from ct_v9 import COMMON, TERM, CASES, INDEX, ARMS, TARGET, paired, theory, NA, C1, B2, B1
from ct_v9_measure import measure, WATCH
from ct_v5_index import save,seq
from ct_v5_measure import CURRENTS,marks

COMBINED=Path("research/run-index/CT_V9_20261225")
FIELDS=("case","run_id","JJ","mechanical","platform","physical_review","delta_CB_input_ps",
        "D_peak_ps","C_peak_ps","D_width_ps","C_width_ps","overlap_ps","normalized_overlap","delta_T1_ps","B1_in_crossings_ps","D_BJ2_descending_ps","C_BJ2_descending_ps",
        "B1_carry_crossings_ps","B1_carry_area","B2_in_area","initial_B1","initial_B2",
        "final_B1","final_B2","common_phi0","KCL_max_uA","KCL_rms_uA","storage_max_phi0",
        "D_L4_initial_uA","C_L4_initial_uA","L1_initial_uA","L9_initial_uA","D_L4_min_uA","C_L4_min_uA",
        "D_BJ2_turns","C_BJ2_turns","B1_in_turns","plot_group","input_commit","raw_sha256","bridge_path")


def get(c,read):
    index,=(BASE/"active/research/run-index"/c).glob("*.json")
    ix=json.loads(index.read_bytes())
    rid=ix["run_id"]
    rec,seal=record(BASE,c,rid)
    d=read(c,rid)
    g=rec["group"]
    pub=json.loads(fetch(BASE,f"{STORE}/publications/{c}/{rid}/{g}.json"))
    need(d["case"]==c and d["run_id"]==rid and d["input_commit"]==ix["git_input_commit"])
    need(d["seal"]==seal==pub["registry_sha256"] and d["plot_group"]==g)
    need(rec["raw_sha256"]==d["raw_sha256"]==ix["raw"]["sha256"]==pub["raw_sha256"])
    need(rec["mechanical"]==d["mechanical"]=="PASS" and d["physical_review"]=="PENDING")
    need(pub["windows_ps"]=={"res.html":[0,350],"res_collision.html":[165,300],"res_junction.html":[165,300]})
    p=rec["files"]["CASE_MANIFEST.json"]
    m=json.loads(fetch(BASE,p["path"],pin=p))
    need(m["JJ"]==d["JJ"] and m["signals"]==d["signals"])
    return d,rec,m


def edges(d,rec):
    """Additional aligned observations at band entries and L4 sign changes."""
    import numpy as np
    import pandas as pd
    from bvmtools.sfq import PHI0
    from ct_measure import BANDS
    from vault import opened,identify
    coils=[f"I(L4|{x})" for x in ARMS[:2]]+["I(L1|"+TARGET+")",CURRENTS[0]]
    if d["topology"]=="CT15":coils.append(f"I(L4|{ARMS[2]})")
    net=f"V({COMMON})"
    pin=rec["files"]["raw.csv"]
    need(identify(BASE,pin["path"])==pin)
    with opened(BASE,pin["path"],pin) as (f,_):
        data=pd.read_csv(f,usecols=["time",net,*coils],float_precision="round_trip")
    ticks=np.rint(data.time.to_numpy()*1e14).astype(int)
    data=data[(ticks>=16500)&(ticks<33000)]
    t=data.time.to_numpy()
    ps=np.round(t*1e12,2)
    v=data[net].to_numpy()
    flux=np.r_[0.,np.cumsum(.5*(v[:-1]+v[1:])*np.diff(t))]/PHI0
    need(len(t)==16500 and abs(flux[-1]-d["balance"]["snapshots"][-1]["common_phi0"])<1e-9)
    u=[data[key].to_numpy()*1e6 for key in coils]
    lo,hi=BANDS[0]
    r=(hi-lo)/3
    bands=np.where(abs(u[3]-lo)<=r,"0",np.where(abs(u[3]-hi)<=r,"1","UNKNOWN"))
    marks={}
    for snap in d["balance"]["snapshots"]:
        marks[round(100*(snap["ps"]-165))]=list(snap["markers"])
    for sig,values in (("B1_L9",bands),("D_L4_negative",u[0]<0),("C_L4_negative",u[1]<0)):
        for j in np.flatnonzero(values[:-1]!=values[1:])+1:
            marks.setdefault(int(j),[]).append(f"{sig}={values[j]}")
    return [dict(case=d["case"],ps=float(ps[j]),event=seq(marks[j]),L9_band=bands[j],
                 L9_uA=u[3][j],D_L4_uA=u[0][j],C_L4_uA=u[1][j],Shift_L4_uA=u[4][j] if len(u)>4 else NA,
                 T1_L1_uA=u[2][j],common_mV=1000*v[j],direct_phi0=flux[j]) for j in sorted(marks)]


def emit(out,d,rec,m,top,tables):
    c=d["case"]
    rid=d["run_id"]
    g=d["plot_group"]
    mini=top=="CT17"
    a=d["theory"]
    main=d["formal"]
    state=d["state"]
    bal=d["balance"]
    init=state["initial"]["current_uA"]
    co=main["current_uA"]
    jj=main["junctions"]
    b=state["final"]["bands"]
    common=bal["snapshots"][-1]
    src=NA if not (a["data_ps"] and a["carry_ps"]) else a["carry_ps"][0]-a["data_ps"][0]
    row=dict(case=c,topology=top,run_id=rid,input_commit=d["input_commit"],JJ=m["JJ"],signals=m["signals"],
        initial_expected=a["s"],data_source_ps=seq(a["data_ps"]),carry_source_ps=seq(a["carry_ps"]),
        delta_source_ps=src,delta_CB_input_ps=d["overlap"]["delta_CB_input_ps"],
        overlap_ps=d["overlap"]["half_intersection_ps"],normalized_overlap=d["overlap"]["normalized_overlap"],
        delta_T1_ps=d["delta_T1_ps"],B1_in_crossings_ps=seq(marks(main,B1)),B1_in_turns=jj[B1]["turns"],
        B1_carry_crossings_ps=seq(marks(main,C1)),B1_carry_area=main["voltage_mV"]["LB_C_B1"]["area_phi0"],
        B2_in_area=NA if mini else main["voltage_mV"]["LB_T1_I_B2"]["area_phi0"],
        initial_B1=state["initial"]["bands"][0],initial_B2=state["initial"]["bands"][1],
        expected_B1=a["count_B1"],expected_B2=a["count_B2"],expected_carry=a["carry_count"],
        final_B1=b[0],final_B2=b[1],L1_initial_uA=init["I(L1|"+TARGET+")"][1],L9_initial_uA=init[CURRENTS[0]][1],
        final_B1_uA=state["final"]["current_uA"][CURRENTS[0]][1],
        final_B2_uA=NA if mini else state["final"]["current_uA"][CURRENTS[1]][1],
        KCL_max_uA=bal["KCL_all_uA"]["max_abs"],KCL_rms_uA=bal["KCL_all_uA"]["rms"],
        common_phi0=common["common_phi0"],storage_max_phi0=bal["checks"]["storage_residual_phi0"]["max_abs"],
        SUM_readout=NA,read_clear=NA,single_gate=d["single_gate"],mechanical=d["mechanical"],
        platform=d["platform"],platform_flags=seq(d["platform_flags"]),comparison_flags=seq(d["comparison_flags"]),
        late_activity=seq(d["late_voltage_activity"]),physical_review="PENDING",raw_sha256=d["raw_sha256"],
        raw_bytes=rec["files"]["raw.csv"]["size"],rows=rec["rows"],columns=rec["columns"],plot_group=g,
        html_directory=f"{CT_SERIES}/{c}/results/{rid}/{g}/",
        html_files="res.html|res_collision.html|res_junction.html",bridge_path=f"{c}/{rid}/raw.csv",reason="")
    for side,x in zip("DC",ARMS):
        peak=d["shape"][side]["main"]
        for key,value in (("_peak_ps","ps"),("_peak_mV","mV"),("_width_ps","half")):
            missing="UNKNOWN" if a["N"+side.lower()] else NA
            row[side+key]=(peak[value]["width_ps"] if key=="_width_ps" else peak[value]) if peak else missing
        q=jj["BJ2|"+x]
        row.update({side+"_L4_initial_uA":init[f"I(L4|{x})"][1],side+"_L4_min_uA":co["L4|"+x]["min"],
                    side+"_BJ2_descending_ps":seq(t for t,u,v in q["crossings"] if v<u),
                    side+"_BJ2_turns":q["turns"]})
    if mini:
        need(all(row[k]==NA for k in ("B2_in_area","initial_B2","expected_B2","final_B2","final_B2_uA")))
        for port,z in d["terms"].items():
            tables["PORTS"].append(dict(case=c,port=port,node=TERM[port],
                 bias_median_uA=z["static_uA"]["bias"][1],initial_median_uA=z["static_uA"]["initial"][1],
                 final_median_uA=z["static_uA"]["final"][1],tail_median_uA=z["static_uA"]["tail"][1],
                 min_mV=z["voltage"]["min"],max_mV=z["voltage"]["max"],
                 min_uA=z["formal_uA"]["min"],max_uA=z["formal_uA"]["max"],
                 V_phi0=z["signed_V_phi0"],R_I_phi0=z["signed_12I_phi0"],
                 ohm_max_abs_V=z["ohm_error_V"]["max_abs"],ohm_rms_V=z["ohm_error_V"]["rms"]))
    for slot in ("bias","initial","final","tail"):
        for key,unit in (("current_uA","uA"),("phase_rad","rad")):
            for sig,z in state[slot][key].items():
                tables["STATIC"].append(dict(case=c,window=slot,signal=sig,unit=unit,low=z[0],median=z[1],high=z[2]))
        for n,y in state[slot]["quiet_absmax_mV"].items():
            tables["QUIET"].append(dict(case=c,window=slot,node=n,absmax_mV=y))
    for what,z in {"KCL_all_uA":bal["KCL_all_uA"],"KCL_formal_uA":bal["KCL_formal_uA"],**bal["checks"]}.items():
        tables["RESIDUALS"].append(dict(case=c,measure=what,**z))
    for snap in bal["snapshots"]:
        tables["FLUX"].append(dict(case=c,**snap)|dict(markers=seq(snap["markers"])))
    for piece in bal["after_first"]:
        tables["AFTER_FIRST"].append(dict(case=c,**piece))
    for slot in ("preset","formal"):
        w=d[slot]
        events=[]
        for k,p in w["junctions"].items():
            v=w["voltage_mV"][k]
            tables["JUNCTIONS"].append(dict(case=c,window=slot,junction=k,
                reference_rad=p["baseline_rad"],delta_rad=p["delta_rad"],net_turns=p["turns"],
                area_phi0=v["area_phi0"],residual=p["residual"],
                forward=seq(t for t,u,z in p["crossings"] if z>u),
                reverse=seq(t for t,u,z in p["crossings"] if z<u)))
            for t,u,z in p["crossings"]:
                events.append((t,k,u,z))
        for t,k,u,z in sorted(events):
            tables["ORDER"].append(dict(case=c,window=slot,time_ps=t,junction=k,from_band=u,to_band=z,
                direction="+" if z>u else "-",key=k in WATCH))
    with (out/(c+".json")).open("x") as f:
        # Keep all candidates and FWHM brackets. Full extrema lists stay with server diagnostics.
        compact={k:{field:v for field,v in shape.items() if field in ("main","candidates")}
                 for k,shape in d["shape"].items()}
        json.dump(dict(d,shape=compact),f,allow_nan=False,separators=(",",":"))
    return row


def generate(out,read=measure,edge_reader=edges):
    out.mkdir(parents=True,exist_ok=False)
    matched=[]
    for top in ("CT15","CT16","CT17"):
        old=top=="CT15"
        cases=tuple(map(paired,CASES["CT16"])) if old else CASES[top]
        gate=None if old else json.loads((BASE/"active"/INDEX[top]/"GATE.json").read_bytes())
        path=out/top
        path.mkdir()
        tables={k:[] for k in ("INDEX","STATIC","QUIET","ORDER","JUNCTIONS","FLUX","AFTER_FIRST","PORTS","RESIDUALS","MILESTONES")}
        for i,c in enumerate(cases):
            if i>=4 and not old and not gate["release"]:
                a=theory(c)
                need(not (BASE/STORE/"attempts"/c).exists())
                tables["INDEX"].append(dict(case=c,topology=top,initial_expected=a["s"],
                    expected_B1=a["count_B1"],expected_B2=a["count_B2"],expected_carry=a["carry_count"],
                    delta_source_ps=a["delta_source_ps"],physical_review="PENDING",
                    mechanical="NOT_RUN",reason="single gate HOLD",platform="NOT_RUN"))
                continue
            d,rec,m=get(c,read)
            if not old and i<4:need(gate["cases"][c]["gate"]==d["single_gate"])
            if i==0:
                with (path/"TOPOLOGY.json").open("x") as f:
                    json.dump({k:m.get(k,NA) for k in ("JJ","signals","counts","jj_per_instance","receiver_boundaries",
                        "removed","removed_sources","added_terminals")},f,indent=2)
            tables["MILESTONES"].extend(edge_reader(d,rec))
            r=emit(path,d,rec,m,top,tables)
            if old:r["single_gate"]="HISTORICAL" if i<4 else NA
            tables["INDEX"].append(r)
        for file,items in tables.items():
            if items:save(path/(file+".csv"),items)
        for i,r in enumerate(tables["INDEX"]):
            if old:
                matched.append(dict(condition=r["case"].removeprefix("CT15_DUAL_PWL_CB_"),
                                    initial_expected=r["initial_expected"],delta_source_ps=r["delta_source_ps"]))
            need(matched[i]["initial_expected"]==r["initial_expected"] and matched[i]["delta_source_ps"]==r["delta_source_ps"])
            matched[i].update({top+"_"+key:r.get(key,NA) for key in FIELDS})
    save(out/"COMPARISON.csv",matched)
    return matched


if __name__=="__main__":
    generate(Path(sys.argv[1]))
