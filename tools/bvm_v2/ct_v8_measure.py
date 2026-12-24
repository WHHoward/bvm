"""CT15 read-only diagnostics. No solver or physical classifier."""
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"scripts")]
from vault import CT15,need
from ct_v8 import INPUT,LAST,COMMON,ARMS,TARGET,B1,B2,C1,NA,theory
from ct_v6_measure import registered
from ct_v5_measure import activity,qualify,marks,stats,band,QUIET_NODES,CHAIN,CURRENTS
from bvmtools.sfq import PHI0
from bvmtools.waveform import trapezoid_integral
from bvmtools.phase import continuous_unwrap

UNK="UNKNOWN"


def static(df,mask):
    return dict(current_uA={k:stats(df[k].to_numpy()[mask]*1e6) for k in df if k.startswith("I(")},
                phase_rad={k:stats(df[k].to_numpy()[mask]) for k in df if k.startswith("P(")},
                quiet_absmax_mV={k:float(abs(df[f"V({k})"].to_numpy()[mask]).max()*1e3)
                   for k in set(QUIET_NODES)|set(INPUT.values())|{"CT_D_DRV","CT_C_DRV","CT_D_LINK","CT_C_LINK"}},
                bands=[band(df[k].to_numpy()[mask]*1e6,j) for j,k in enumerate(CURRENTS)])


def extrema(x):
    # Consecutive equal points are a single plateau, timestamp its first sample.
    idx=np.r_[0,np.flatnonzero(x[1:]!=x[:-1])+1]
    z=x[idx]
    turn=np.diff(np.sign(np.diff(z)))
    return idx[1:-1][turn<0],idx[1:-1][turn>0]


def half(t,x,j):
    y=x[j]/2
    lo=hi=int(j)
    while lo>0 and x[lo-1]>=y:lo-=1
    while hi+1<len(x) and x[hi+1]>=y:hi+=1
    if lo==0 or hi+1==len(x):
        return None
    def edge(k,l):
        return float(t[k]+(t[l]-t[k])*(y-x[k])/(x[l]-x[k]))
    a,b=edge(lo-1,lo),edge(hi,hi+1)
    return dict(start_ps=a,end_ps=b,width_ps=b-a,half_mV=float(y),
                bounds_ps=[float(t[lo-1]),float(t[lo]),float(t[hi]),float(t[hi+1])])


def shape(t,x):
    high,low=extrema(x)
    points=lambda ix:[[float(t[i]),float(x[i])] for i in ix]
    candidates=[int(i) for i in high if x[i]>=.30]
    details=[dict(ps=float(t[i]),mV=float(x[i]),half=half(t,x,i)) for i in candidates]
    principal=None
    if candidates:
        j=max(candidates,key=lambda i:x[i])
        ambiguous=any(i!=j and x[i]>=.8*x[j] and x[min(i,j):max(i,j)+1].min()<.8*x[i]
                      for i in candidates)
        if not ambiguous and x[j]==x.max() and details[candidates.index(j)]["half"]:
            principal=details[candidates.index(j)]
    return dict(maxima_ps_mV=points(high),minima_ps_mV=points(low),candidates=details,main=principal)


def compare_overlap(t,waves,shapes):
    d,c=(shapes[x]["main"] for x in "DC")
    result=dict(delta_CB_input_ps=UNK,half_intersection_ps=UNK,overlap=UNK,normalized_overlap=UNK)
    if d and c:
        lo=max(d["half"]["start_ps"],c["half"]["start_ps"])
        hi=min(d["half"]["end_ps"],c["half"]["end_ps"])
        u,v=[waves[x].clip(min=0)/shapes[x]["main"]["mV"] for x in "DC"]
        area=lambda x:float(trapezoid_integral(x,t))
        result.update(delta_CB_input_ps=round(c["ps"]-d["ps"],2),
                      half_intersection_ps=max(0.,hi-lo),overlap=bool(hi>lo),
                      normalized_overlap=area(np.minimum(u,v))/min(area(u),area(v)))
    return result


def balance(df,t,ps,mask):
    # Netlist: L4 4 OUT, L1 I N1. The only four incidences at T1.I.
    current=lambda dev,x:df[f"I({dev}|{x})"].to_numpy()*1e6
    kcl=sum(current("L4",x) for x in ARMS)-current("L1",TARGET)
    def metric(m):
        y=kcl[m]
        return dict(max_abs_uA=float(abs(y).max()),rms_uA=float(np.sqrt(np.mean(y*y))),
                    peak_ps=float(ps[m][np.argmax(abs(y))]))
    out=dict(full=metric(np.ones(len(ps),dtype=bool)),formal=metric(mask))
    ix=np.flatnonzero(mask)
    clock=ps[mask]
    sec=t[mask]
    vin=df[f"V({COMMON})"].to_numpy()[mask]
    u=vin*1e3
    high,low=extrema(u)
    candidates=[int(j) for j in high if u[j]>=.30]
    phase={k:np.array(continuous_unwrap(df["P("+k+")"].to_numpy()[mask])) for k in
           [*(f"BJ{i}|{x}" for x in ARMS for i in (1,2)),B1,C1]}
    coils={f"L{i}|{x}":current("L"+str(i),x)[mask] for x in ARMS for i in range(1,5)}
    coils.update({f"L{i}|{TARGET}":current("L"+str(i),TARGET)[mask] for i in (1,2,9)})
    def boundary(j):
        return dict(ps=float(clock[j]),mV=float(u[j]),sample_1based=int(ix[j]+1),
                    unwrapped_rad={k:float(a[j]) for k,a in phase.items()},
                    currents_uA={k:float(a[j]) for k,a in coils.items()})
    def segment(i,j):
        measured=trapezoid_integral(vin[i:j+1],sec[i:j+1])/PHI0
        branches={}
        for x in ARMS:
            turns=[(phase[f"BJ{b}|{x}"][j]-phase[f"BJ{b}|{x}"][i])/(2*np.pi) for b in (1,2)]
            changes=[coils[f"L{b}|{x}"][j]-coils[f"L{b}|{x}"][i] for b in (2,3,4)]
            flux=float(np.dot([.5,.5,3.5],changes)*1e-18/PHI0)
            predicted=float(turns[0]-turns[1]-flux)
            branches[x]=dict(n_BJ1=float(turns[0]),n_BJ2=float(turns[1]),delta_I234_uA=changes,
                             inductive_phi0=flux,predicted_phi0=predicted,residual_phi0=measured-predicted)
        return dict(start_ps=float(clock[i]),last_ps=float(clock[j]),measured_phi0=measured,branches=branches)
    out["full_identity"]=segment(0,len(clock)-1)
    valleys=[i+int(np.argmin(u[i:j+1])) for i,j in zip(candidates,candidates[1:])]
    out["boundaries"]=[boundary(i) for i in [0,*valleys,len(clock)-1]]
    out["peaks"]=[dict(ps=float(clock[j]),mV=float(u[j]),half=half(clock,u,j)) for j in candidates]
    # For any extra lobes keep all adjacent cuts. Do not force two events.
    limits=[0,*valleys,len(clock)-1]
    out["segments"]=[segment(i,j) for i,j in zip(limits,limits[1:])]
    out["all_valley_ps_mV"]=[[float(clock[i]),float(u[i])] for i in low if candidates and
                              candidates[0]<i<candidates[-1]]
    return out


def measure(case,rid):
    rec,seal,m,df=registered(case,rid)
    active=case in CT15
    need(m["JJ"]==(128 if active else 134))
    a=m["theory"]
    if active:need(theory(case)==a)
    single=active and case in CT15[:4]
    t=df.time.to_numpy()
    ps=(t*1e12).round(8)
    use=lambda lo,hi:(ps>=lo)&(ps<hi)
    short=m["stop_ps"]==350
    windows=({"bias":(50,75),"initial":(150,165),"final":(300,340),"tail":(340,350)}
             if short else {"bias":(140,180),"initial":(400,460),"final":(720,780),"tail":(780,800)})
    states={w:static(df,use(*v)) for w,v in windows.items()}
    formal=(165,330) if short else (460,650)
    preset=(75,150) if short else (180,400)
    mask=use(*formal)
    prep=activity(t,ps,use(*preset),use(*windows["bias"]),df)
    main=activity(t,ps,mask,use(*windows["initial"]),df)
    waves={x:df[f"V({k})"].to_numpy()[mask]*1e3 for x,k in INPUT.items()}
    shapes={x:shape(ps[mask],v) for x,v in waves.items()}
    overlap=compare_overlap(t[mask],waves,shapes)
    kcl=balance(df,t,ps,mask)
    check_flags=[]
    results=[]
    def check(lst,ok,key):
        if not ok:lst.append(key)
    for name,b in (("bias",0),("initial",a["s"])):
        check(check_flags,states[name]["bands"]==[b,0,0,0,0,0],name+"_bands")
        check(check_flags,max(states[name]["quiet_absmax_mV"].values())<.30,name+"_quiet")
    evidence={}
    for slot,w in (("preset",prep),("formal",main)):
        volts=w["voltage_mV"]
        for side,cb in zip("DC",ARMS):
            key=slot+"_"+side
            times=(a["preset_ps"] if side=="D" else []) if slot=="preset" else a["data_ps" if side=="D" else "carry_ps"]
            n=len(times)
            if active:
                sv=volts[f"CT_{side}_DRV"]
                check(check_flags,abs(sv["area_phi0"]-n)<=1e-5 and
                      [p[0] for p in sv["positive"]]==[q+1 for q in times],key+"_PWL")
            jj=[f"B01|XCT_JTL_{side}",f"B02|XCT_JTL_{side}","BJ1|"+LAST[side]]
            if not active:jj.insert(0,"B03|XCT_DC_"+side)
            for k in jj:
                check(check_flags,qualify(w,k,n),key+"_driver_"+k)
            node=volts[INPUT[side]]
            check(check_flags,abs(node["area_phi0"]-n)<=.20,key+"_input_area")
            port=shapes[side]["main"] if slot=="formal" else None
            if n:
                seq=[marks(w,k) for k in jj]
                tick=port["ps"] if port else node["positive"][0][0] if len(node["positive"])==1 else None
                if all(len(e)==1 for e in seq) and tick is not None:
                    order=[times[0],*(e[0] for e in seq),tick]
                    check(check_flags,all(x<y for x,y in zip(order,order[1:])),key+"_stage_order")
                else:
                    check_flags.append(key+"_ambiguous")
                if slot=="formal" and not port:check_flags.append(key+"_FWHM")
            # BJ2 is on the output side, never a veto on its own.
            if not n or single:
                check(check_flags,qualify(w,"BJ1|"+cb,n),key+"_CB_BJ1")
            evidence[key]=dict(source_ps=times,stage_ps={k:marks(w,k) for k in jj},
                               CB_BJ1=marks(w,"BJ1|"+cb),CB_BJ2=marks(w,"BJ2|"+cb))
        check(check_flags,qualify(w,"BJ1|"+ARMS[2],0) and
              abs(volts["LB_SHIFT_MID_B1"]["area_phi0"])<=.20,slot+"_shift")
    check(check_flags,qualify(prep,B1,a["s"]),"preset_B1")
    expected=a["s"]+a["Nd"]+a["Nc"]
    carry=expected//2
    check(results,states["final"]["bands"]==[expected%2,carry,0,0,0,0],"terminal_bands")
    check(results,qualify(main,B1,a["Nd"]+a["Nc"]),"B1_input")
    for k in (C1,"BJ1|XLB_SJTL_CARRY_B2",B2):
        check(results,qualify(main,k,carry),"carry_"+k)
    for k in CHAIN:
        check(results,abs(main["voltage_mV"][k]["area_phi0"]-carry)<=.20,"carry_area_"+k)
    if carry:
        path=[marks(main,k) for k in (B1,C1,"BJ1|XLB_SJTL_CARRY_B2",B2)]
        check(results,all(path) and path[0][0]<path[1][0]<path[2][0]<path[3][0],"carry_order")
    if active:
        late=[k for k in df if k.startswith("V(") and "BIAS" not in k and
              abs(df[k].to_numpy()[use(300,350)]).max()>=.00030]
        if late or states["tail"]["bands"]!=states["final"]["bands"]:results.append("late_activity")
    r=marks(main,B1)
    dt=round(r[1]-r[0],2) if qualify(main,B1,2) else UNK
    if single:
        dt=NA
        overlap=dict.fromkeys(overlap,NA)
    gate=("HOLD" if check_flags+results else "PASS") if single else NA
    return dict(case=case,run_id=rid,seal=seal,input_commit=rec["execution_head"],
            raw_sha256=rec["raw_sha256"],plot_group=rec["group"],mechanical=rec["mechanical"],
            platform="REVIEW" if check_flags else "CONSISTENT",platform_flags=check_flags,
            comparison_flags=results,physical_review="PENDING",single_gate=gate,JJ=m["JJ"],signals=m["signals"],
            windows=windows,formal_ps=formal,preset_ps=preset,state=states,theory=a,activity=evidence,
            shape=shapes,overlap=overlap,delta_T1_ps=dt,common=kcl,preset=prep,formal=main,
            sum_readout=NA,after_read=NA)
