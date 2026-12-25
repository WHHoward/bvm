"""Read-only CT18 evidence. Distinct phase, band and port timing markers."""
import json,sys
from pathlib import Path
import numpy as np
from ct_v10 import ARMS,LAST,INPUT,TARGET,B1,C1,COMMON,KEYS,NA,CT18,theory,TERM
from ct_v6_measure import registered
from ct_v5_measure import activity,qualify,band,stats
from ct_v8_measure import shape
from ct_v9_measure import residual
from ct_measure import BANDS
from bvmtools.waveform import trapezoid_integral
from bvmtools.sfq import PHI0
from vault import BASE,STORE,fetch,identify,need

U="UNKNOWN"


def ordered(q,positive=True):
    return [t for t,a,b in q['crossings'] if (b>a)==positive]


def measure(case,rid):
    need(case in CT18)
    rec,seal,m,df=registered(case,rid)
    a=json.loads(json.dumps(theory(case)))
    need(m['theory']==a and m['JJ']==26 and m['signals']==148 and df.shape==(34999,149))
    pub=json.loads(fetch(BASE,f"{STORE}/publications/{case}/{rid}/{rec['group']}.json"))
    need(pub['registry_sha256']==seal and pub['raw_sha256']==rec['raw_sha256'])
    need(pub['windows_ps']=={"res.html":[0,350],"res_collision.html":[165,350],"res_junction.html":[165,350]})
    t=df.time.to_numpy()
    ps=np.round(t*1e12,6)
    def use(lo,hi):return (ps>=lo)&(ps<hi)
    def raw(name):return df[name].to_numpy()
    def amp(name):return raw("I("+name+")")*1e6
    def volts(name):return raw("V("+name+")")
    mask=use(165,330)
    prep=activity(t,ps,use(75,150),use(50,75),df)
    w=activity(t,ps,mask,use(150,165),df)
    jj=w['junctions']
    voltage=w['voltage_mV']
    l9=amp("L9|"+TARGET)
    states={}
    for slot,win in dict(bias=(50,75),initial=(150,165),final=(300,340),tail=(340,350)).items():
        y=l9[use(*win)]
        states[slot]=dict(window_ps=win,band=band(y,0),L9_uA=stats(y))
    start,stop=BANDS[0]
    width=(stop-start)/3
    bands=np.where(abs(l9-start)<=width,"0",np.where(abs(l9-stop)<=width,"1",U))
    trace=[[float(ps[j]),str(bands[j-1]),str(bands[j])] for j in np.flatnonzero(bands[1:]!=bands[:-1])+1 if ps[j]>=165]
    late={}
    for key in df:
        if key.startswith('V(') and "BIAS" not in key:
            y=abs(raw(key))
            idx=np.flatnonzero((ps>=300)&(y>=.0003))
            if len(idx):late[key]=float(ps[idx[-1]])
    tail=use(340,350)
    currents=["L4|"+x for x in ARMS]+["L1|"+TARGET,"L9|"+TARGET]
    swings={name:float(np.ptp(amp(name)[tail])) for name in currents}
    tail_volt=max(float(abs(raw(k)[tail]).max()*1e3) for k in df if k.startswith("V(") and "BIAS" not in k)
    stable=(not late and states['final']['band'] in (0,1) and states['tail']['band']==states['final']['band']
            and max(swings.values())<1.)
    branches={}
    dr=[]
    flags=[]
    for side,k,cb,node,last in zip("DCX",KEYS,ARMS,INPUT,LAST):
        source=a[k]
        src="CT_"+side+"_DRV"
        z=shape(ps[mask],volts(node)[mask]*1e3)
        main=z['main']
        q=jj['BJ1|'+last]
        times=ordered(q)
        actual=main['ps'] if main and len(times)==1 and qualify(w,'BJ1|'+last,1) and source else (NA if not source else U)
        sequence=['B01|XCT_JTL_'+side,'B02|XCT_JTL_'+side,'BJ1|'+last,'BJ1|'+cb]
        n=len(source)
        stage_ok=[qualify(w,d,n) for d in sequence]
        branches[side]=dict(source_ps=source,CB_input=node,CB_peak_ps=actual,
           main=main,candidates=z['candidates'],regions=voltage[node]['positive'],negative=voltage[node]['negative'],
           CB_area=voltage[node]['area_phi0'],source_area=voltage[src]['area_phi0'],
           driver_forward_ps={d:ordered(jj[d]) for d in sequence},driver_checks=stage_ok,
           L4_uA=w['current_uA']['L4|'+cb])
        if abs(voltage[src]['area_phi0']-n)>1e-5:dr.append('PWL_'+side)
        if not all(stage_ok):dr.append('branch_'+side)
        if source and actual==U:dr.append('ambiguous_peak_'+side)
        if n and not abs(voltage[node]['area_phi0']-n)<=.2:dr.append('input_area_'+side)
        expect_preset=int(side=='D')*a['s']
        if abs(prep['voltage_mV'][src]['area_phi0']-expect_preset)>1e-5:dr.append('preset_'+side)
    if states['bias']['band']!=0 or states['initial']['band']!=a['s'] or not qualify(prep,B1,a['s']):
        dr.append('initial')
    formal_count=a['formal_inputs']
    for name,key,n in [('J1',B1,formal_count),('J11',C1,a['carry_count'])]:
        if not qualify(w,key,n):flags.append(name+'_phase_area')
    if states['final']['band']!=a['count_B1']:flags.append('final_band')
    if not stable:flags.append('NOT_STABLE')
    port='LB_C_B1'
    if abs(voltage[COMMON]['area_phi0']-formal_count)>.20:flags.append('common_area')
    if abs(voltage[port]['area_phi0']-a['carry_count'])>.20:flags.append('carry_area')
    load=raw('I(RTERM_CARRY)')
    term_area=12*trapezoid_integral(load[mask],t[mask])/PHI0
    if abs(term_area-a['carry_count'])>.20:flags.append('carry_terminal')
    kcl=sum(amp('L4|'+x) for x in ARMS)-amp('L1|'+TARGET)
    balance=dict(all_uA=residual(kcl,ps),formal_uA=residual(kcl[mask],ps[mask]),
                 carry_V_minus_12I=residual(volts(port)-12*load,ps))
    # Keep native simultaneous values at CB and T1 crossings and state changes.
    marks={}
    for key in [B1,C1]+["BJ"+j+'|'+x for x in ARMS for j in "12"]:
        for at,u,v in jj[key]['crossings']:marks.setdefault(at,[]).append(f'{key} {u}>{v}')
    for at,u,v in trace:marks.setdefault(at,[]).append(f'L9 {u}>{v}')
    for side,cb in zip("DCX",ARMS):
        for kind in ['min','max']:
            marks.setdefault(w['current_uA']['L4|'+cb][kind+'_ps'],[]).append(side+'_L4_'+kind)
    for at in (165.,329.99,349.99):marks.setdefault(at,[]).append('endpoint')
    samples=[]
    for at,labels in sorted(marks.items()):
        j=int(np.searchsorted(ps,at))
        need(ps[j]==at)
        samples.append(dict(ps=at,markers=labels,**{k:float(amp(v)[j]) for k,v in
                         zip(('D_L4','C_L4','X_L4','T1_L1','T1_L9'),currents)},KCL_uA=float(kcl[j])))
    def last(q):
        seq=ordered(q)
        return seq[-1] if seq else NA
    cp=[float(ps[i]) for i in np.flatnonzero((ps>=165)&(abs(volts(port))>=.00030))]
    timing=dict(last_J1_ps=last(jj[B1]),last_J11_ps=last(jj[C1]),
                L9_last_held_entry_ps=trace[-1][0] if trace and stable else 'LEFT_CENSORED' if stable else U,
                carry_last_active_ps=cp[-1] if cp else NA,
                carry_below_threshold_ps=float(ps[np.searchsorted(ps,cp[-1])+1]) if cp and cp[-1]<ps[-1] else U if cp else NA)
    # An endpoint estimate requires the independent evidence used by that endpoint.
    timing['count_completion_proxy_ps']=max(timing['last_J1_ps'],timing['L9_last_held_entry_ps']) if (
         stable and not dr and not any(k in flags for k in ('J1_phase_area','final_band','common_area')) and trace and ordered(jj[B1])) else U
    timing['carry_completion_proxy_ps']=NA if not cp and not ordered(jj[C1]) and not a['carry_count'] else (
        max(timing['last_J11_ps'],timing['carry_below_threshold_ps']) if stable and not dr and cp and ordered(jj[C1])
        and not any(k in flags for k in ('J11_phase_area','carry_area','carry_terminal')) else U)
    need(identify(BASE,rec['files']['raw.csv']['path'])==rec['files']['raw.csv'])
    return dict(case=case,run_id=rid,input_commit=rec['execution_head'],seal=seal,raw_sha256=rec['raw_sha256'],
        raw_bytes=rec['files']['raw.csv']['size'],plot_group=rec['group'],mechanical=rec['mechanical'],
        physical_review='PENDING',theory=a,branches=branches,states=states,formal=w,preset=prep,
        band_trace=trace,timing=timing,late=late,tail_voltage_absmax_mV=tail_volt,tail_ptp_uA=swings,
        stable_screen=bool(stable),source_flags=dr,comparison_flags=flags,common_area=voltage[COMMON]['area_phi0'],
        carry_area=voltage[port]['area_phi0'],carry_12I_area=term_area,balance=balance,samples=samples)


if __name__=='__main__':
    print(json.dumps(measure(*sys.argv[1:]),allow_nan=False))
