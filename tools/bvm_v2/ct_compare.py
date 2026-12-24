"""Read-only CT07 matched timing gate and CT08 native diagnostics."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"scripts")]
from vault import BASE, CT07, CT08, record, need, opened, identify
from ct_short import reference
from ct_measure import measure, peaks, launch_nodes, CURRENTS, BANDS, QUIET
from ct_v1 import DATA, CARRY, TARGET, ARMS
from bvmtools.phase import continuous_unwrap
from bvmtools.waveform import trapezoid_integral
from bvmtools.sfq import PHI0

KEY=[f"B_J{k}|{TARGET}" for k in (1,11)]+[f"BJ{k}|{x}" for x in ARMS[:2] for k in (1,2)]
STAGES=[k for x in "DC" for k in launch_nodes(x)[1]]
NODES=list(dict.fromkeys([DATA,CARRY,"LB_T1_I_B1","LB_C_B1",
       *(f"LB_CARRY_B2_LINK_{k}" for k in range(1,5)),"LB_CARRY_MID_B2",
       "LB_TS_CARRY_B2","LB_T1_I_B2",*QUIET,
       *(k for x in "DC" for k in launch_nodes(x)[0])]))
VOLT=[f"V({k})" for k in NODES+KEY+STAGES]
AMPS=CURRENTS+[f"I(L4|{x})" for x in ARMS]+[f"I(L1|{TARGET})"]
PHASE=[f"P({k})" for k in KEY+STAGES]


def native(case,rid,shift):
    rec,_=record(BASE,case,rid)
    p=rec["files"]["raw.csv"]
    need(identify(BASE,p["path"])==p)
    with opened(BASE,p["path"],p) as (f,_):
        df=pd.read_csv(f,usecols=["time",*VOLT,*AMPS,*PHASE],float_precision="round_trip")
    ticks=np.rint(df.time.to_numpy()*1e14).astype(int)-shift*100
    at=(ticks>=15000)&(ticks<34000)
    need(np.array_equal(ticks[at],np.arange(15000,34000)),"ALIGN_GRID")
    x=df.loc[at]
    sec=x.time.to_numpy()
    t=ticks[at]/100
    vals={k:x[k].to_numpy()*(1e6 if k in AMPS else 1e3) for k in AMPS+VOLT}
    state={}
    for k,(lo,hi) in zip(CURRENTS,BANDS):
        a=vals[k][:1500]
        state[k]=[float(a.min()),float(np.median(a)),float(a.max())]
    quiet={k:float(abs(vals[f"V({k})"][:1500]).max()) for k in QUIET}
    end={}
    for k in CURRENTS[:2]:
        a=vals[k][15000:]
        b=df[k].to_numpy()[(ticks>=40000)&(ticks<46000)]*1e6 if shift else a
        end[k]=dict(aligned_uA=[float(a.min()),float(np.median(a)),float(a.max())],
                    native_uA=[float(b.min()),float(np.median(b)),float(b.max())])
    integral=(t>=165)&(t<330)
    pairs={}
    sequence=[]
    for k in KEY+STAGES:
        name=f"P({k})"
        phase=np.array(continuous_unwrap(x[name].to_numpy()))
        zero=float(np.median(phase[:1500]))
        rel=(phase-zero)/(2*np.pi)
        vals[name]=rel
        a=rel[integral]
        area=trapezoid_integral(x[f"V({k})"].to_numpy()[integral],sec[integral])/PHI0
        bands=np.floor(rel+.5).astype(int)
        changes=np.flatnonzero(np.diff(bands))+1
        crossings=[[float(t[j]+shift),int(bands[j-1]),int(bands[j])] for j in changes]
        if k in KEY:
            sequence.extend([round(time-shift,2),k,u,v] for time,u,v in crossings)
        pairs[k]=dict(baseline_rad=zero,relative_end_turns=float(a[-1]),
                      net_turns=float(a[-1]-a[0]),area_phi0=area,
                      residual=float(a[-1]-a[0]-area),crossings=crossings)
    trace={}
    for k in VOLT:
        x1=vals[k][integral]/1e3
        trace[k]=dict(net_phi0=trapezoid_integral(x1,sec[integral])/PHI0,
                      positive_ps_mV=peaks(t+shift,vals[k]/1e3),
                      negative_ps_abs_mV=peaks(t+shift,-vals[k]/1e3))
    return vals,dict(raw_sha256=rec["raw_sha256"],offset_ps=shift,initial_uA=state,quiet_absmax_mV=quiet,
                     final=end,junctions=pairs,order_aligned=sorted(sequence),voltage=trace)


def diagnostics(case,rid):
    need(case in CT07+CT08)
    d=measure(case,rid)
    d.update(sum_readout="N/A",read_clear="N/A")
    if d["flags"] or len(d["data_peaks_ps"])!=1 or len(d["carry_peaks_ps"])!=1:
        d["measured_interval_ps"]="UNKNOWN"
    values,new=native(case,rid,0)
    d["native"]=new
    if case in CT08:
        return d
    r,_=reference(case)
    oldcase,oldrid=r["case"],r["run_id"]
    base=measure(oldcase,oldrid)
    previous,old=native(oldcase,oldrid,320)
    checks={}
    def check(label,test):
        checks[label]=bool(test)
    check("mechanical",d["mechanical"]==base["mechanical"]=="PASS")
    check("platform",d["screen"]==base["screen"]=="CONSISTENT")
    for j,(k,(lo,hi)) in enumerate(zip(CURRENTS,BANDS)):
        expected=hi if j==0 and d["theory"]["s"] else lo
        check("initial "+k,all(np.max(abs(frame[k][:1500]-expected))<=(hi-lo)/3
                               for frame in (previous,values)))
    check("quiet",max([*new["quiet_absmax_mV"].values(),*old["quiet_absmax_mV"].values()])<.30)
    diffs={}
    for k in values:
        cur=values[k]
        prior=previous[k]
        difference=cur-prior
        j=abs(difference).argmax()
        rms=float(np.sqrt(np.mean(difference**2)))
        floor={"V":.30,"I":100.,"P":1.}[k[0]]
        ratio=float(rms/max(floor,float(np.ptp(prior))))
        diffs[k]=dict(max_abs=float(abs(difference[j])),at_short_ps=round(150+int(j)/100,2),
                      rms=rms,relative_rms=ratio,unit={"I":"uA","V":"mV","P":"turn"}[k[0]])
        check("shape "+k,ratio<=.05)
    delta={}
    for key in ("data_peaks_ps","carry_peaks_ps"):
        a,b=d[key],base[key]
        err=round(a[0]-b[0]+320,6) if len(a)==len(b)==1 else None
        delta[key]=err
        check("time "+key,err is not None and abs(err)<=.10)
    for k in KEY+STAGES:
        curr,ref=new["junctions"][k],old["junctions"][k]
        delta[k]=curr["net_turns"]-ref["net_turns"]
        check("turns "+k,abs(delta[k])<=.02 and
              abs(curr["relative_end_turns"]-ref["relative_end_turns"])<=.02)
        check("area "+k,max(abs(curr["residual"]),abs(ref["residual"]))<=.03)
        check("bands "+k,[x[1:] for x in curr["crossings"]]==[x[1:] for x in ref["crossings"]])
    # Compare crossing directions, labels, and the grouping of exact time ties.
    def order(x):
        groups={}
        for t,k,u,v in x["order_aligned"]:
            groups.setdefault(t,[]).append([k,u,v])
        return list(groups.values())
    check("crossing order",order(new)==order(old))
    for k in VOLT:
        for axis in ("positive_ps_mV","negative_ps_abs_mV"):
            check(axis+" "+k,len(new["voltage"][k][axis])==len(old["voltage"][k][axis]))
    for k in CURRENTS[:2]:
        lo,hi=BANDS[0]
        def band(triple):
            return next((j for j,c in enumerate((lo,hi)) if max(abs(z-c) for z in triple)<=(hi-lo)/3),None)
        current=new["final"][k]["aligned_uA"]
        ref=old["final"][k]["native_uA"]
        aligned=old["final"][k]["aligned_uA"]
        check("state "+k,band(current) is not None and band(current)==band(ref)==band(aligned))
        err=float(abs(values[k][15000:]-previous[k][15000:]).max())
        delta[k]=dict(median_uA=current[1]-ref[1],max_aligned_uA=err,span_uA=current[2]-current[0])
        check("stable "+k,err<=1 and max(abs(z-ref[1]) for z in current)<=1 and current[2]-current[0]<=1)
    d.update(history=dict(case=oldcase,run_id=oldrid,input_commit=r["input_commit"],raw_sha256=r["raw_sha256"],
                          native=old,screen=base["screen"],launch=base["launch"],initial_uA=base["initial_uA"],
                          data_peaks_ps=base["data_peaks_ps"],carry_peaks_ps=base["carry_peaks_ps"],
                          measured_interval_ps=base["measured_interval_ps"]),
             differences=diffs,delta=delta,checks=checks,failed=[k for k,v in checks.items() if not v],
             engineering_equivalent=all(checks.values()))
    return d


if __name__=="__main__":
    print(json.dumps(diagnostics(*sys.argv[1:]),indent=2,allow_nan=False))
