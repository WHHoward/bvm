"""CT12 engineering evidence only. No solver and no timing or bias search."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"scripts")]
from vault import BASE, CT_V6, record, identify, opened, need, fetch
from ct_v6 import STAGES, DRIVE, NA, PARENTS, theory
from ct_v5_measure import activity, qualify, marks, stats, band, QUIET_NODES, B1, B2, OUT, CHAIN, SHIFT
from ct_measure import CURRENTS
from bvmtools.sfq import PHI0
from bvmtools.waveform import trapezoid_integral


def registered(case,rid):
    rec,seal=record(BASE,case,rid)
    need(rec["mechanical"]=="PASS" and rec["physical_review"]=="PENDING")
    p=rec["files"]["CASE_MANIFEST.json"]
    m=json.loads(fetch(BASE,p["path"],pin=p))
    raw=rec["files"]["raw.csv"]
    need(identify(BASE,raw["path"])==raw)
    with opened(BASE,raw["path"],raw) as (f,_):
        df=pd.read_csv(f,float_precision="round_trip")
    need(df.shape==(rec["rows"],m["columns"]))
    return rec,seal,m,df


def static(df,mask):
    return dict(current_uA={k:stats(df[k].to_numpy()[mask]*1e6) for k in df if k.startswith("I(")},
                phase_rad={k:stats(df[k].to_numpy()[mask]) for k in df if k.startswith("P(")},
                quiet_absmax_mV={k:float(abs(df[f"V({k})"].to_numpy()[mask]).max()*1e3)
                    for k in [*QUIET_NODES,"CT_D_DRV","CT_D_LINK"]},
                bands=[band(df[k].to_numpy()[mask]*1e6,j) for j,k in enumerate(CURRENTS)])


def static_reference(s):
    case,rid=PARENTS[s]
    rec,_,m,df=registered(case,rid)
    t=(df.time.to_numpy()*1e12).round(8)
    need(m["JJ"]==124)
    return dict(case=case,run_id=rid,raw_sha256=rec["raw_sha256"],
                bias=static(df,(t>=50)&(t<75)),initial=static(df,(t>=150)&(t<165)))


def measure(case,rid):
    need(case in CT_V6)
    rec,seal,m,df=registered(case,rid)
    a=theory(case)
    need(m["theory"]==a and m["JJ"]==121)
    t=df.time.to_numpy()
    ps=(t*1e12).round(8)
    use=lambda lo,hi:(ps>=lo)&(ps<hi)
    states={w:static(df,use(l,h)) for w,l,h in
            (("bias",50,75),("initial",150,165),("final",300,340),("tail",340,350))}
    inputs=[]
    comparison=[]
    def check(lst,ok,label):
        if not ok:lst.append(label)
    for k,b in (("bias",0),("initial",a["s"])):
        check(inputs,states[k]["bands"]==[b,0,0,0,0,0],k+"_bands")
        check(inputs,max(states[k]["quiet_absmax_mV"].values())<.30,k+"_quiet")
    prep=activity(t,ps,use(75,150),use(50,75),df)
    main=activity(t,ps,use(165,330),use(150,165),df)
    areas={}
    timing={}
    for tag,w,times in (("preset",prep,a["preset_ps"]),("test",main,a["data_ps"])):
        n=len(times)
        v=w["voltage_mV"]
        source=v["CT_D_DRV"]
        areas[tag]=[]
        for q in times:
            window=use(q,q+3.01)
            need(window.sum()==301 and ps[window][-1]==q+3)
            area=trapezoid_integral(df[DRIVE].to_numpy()[window],t[window])
            areas[tag].append(dict(trigger_ps=q,area_Wb=area,area_phi0=area/PHI0))
            check(inputs,abs(area/PHI0-1)<=1e-5,tag+"_pulse_area")
        check(inputs,abs(source["area_phi0"]-n)<=2e-5 and
              [p[0] for p in source["positive"]]==[q+1 for q in times],tag+"_PWL")
        check(inputs,abs(v["LB_CTRL_SHIFT_RAW"]["max"])<.30 and
              abs(v["LB_CTRL_SHIFT_RAW"]["min"])<.30 and not v["LB_SHIFT_MID_B1"]["positive"] and
              not v["LB_SHIFT_MID_B1"]["negative"] and abs(v["LB_SHIFT_MID_B1"]["area_phi0"])<=.20
              and qualify(w,SHIFT[0],0),tag+"_shift")
        timing[tag]={}
        for j,k in enumerate(STAGES):
            r=marks(w,k)
            ok=qualify(w,k,n)
            check(comparison if j==3 and tag=="test" else inputs,ok,tag+"_stage_"+k)
            interval=NA if n<2 else round(r[1]-r[0],2) if ok and r[1]>r[0] else "UNKNOWN"
            timing[tag][k]=dict(times_ps=r,delta_ps=interval,consistent=ok)
        if n and all(timing[tag][k]["consistent"] for k in STAGES[:3]):
            for j,q in enumerate(times):
                x,y,z=[timing[tag][k]["times_ps"][j] for k in STAGES[:3]]
                check(inputs,q<x<y<z<q+60,tag+"_JTL_order")
                if timing[tag][B1]["consistent"]:
                    check(comparison,z<timing[tag][B1]["times_ps"][j],tag+"_B1_order")
        if tag=="preset":
            for k in (OUT,"BJ1|XLB_SJTL_CARRY_B2",B2):
                check(inputs,qualify(w,k,0),"unexpected_preset_carry_"+k)
    carry=a["carry_count"]
    check(comparison,states["final"]["bands"]==[a["count_B1"],a["count_B2"],0,0,0,0],"final_bands")
    for k in (OUT,"BJ1|XLB_SJTL_CARRY_B2",B2):
        check(comparison,qualify(main,k,carry),"carry_JJ_"+k)
    for k in CHAIN:
        check(comparison,abs(main["voltage_mV"][k]["area_phi0"]-carry)<=.20,"carry_area_"+k)
    if carry:
        path=[marks(main,k) for k in (B1,OUT,"BJ1|XLB_SJTL_CARRY_B2",B2)]
        check(comparison,all(path) and path[0][0]<path[1][0]<path[2][0]<path[3][0],"carry_order")
    late=sorted(k for k in df if k.startswith("V(") and "BIAS" not in k and
                abs(df[k].to_numpy()[use(300,350)]).max()>=.00030)
    check(comparison,not late and states["tail"]["bands"]==states["final"]["bands"],"late_activity")
    gate=NA if a["N"]!=1 else "HOLD" if inputs+comparison else "PASS"
    return dict(case=case,run_id=rid,seal=seal,raw_sha256=rec["raw_sha256"],input_commit=rec["execution_head"],
            JJ=m["JJ"],signals=m["signals"],theory=a,mechanical=rec["mechanical"],plot_group=rec["group"],
            physical_review="PENDING",platform="REVIEW" if inputs else "CONSISTENT",platform_flags=inputs,
            single_gate=gate,comparison_flags=comparison,late_voltage_activity=late,state=states,
            areas=areas,stage_timing=timing,preset=prep,formal=main,sum_readout=NA,after_read=NA)


if __name__=="__main__":
    print(json.dumps(measure(*sys.argv[1:]),allow_nan=False))
