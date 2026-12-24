"""Immutable CT13/14 native-grid evidence. Quantities are observations, not pulse verdicts."""
import json
import sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"scripts")]
from vault import CT13,CT14,need
from ct_v7 import STAGES,DRIVE,CHAIN,TAIL,CB,C1,C2,B2,OUTPUT,breakpoints,theory
from ct_v6_measure import registered,static
from ct_v5_measure import activity,qualify,CURRENTS
from bvmtools.phase import continuous_unwrap
from bvmtools.sfq import PHI0
from bvmtools.waveform import trapezoid_integral

JJS=[*STAGES,C1,*("BJ1|"+x for x in CHAIN),"BJ1|"+CB,"BJ2|"+CB,B2,C2,"BJ1|"+TAIL]
LINKS=["LB_C_B1",*(f"LB_CARRY_B2_LINK_{j}" for j in range(1,5)),
       "LB_CARRY_MID_B2","LB_TS_CARRY_B2","LB_T1_I_B2","LB_C_B2",OUTPUT]


def delays(times):
    if len(times)<2:
        return dict(intervals="UNKNOWN",minimum="UNKNOWN",maximum="UNKNOWN",mean="UNKNOWN")
    seq=np.round(np.diff(times),2)
    return dict(intervals=seq.tolist(),minimum=float(min(seq)),maximum=float(max(seq)),mean=float(seq.mean()))


def source(a,t,ps,wave):
    launches=a["data_ps"]
    all_times=a["preset_ps"]+launches
    expected=np.zeros(len(t))
    for q in all_times:
        x=ps-q
        expected+=1.033916924e-3*np.where((x>=0)&(x<=3),np.minimum(1,np.minimum(x,3-x)),0.)
    err=float(np.max(np.abs(wave-expected)))
    def area(mask):
        return trapezoid_integral(wave[mask],t[mask])/PHI0
    samples=[]
    for fs,y in breakpoints(all_times):
        if fs==350000:continue
        k,=np.flatnonzero(ps==fs/1000)
        samples.append([fs,float(y),float(wave[k]*1e3)])
    main=(ps>=165)&(ps<330)
    total=area(main)
    preset=area((ps>=75)&(ps<150))
    single=[]
    if a["source_type"]=="SEPARATED_SOURCE":
        single=[area((ps>=q)&(ps<=q+3)) for q in launches]
    ok=(err<=1e-9 and abs(total-a["N"])<=1e-5*a["N"] and abs(preset-a["s"])<=1e-5 and
        all(abs(x-1)<=1e-5 for x in single))
    return dict(screen="PASS" if ok else "REVIEW",breakpoints_fs_expected_measured_mV=samples,
                max_error_V=err,max_formal_mV=float(wave[main].max()*1e3),actual_formal_phi0=total,
                actual_formal_Wb=total*PHI0,preset_phi0=preset,separate_areas_phi0=single or "N/A",
                total_including_preset_phi0=area(np.ones(len(ps),dtype=bool)))


def band_trace(v,t,j):
    from ct_measure import BANDS
    lo,hi=BANDS[j]
    radius=(hi-lo)/3
    values=np.where(abs(v-lo)<=radius,0,np.where(abs(v-hi)<=radius,1,-1))
    indices=np.flatnonzero(np.r_[True,values[1:]!=values[:-1]])
    return [[float(t[i]),int(values[i]) if values[i]>=0 else "UNKNOWN"] for i in indices]


def measure(case,rid):
    need(case in CT13+CT14)
    rec,seal,m,df=registered(case,rid)
    a=theory(case)
    need(m["JJ"]==121 and m["signals"]==250 and a==m["theory"])
    t=df.time.to_numpy()
    ps=np.round(t*1e12,8)
    use=lambda l,h:(ps>=l)&(ps<h)
    windows={"bias":(50,75),"initial":(150,165),"final":(300,340),"tail":(340,350)}
    states={k:static(df,use(*w)) for k,w in windows.items()}
    src=source(a,t,ps,df[DRIVE].to_numpy())
    flags=[]
    if src["screen"]!="PASS":flags.append("SOURCE")
    for w,s in (("bias",0),("initial",a["s"])):
        if states[w]["bands"]!=[s,0,0,0,0,0]:flags.append(w+"_bands")
        if max(states[w]["quiet_absmax_mV"].values())>=.30:flags.append(w+"_quiet")
    prep=activity(t,ps,use(75,150),use(50,75),df)
    main=activity(t,ps,use(165,330),use(150,165),df)
    for k in STAGES:
        if not qualify(prep,k,a["s"]):flags.append("PRESET_"+k)
    stages={}
    observed=[]
    # Assign by key, never by the number of theoretical input components.
    for k in JJS:
        p=main["junctions"][k]
        v=main["voltage_mV"][k]
        events=p["crossings"]
        pos=[x[0] for x in events if x[2]>x[1]]
        neg=[x[0] for x in events if x[2]<x[1]]
        phase=np.asarray(continuous_unwrap(df["P("+k+")"].to_numpy()[use(150,330)]))
        relative=(phase[-1]-p["baseline_rad"])/(2*np.pi)
        p["end_from_initial_turns"]=float(relative)
        reliable=(not neg and qualify(main,k,len(pos)) and
                  all(abs(when-peak[0])<=2.0 for when,peak in zip(pos,v["positive"])) and
                  len(pos)==len(v["positive"]))
        # Retain raw candidate intervals even if a one-to-one pairing is not supported.
        timing=dict(forward_ps=pos,reverse_ps=neg,forward_count=len(pos),reverse_count=len(neg),
                    candidates=delays(pos),paired=delays(pos if reliable else []),
                    pairing="UNAMBIGUOUS" if reliable and len(pos)>1 else "UNKNOWN")
        if k in STAGES and a["source_type"]=="SEPARATED_SOURCE" and reliable and len(pos)==a["N"]:
            difference=np.round(np.array(pos)-a["data_ps"],2)
            if min(difference)>0:
                timing["ordered_offsets_from_launch_ps"]=difference.tolist()
        stages[k]=timing
        expected=(a["N"] if k in STAGES else a["carry_B2"] if k in (C2,"BJ1|"+TAIL) else a["carry_B1"])
        # CB.BJ2 is not a forward transport counter.
        if k!="BJ2|"+CB and not qualify(main,k,expected):
            observed.append("check_"+k)
    for k in LINKS:
        expected=a["carry_B2"] if k in ("LB_C_B2",OUTPUT) else a["carry_B1"]
        if abs(main["voltage_mV"][k]["area_phi0"]-expected)>.20:
            observed.append("check_"+k)
    for j in range(2):
        current=df[CURRENTS[j]].to_numpy()*1e6
        mask=use(165,350)
        states["B"+str(j+1)+"_trace"]=band_trace(current[mask],ps[mask],j)
    late=[k for k in df if k.startswith("V(") and "BIAS" not in k and
          np.max(np.abs(df[k].to_numpy()[use(300,350)]))>=.00030]
    final=states["final"]["bands"][:2]
    stable=not late and "UNKNOWN" not in final and final==states["tail"]["bands"][:2]
    if not stable:observed.append("check_recovery")
    if final!=[a["count_B1"],a["count_B2"]]:observed.append("check_terminal_bands")
    return dict(case=case,run_id=rid,seal=seal,raw_sha256=rec["raw_sha256"],input_commit=rec["execution_head"],
                JJ=m["JJ"],signals=m["signals"],theory=a,mechanical=rec["mechanical"],plot_group=rec["group"],
                physical_review="PENDING",source=src,platform="REVIEW" if flags else "CONSISTENT",
                platform_flags=flags,comparison_flags=observed,state=states,late_voltage_activity=late,
                terminal_bands=final if stable else ["UNKNOWN","UNKNOWN"],sum_readout="N/A",after_read="N/A",
                stage_timing=stages,preset=prep,formal=main)


if __name__=="__main__":
    print(json.dumps(measure(*sys.argv[1:]),allow_nan=False))
