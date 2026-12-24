"""CT-V1 platform qualification only. Read immutable V2 evidence; no solver."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"scripts")]
from vault import BASE, CT, CT07, CT08, fetch, identify, need, opened, record
from ct_v1 import DATA, CARRY, TARGET
from bvmtools.sfq import PHI0
from bvmtools.phase import continuous_unwrap
from bvmtools.waveform import trapezoid_integral

PATHS={"D":(DATA,"XLB_SJTL_3_C1"),"C":(CARRY,"XLB_TS_CARRY_B1_S1")}
QUIET=["LB_SHIFT_MID_B1","LB_READ_B1","LB_READ_B2","LB_C_B1","LB_S_B1",
       "LB_Q_SHIFT_B0","LB_T1_I_B2","LB_A_D2_B1","LB_CTRL_READ_RAW","LB_CTRL_SHIFT_RAW",
       "LB_CTRL_DONE_RAW","LB_CTRL_SAMPLE_RAW"]
CURRENTS=[f"I(L9|{TARGET})","I(L9|XLB_T1_B2)","I(L7|XLB_D2_B0)","I(L7|XLB_D2_B1)",
          "I(L3|XLB_RESULT_B0)","I(L3|XLB_RESULT_B1)"]
BANDS=[(20.274,191.4931)]*2+[(119.7835,423.5666)]*2+[(25.5903,201.6009)]*2


def launch_nodes(x):
    end,last=PATHS[x]
    return [f"CT_{x}_DRV",f"CT_{x}_LINK",end],[f"B03|XCT_DC_{x}",f"B01|XCT_JTL_{x}",
                                              f"B02|XCT_JTL_{x}",f"BJ1|{last}"]


def peaks(ps,v):
    # Navigation markers, NOT SFQ counts. Keep all excursions, no holdoff.
    edge=np.diff(np.r_[False,v>=.00030,False].astype(int))
    return [[float(ps[j]),float(v[j]*1e3)] for a,b in zip(np.flatnonzero(edge==1),np.flatnonzero(edge==-1))
            for j in [a+np.argmax(v[a:b])]]


def measure(case,rid):
    need(case in CT)
    short=case in CT07+CT08
    reg,seal=record(BASE,case,rid)
    need(reg["mechanical"]=="PASS" and reg["physical_review"]=="PENDING")
    manifest=reg["files"]["CASE_MANIFEST.json"]
    m=json.loads(fetch(BASE,manifest["path"],pin=manifest))
    a=m["theory"]
    keys={"time",*CURRENTS,*(f"V({n})" for n in QUIET)}
    for x in PATHS:
        nodes,jjs=launch_nodes(x)
        keys.add(f"V(CT_{x})")
        keys.update(f"V({n})" for n in nodes+jjs)
        keys.update(f"P({n})" for n in jjs)
    raw=reg["files"]["raw.csv"]
    need(identify(BASE,raw["path"])==raw)
    with opened(BASE,raw["path"],raw) as (f,_):
        df=pd.read_csv(f,usecols=list(keys),float_precision="round_trip")
    need(len(df)==reg["rows"] and set(df)==keys)
    t=df.time.to_numpy()
    ps=np.round(t*1e12,8)
    idx=lambda lo,hi:(ps>=lo)&(ps<hi)
    reasons=[]
    def check(ok,label):
        if not ok:
            reasons.append(label)
    initial=(150,165) if short else (400,460)
    state={}
    for k,(key,(low,high)) in enumerate(zip(CURRENTS,BANDS)):
        ua=df[key].to_numpy()[idx(*initial)]*1e6
        expected=high if k==0 and a["s"] else low
        state[key]=[float(ua.min()),float(np.median(ua)),float(ua.max())]
        check(abs(ua-expected).max()<=(high-low)/3,"INITIAL "+key)
    quiet={}
    for n in QUIET:
        quiet[n]=float(abs(df[f"V({n})"].to_numpy()[idx(*initial)]).max()*1e3)
        check(quiet[n]<.30,"QUIET "+n)
    if short:
        for key,(low,high) in zip(CURRENTS,BANDS):
            ua=df[key].to_numpy()[idx(50,75)]*1e6
            check(abs(ua-low).max()<=(high-low)/3,"BIAS "+key)
        for n in QUIET:
            check(abs(df[f"V({n})"].to_numpy()[idx(50,75)]).max()*1e3<.30,"BIAS "+n)
    evidence={}
    for x in PATHS:
        nodes,jjs=launch_nodes(x)
        main=a["data_ps" if x=="D" else "carry_ps"]
        prep,formal=((75,150),(165,330)) if short else ((180,400),(460,650))
        for slot,lo,hi,triggers in (("preset",*prep,a["preset_ps"] if x=="D" else []),
                                   ("test",*formal,main)):
            label=x+"_"+slot
            mask=idx(lo,hi)
            ts=t[mask]
            clock=ps[mask]
            n=len(triggers)
            src=df[f"V(CT_{x})"].to_numpy()[mask]
            source_peaks=peaks(clock,src)
            table={}
            timings=[]
            for name in nodes+jjs:
                v=df[f"V({name})"].to_numpy()[mask]
                area=trapezoid_integral(v,ts)/PHI0
                r=table[name]=dict(area_phi0=area)
                check(abs(area-n)<=.20,label+" AREA "+name)
                if name in nodes:
                    r["markers_ps_mV"]=peaks(clock,v)
                    timings.append([z[0] for z in r["markers_ps_mV"]])
                else:
                    phase=np.array(continuous_unwrap(df[f"P({name})"].to_numpy()[mask]))
                    turns=(phase-phase[0])/(2*np.pi)
                    bands=np.floor(turns+.5).astype(int)
                    crossings=np.flatnonzero(np.diff(bands))+1
                    r.update(delta_rad=float(phase[-1]-phase[0]),net_turns=float(turns[-1]),
                             residual=float(turns[-1]-area),crossings_ps=[float(clock[j]) for j in crossings])
                    check(abs(turns[-1]-n)<=.20 and abs(r["residual"])<=.03,label+" JJ "+name)
                    check(len(crossings)==n and np.all(np.diff(bands)>=0),label+" WINDING "+name)
            # A link can have multiple threshold lobes per launch. Preserve
            # every lobe. Correlate with independent JJ progression instead
            # of equating internal segment multiplicity to trigger count.
            transitions=[table[j]["crossings_ps"] for j in jjs]
            aligned=len(timings[-1])==n and all(len(row)==n for row in transitions)
            check(aligned,label+" CB arrival or stage mismatch")
            if aligned:
                for k,q in enumerate(triggers):
                    dc,j1,j2,last=[arr[k] for arr in transitions]
                    w=timings[-1][k]
                    check(q<dc<j1<j2<last<w<q+60,label+" ORDER")
                    check(any(dc<=p<=j2 for p in timings[0]) and
                          any(j1<=p<=w for p in timings[1]),label+" LINK")
            evidence[label]=dict(window_ps=[lo,hi],triggers_ps=triggers,source_peaks_ps_mV=source_peaks,signals=table,
                                 input_peaks_ps=timings[-1])
        for name in nodes:
            v=df[f"V({name})"].to_numpy()
            outside=(idx(50,75)|idx(150,165)|idx(330,350)) if short else (idx(140,180)|idx(400,460)|idx(650,1000))
            check(not peaks(ps[outside],v[outside]),"EXTRA "+name)
    d=evidence["D_test"]["input_peaks_ps"]
    c=evidence["C_test"]["input_peaks_ps"]
    interval=None
    if len(d)==a["Nd"] and len(c)==a["Nc"] and len(d+c)==2:
        interval=round((d+c)[1]-(d+c)[0],2)
    return dict(case=case,run_id=rid,registration_sha256=seal,input_commit=reg["execution_head"],
                raw_sha256=raw["sha256"],JJ=m["JJ"],theory=a,calibration=m["calibration"],
                plot_group=reg["group"],pages=m["default_pages"],mechanical=reg["mechanical"],
                initial_uA=state,quiet_absmax_mV=quiet,launch=evidence,
                data_peaks_ps=d,carry_peaks_ps=c,measured_interval_ps=interval,
                screen="REVIEW" if reasons else "CONSISTENT",flags=reasons,
                physical_review="PENDING")


if __name__=="__main__":
    print(json.dumps(measure(*sys.argv[1:]),indent=2,allow_nan=False))
