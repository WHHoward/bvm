"""Read-only CT-V5 engineering diagnostics. No pulse counts inferred from a single metric."""
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"scripts")]
from vault import BASE, CT_V5, record, identify, opened, need, fetch
from ct_v5 import SINGLES, JJ, STAGE, COMMON, branch
from ct_measure import CURRENTS, QUIET, BANDS, peaks
from bvmtools.sfq import PHI0
from bvmtools.phase import continuous_unwrap
from bvmtools.waveform import trapezoid_integral

B1="B_J1|XLB_T1_B1"
OUT="B_J11|XLB_T1_B1"
B2="B_J1|XLB_T1_B2"
SHIFT=["BJ1|XLB_CB_SHIFT_B1","BJ2|XLB_CB_SHIFT_B1"]
CHAIN=["LB_C_B1",*(f"LB_CARRY_B2_LINK_{j}" for j in range(1,5)),
       "LB_CARRY_MID_B2","LB_TS_CARRY_B2","LB_T1_I_B2"]
QUIET_NODES=sorted(set(QUIET+[COMMON,"LB_SHIFT_D2_B0","LB_SHIFT_D2_B1","LB_DONE_D2_B0",
                               "LB_DONE_D2_B1","LB_S_B2","LB_C_B2",*CHAIN]))


def band(values,j):
    lo,hi=BANDS[j]
    return next((b for b,z in enumerate((lo,hi)) if np.max(abs(values-z))<=(hi-lo)/3),"UNKNOWN")


def stats(v):
    return [float(v.min()),float(np.median(v)),float(v.max())]


def extrema(ps,x):
    return dict(min=float(x.min()),min_ps=float(ps[x.argmin()]),
                max=float(x.max()),max_ps=float(ps[x.argmax()]))


def activity(t,ps,mask,baseline,df):
    ts=t[mask]
    clock=ps[mask]
    volts={}
    amps={}
    phases={}
    for sig in df:
        if sig=="time":continue
        values=df[sig].to_numpy()
        x=values[mask]
        label=sig[2:-1]
        if sig[0]=="V":
            volts[label]=dict(area_phi0=trapezoid_integral(x,ts)/PHI0,
                pos_phi0=trapezoid_integral(x.clip(min=0),ts)/PHI0,
                neg_phi0=trapezoid_integral(x.clip(max=0),ts)/PHI0,
                positive=peaks(clock,x),negative=peaks(clock,-x),**extrema(clock,x*1e3))
        elif sig[0]=="I":
            amps[label]=extrema(clock,x*1e6)
        else:
            path=np.asarray(continuous_unwrap(values[baseline|mask]))
            zero=float(np.median(path[:int(baseline.sum())]))
            turns=(path[-len(x):]-zero)/(2*np.pi)
            bars=np.floor(turns+.5).astype(int)
            edges=np.flatnonzero(np.diff(bars))+1
            phases[label]=dict(baseline_rad=zero,raw_rad=[float(x[0]),float(x[-1])],
                delta_rad=float((turns[-1]-turns[0])*2*np.pi),
                turns=float(turns[-1]-turns[0]),
                crossings=[[float(clock[j]),int(bars[j-1]),int(bars[j])] for j in edges],
                pos_travel=float(np.diff(turns).clip(min=0).sum()),
                neg_travel=float(np.diff(turns).clip(max=0).sum()))
    for name,r in phases.items():
        r["residual"]=r["turns"]-volts[name]["area_phi0"]
    return dict(voltage_mV=volts,current_uA=amps,junctions=phases)


def qualify(window,k,n):
    r=window["junctions"][k]
    v=window["voltage_mV"][k]
    return (abs(r["turns"]-n)<=.20 and abs(v["area_phi0"]-n)<=.20 and abs(r["residual"])<=.03
            and len(r["crossings"])==n and all(b-a==1 for t,a,b in r["crossings"])
            and (not n or v["max"]>0))


def marks(window,k):
    return [x[0] for x in window["junctions"][k]["crossings"]]


def measure(case,rid):
    need(case in CT_V5)
    rec,seal=record(BASE,case,rid)
    need(rec["mechanical"]=="PASS" and rec["physical_review"]=="PENDING")
    p=rec["files"]["CASE_MANIFEST.json"]
    m=json.loads(fetch(BASE,p["path"],pin=p))
    top=m["topology"]
    a=m["theory"]
    single=case in SINGLES[top]
    raw=rec["files"]["raw.csv"]
    need(identify(BASE,raw["path"])==raw)
    with opened(BASE,raw["path"],raw) as (f,_):
        df=pd.read_csv(f,float_precision="round_trip")
    need(df.shape==(rec["rows"],m["columns"]) and m["JJ"]==JJ[top])
    t=df.time.to_numpy()
    ps=(t*1e12).round(8)
    use=lambda lo,hi:(ps>=lo)&(ps<hi)
    def static(mask):
        currents={k:stats(df[k].to_numpy()[mask]*1e6) for k in df if k.startswith("I(")}
        currents_bands=[band(df[k].to_numpy()[mask]*1e6,j) for j,k in enumerate(CURRENTS)]
        phases={k:stats(df[k].to_numpy()[mask]) for k in df if k.startswith("P(")}
        quiet={k:float(abs(df[f"V({k})"].to_numpy()[mask]).max()*1e3) for k in QUIET_NODES}
        return dict(current_uA=currents,phase_rad=phases,quiet_absmax_mV=quiet,bands=currents_bands)
    states={k:static(use(lo,hi)) for k,lo,hi in
            (("bias",50,75),("initial",150,165),("final",300,340),("tail",340,350))}
    inputs=[]
    results=[]
    def check(lst,ok,label):
        if not ok:lst.append(label)
    for w,b in (("bias",0),("initial",a["s"])):
        check(inputs,states[w]["bands"]==[b,0,0,0,0,0],w+"_bands")
        check(inputs,max(states[w]["quiet_absmax_mV"].values())<.30,w+"_quiet")
    prep=activity(t,ps,use(75,150),use(50,75),df)
    main=activity(t,ps,use(165,330),use(150,165),df)
    times={}
    last=[]
    src={}
    for side in ("D" if top=="CT11" else "DC"):
        stages,coil=branch(side,top)
        sources=a["data_ps" if side=="D" else "carry_ps"]
        for w,slot,expected in ((prep,"preset",a["preset_ps"] if side=="D" else []),(main,"test",sources)):
            v=w["voltage_mV"]
            n=len(expected)
            tag=slot+"_"+side
            src[tag]=v["CT_"+side]["positive"]
            check(inputs,src[tag]==[[q+1,1.2] for q in expected],tag+"_PWL")
            activity_times=[marks(w,k) for k in stages]
            times[tag]=dict(zip(stages,activity_times))
            for k in stages:
                check(inputs,qualify(w,k,n),tag+"_stage_"+k)
            if n and all(len(x)==n for x in activity_times):
                for j,q in enumerate(expected):
                    seq=[q]+[arr[j] for arr in activity_times]+[q+60]
                    check(inputs,all(b>a for a,b in zip(seq,seq[1:])),tag+"_order")
            # The output current is an independent branch observable even for tied outputs.
            times[tag]["coil"]=coil
            times[tag]["coil_uA"]=w["current_uA"][coil]
        if sources:last.extend(marks(main,stages[-1]))
    # Owner clarification: the output-side Shift BJ2 is evidence only.
    shift={}
    for slot,w in (("preset",prep),("test",main)):
        v=w["voltage_mV"]
        node=v["LB_SHIFT_MID_B1"]
        shift[slot]=dict(source_quiet=max(abs(v["LB_CTRL_SHIFT_RAW"][k]) for k in ("min","max"))<.30,
                         input_quiet=not (node["positive"] or node["negative"]) and abs(node["area_phi0"])<=.20,
                         BJ1_quiet=qualify(w,SHIFT[0],0),BJ2_observed_turns=w["junctions"][SHIFT[1]]["turns"])
        for key in ("source_quiet","input_quiet","BJ1_quiet"):
            check(inputs,shift[slot][key],slot+"_shift_"+key)
    if a["s"]:
        check(inputs,qualify(prep,B1,1),"preset_B1")
    n=a["Nd"]+a["Nc"]
    carry=a["carry_count"]
    check(results,states["final"]["bands"][:2]==[a["count_B1"],a["count_B2"]],"final_B1_B2")
    check(results,states["final"]["bands"][2:]==[0]*4,"downstream_quiet_bands")
    check(results,qualify(main,B1,n),"B1_input_evidence")
    for k in (OUT,"BJ1|XLB_SJTL_CARRY_B2",B2):
        check(results,qualify(main,k,carry),"carry_JJ_"+k)
    for k in CHAIN:
        check(results,abs(main["voltage_mV"][k]["area_phi0"]-carry)<=.20,"carry_area_"+k)
    if carry:
        path=[marks(main,k) for k in (B1,OUT,"BJ1|XLB_SJTL_CARRY_B2",B2)]
        check(results,all(path) and path[0][0]<path[1][0]<path[2][0]<path[3][0],"carry_order")
    late=sorted(k for k in df if k.startswith("V(") and "BIAS" not in k and
                abs(df[k].to_numpy()[use(300,350)]).max()>=.00030)
    if late or states["tail"]["bands"]!=states["final"]["bands"]:
        results.append("late_activity_review")
    if single and not inputs and len(last)==1 and marks(main,B1):
        check(results,marks(main,B1)[0]>last[0],"input_order")
    final_interval="N/A" if single else "UNKNOWN"
    last_checks=[]
    for side in ("D" if top=="CT11" else "DC"):
        keys,_=branch(side,top)
        want=a["Nd" if side=="D" else "Nc"]
        last_checks.append(qualify(main,keys[-1],want))
    if not single and len(last)==2 and all(last_checks):
        final_interval=round(last[1]-last[0],2)
    receiver_interval="N/A" if single else "UNKNOWN"
    r=marks(main,B1)
    if not single and qualify(main,B1,2):
        receiver_interval=round(r[1]-r[0],2)
    gate="N/A"
    if single:
        gate="PASS" if not inputs+results else "HOLD"
    return dict(case=case,topology=top,run_id=rid,seal=seal,raw_sha256=raw["sha256"],
        input_commit=rec["execution_head"],JJ=m["JJ"],signals=m["signals"],theory=a,
        mechanical=rec["mechanical"],plot_group=rec["group"],physical_review="PENDING",
        platform="REVIEW" if inputs else "CONSISTENT",platform_flags=inputs,
        single_gate=gate,comparison_flags=results,late_voltage_activity=late,
        shift_screen=shift,state=states,source_peaks=src,branch_activity=times,last_stage_markers_ps=last,
        delta_last_stage_ps=final_interval,T1_B_J1_markers_ps=r,delta_T1_ps=receiver_interval,
        preset=prep,formal=main,sum_readout="N/A",after_read="N/A")


if __name__=="__main__":
    print(json.dumps(measure(*sys.argv[1:]),ensure_ascii=False,allow_nan=False))
