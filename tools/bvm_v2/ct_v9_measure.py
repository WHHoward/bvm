"""Read-only CT-V9 engineering gates and matched peripheral-isolation diagnostics."""
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"scripts")]
from vault import CT15,CT16,CT17,need
from ct_v9 import CASES,TERM,paired,theory
from ct_v8 import INPUT,LAST,COMMON,ARMS,TARGET,B1,B2,C1,NA
from ct_v6_measure import registered
from ct_v5_measure import activity,qualify,marks,stats,band,QUIET_NODES,CHAIN,CURRENTS
from ct_v8_measure import shape,compare_overlap,UNK
from bvmtools.sfq import PHI0
from bvmtools.phase import continuous_unwrap
from bvmtools.waveform import trapezoid_integral

COILS=(1,2,9,10,12,15)
WATCH=[f"B_J{k}|{TARGET}" for k in range(1,12)]+[f"BJ{k}|{x}" for x in ARMS[:2] for k in (1,2)]


def static(df,mask):
    quiet=sorted(set(QUIET_NODES)|set(INPUT.values())|set(TERM.values())|
                 {"CT_D_DRV","CT_C_DRV","CT_D_LINK","CT_C_LINK"})
    return dict(current_uA={k:stats(df[k].to_numpy()[mask]*1e6) for k in df if k.startswith("I(")},
                phase_rad={k:stats(df[k].to_numpy()[mask]) for k in df if k.startswith("P(")},
                quiet_absmax_mV={k:float(abs(df[f"V({k})"].to_numpy()[mask]).max()*1e3)
                    for k in quiet if f"V({k})" in df},
                bands=[band(df[k].to_numpy()[mask]*1e6,j) if k in df else NA for j,k in enumerate(CURRENTS)])


def residual(x,clock):
    idx=int(np.argmax(abs(x)))
    return dict(max_abs=float(abs(x[idx])),rms=float(np.sqrt(np.mean(x*x))),
                worst_ps=float(clock[idx]),last=float(x[-1]))


def balance(df,t,ps,arms,main):
    cur=lambda x,k:df[f"I(L{k}|{x})"].to_numpy()*1e6
    kcl=sum(cur(x,4) for x in arms)-cur(TARGET,1)
    use=(ps>=165)&(ps<330)
    clock=ps[use]
    dt=np.diff(t[use])
    v=df[f"V({COMMON})"].to_numpy()[use]
    direct=np.r_[0.,np.cumsum(.5*(v[1:]+v[:-1])*dt)]/PHI0
    values={"common_phi0":direct}
    checks={}
    def put(name,z):
        values[name]=z
        checks[name]=residual(z,clock)
    def turns(k):
        phi=np.array(continuous_unwrap(df["P("+k+")"].to_numpy()[use]))
        return (phi-phi[0])/(2*np.pi)
    def flux(x,k,L):
        u=cur(x,k)[use]
        return L*1e-18*(u-u[0])/PHI0
    for s,x in zip(("D","C","Shift"),arms):
        n1,n2=turns("BJ1|"+x),turns("BJ2|"+x)
        values[s+"_L4_uA"]=cur(x,4)[use]
        values[s+"_BJ1_turns"]=n1
        values[s+"_BJ2_turns"]=n2
        predicted=n1-n2-flux(x,4,4.5)
        values[s+"_phi0"]=predicted
        put(s+"_residual_phi0",direct-predicted)
        for k in (2,3):
            u=(cur(x,k)-cur(x,4))[use]
            put(s+f"_dI{k}_minus_dI4_uA",u-u[0])
        # At node 4, IB1 injects 160 uA from 0, L3 enters and L4 leaves.
        put(s+"_bias_balance_uA",(cur(x,4)-cur(x,3))[use]-160)
    values["KCL_uA"]=kcl[use]
    for k in COILS:values[f"T1_L{k}_uA"]=cur(TARGET,k)[use]
    for k in (1,4,5,6,7,8,10,11):
        values[f"J{k}_turns"]=turns(f"B_J{k}|{TARGET}")
    pred=turns(B1)+flux(TARGET,1,.213)+flux(TARGET,2,1.6)
    values["T1_phi0"]=pred
    put("T1_residual_phi0",direct-pred)
    lhs=flux(TARGET,9,5.366)
    rhs=(values["J5_turns"]+values["J8_turns"]-values["J10_turns"]
         +flux(TARGET,12,1.219)-flux(TARGET,15,1.297))
    values["storage_L9_phi0"]=lhs
    values["storage_rhs_phi0"]=rhs
    put("storage_residual_phi0",lhs-rhs)
    at={0:["formal_start"],len(clock)-1:["formal_last"]}
    def add(i,label):
        at.setdefault(int(i),[]).append(label)
    for k in WATCH:
        for when,b,e in main["junctions"][k]["crossings"]:
            add(round((when-165)*100),f"{k}:{b}>{e}")
    for when in [180,195.24,300,320]:add(round((when-165)*100),"sample")
    def word(i):
        return dict(ps=float(clock[i]),**{k:float(y[i]) for k,y in values.items()})
    snapshots=[dict(markers=at[i],**word(i)) for i in sorted(at)]
    segments=[]
    first=[q[0] for q in main["junctions"][B1]["crossings"] if q[2]>q[1]]
    if first:
        start=round((first[0]-165)*100)
        ends=[("next_T1",t1) for t1 in first[1:2]]
        for s,x in zip(("D","C"),arms):
            ends.extend((s+"_BJ2_reverse",q[0]) for q in main["junctions"]["BJ2|"+x]["crossings"]
                        if q[2]<q[1] and q[0]>first[0])
        ends.append(("formal_last",float(clock[-1])))
        for label,when in ends:
            stop=round((when-165)*100)
            z=dict(to=label,start_ps=first[0],end_ps=when,duration_ps=round(when-first[0],2),
                   direct_increment_phi0=float(direct[stop]-direct[start]))
            for s in ("D","C"):
                y=values[s+"_L4_uA"][start:stop+1]
                z.update({s+"_L4_min_uA":float(y.min()),s+"_L4_max_uA":float(y.max()),
                          s+"_L4_delta_uA":float(y[-1]-y[0]),s+"_negative_sample_ps":round(.01*int(sum(y[:-1]<0)),2)})
            segments.append(z)
    return dict(KCL_all_uA=residual(kcl,ps),KCL_formal_uA=residual(kcl[use],clock),checks=checks,
                snapshots=snapshots,after_first=segments)


def measure(case,rid):
    rec,seal,m,df=registered(case,rid)
    minimal=case in CT17
    old=case in CT15
    need(m["JJ"]==(128 if old else 21 if minimal else 92))
    a=m["theory"]
    if not old:need(theory(case)==a)
    single=case in (CT15 if old else CASES[case[:4]])[:4]
    t=df.time.to_numpy()
    ps=(t*1e12).round(8)
    use=lambda lo,hi:(ps>=lo)&(ps<hi)
    windows=dict(bias=(50,75),initial=(150,165),final=(300,340),tail=(340,350))
    states={w:static(df,use(*p)) for w,p in windows.items()}
    prep=activity(t,ps,use(75,150),use(50,75),df)
    mask=use(165,330)
    main=activity(t,ps,mask,use(150,165),df)
    waves={x:df[f"V({k})"].to_numpy()[mask]*1e3 for x,k in INPUT.items()}
    shapes={x:shape(ps[mask],v) for x,v in waves.items()}
    overlap=compare_overlap(t[mask],waves,shapes)
    diag=balance(df,t,ps,ARMS if old else ARMS[:2],main)
    inputs=[]
    results=[]
    def check(lst,ok,key):
        if not ok:lst.append(key)
    for name,b in (("bias",0),("initial",a["s"])):
        bands=states[name]["bands"]
        check(inputs,bands[0]==b and all(w in (0,NA) for w in bands[1:]),name+"_bands")
        check(inputs,max(states[name]["quiet_absmax_mV"].values())<.30,name+"_quiet")
    evidence={}
    for slot,w in (("preset",prep),("formal",main)):
        volts=w["voltage_mV"]
        for side,cb in zip("DC",ARMS):
            key=slot+"_"+side
            times=(a["preset_ps"] if side=="D" else []) if slot=="preset" else a["data_ps" if side=="D" else "carry_ps"]
            n=len(times)
            sv=volts[f"CT_{side}_DRV"]
            check(inputs,abs(sv["area_phi0"]-n)<=1e-5 and
                  [p[0] for p in sv["positive"]]==[q+1 for q in times],key+"_PWL")
            jj=[f"B01|XCT_JTL_{side}",f"B02|XCT_JTL_{side}","BJ1|"+LAST[side]]
            for k in jj:
                check(inputs,qualify(w,k,n),key+"_driver_"+k)
            node=volts[INPUT[side]]
            check(inputs,abs(node["area_phi0"]-n)<=.20,key+"_input_area")
            port=shapes[side]["main"] if slot=="formal" else None
            if n:
                seq=[marks(w,k) for k in jj]
                tick=port["ps"] if port else node["positive"][0][0] if len(node["positive"])==1 else None
                if all(len(e)==1 for e in seq) and tick is not None:
                    order=[times[0],*(e[0] for e in seq),tick]
                    check(inputs,all(x<y for x,y in zip(order,order[1:])),key+"_stage_order")
                else:
                    inputs.append(key+"_ambiguous")
            if not n or single:
                check(inputs,qualify(w,"BJ1|"+cb,n),key+"_CB_BJ1")
            evidence[key]=dict(source_ps=times,stage_ps={k:marks(w,k) for k in jj},
                               CB_BJ1=marks(w,"BJ1|"+cb),CB_BJ2=marks(w,"BJ2|"+cb))
    check(inputs,qualify(prep,B1,a["s"]),"preset_B1")
    n=a["Nd"]+a["Nc"]
    count=a["s"]+n
    carry=count//2
    b=states["final"]["bands"]
    check(results,b[0]==count%2 and all(x in (0,NA) for x in b[2:]),"terminal_bands")
    check(results,qualify(main,B1,n),"B1_input")
    check(results,qualify(main,C1,carry),"B1_carry_JJ")
    check(results,abs(main["voltage_mV"]["LB_C_B1"]["area_phi0"]-carry)<=.20,"B1_carry_output")
    terminals={}
    if minimal:
        for name,net in TERM.items():
            current=df[f"I(RTERM_{name})"].to_numpy()
            voltage=df[f"V({net})"].to_numpy()
            scale=12*trapezoid_integral(current[mask],t[mask])/PHI0
            terminals[name]=dict(signed_V_phi0=main["voltage_mV"][net]["area_phi0"],
                signed_12I_phi0=scale,ohm_error_V=residual(voltage-12*current,ps),
                static_uA={w:states[w]["current_uA"][f"I(RTERM_{name})"] for w in windows},
                formal_uA=main["current_uA"]["RTERM_"+name],voltage=main["voltage_mV"][net])
            check(results,terminals[name]["ohm_error_V"]["max_abs"]<=1e-8,name+"_ohm")
        check(results,abs(terminals["CARRY"]["signed_12I_phi0"]-carry)<=.20,"terminal_carry_current")
    else:
        check(results,b[1]==carry,"B2_state")
        for k in ("BJ1|XLB_SJTL_CARRY_B2",B2):
            check(results,qualify(main,k,carry),"carry_"+k)
        for k in CHAIN:
            check(results,abs(main["voltage_mV"][k]["area_phi0"]-carry)<=.20,"carry_area_"+k)
    if carry:
        path=[marks(main,k) for k in ([B1,C1] if minimal else [B1,C1,"BJ1|XLB_SJTL_CARRY_B2",B2])]
        check(results,all(path) and all(x[0]<y[0] for x,y in zip(path,path[1:])),"carry_order")
    late=[k for k in df if k.startswith("V(") and "BIAS" not in k and
          abs(df[k].to_numpy()[use(300,350)]).max()>=.00030]
    if late or states["tail"]["bands"]!=states["final"]["bands"]:results.append("late_activity")
    r=marks(main,B1)
    dt=round(r[1]-r[0],2) if qualify(main,B1,2) else UNK
    if single:
        dt=NA
        overlap=dict.fromkeys(overlap,NA)
    gate=("HOLD" if inputs+results else "PASS") if single else NA
    return dict(case=case,run_id=rid,seal=seal,input_commit=rec["execution_head"],topology=case[:4],
            raw_sha256=rec["raw_sha256"],plot_group=rec["group"],mechanical=rec["mechanical"],
            platform="REVIEW" if inputs else "CONSISTENT",platform_flags=inputs,
            comparison_flags=results,physical_review="PENDING",single_gate=gate,JJ=m["JJ"],signals=m["signals"],
            windows=windows,terms=terminals or NA,state=states,theory=a,activity=evidence,late_voltage_activity=late,
            shape=shapes,overlap=overlap,delta_T1_ps=dt,balance=diag,preset=prep,formal=main,
            sum_readout=NA,after_read=NA)


if __name__=="__main__":
    print(json.dumps(measure(*sys.argv[1:]),ensure_ascii=False,allow_nan=False))
