"""Per-branch CT extraction, with separate quiet, preset and formal windows."""
from paths import *

def drive(r,w,side,pulses):
    x='XCT_DC_'+side
    j='XCT_JTL_'+side
    dest=None
    prev=None
    src='CT_'+side if x in r.ins else 'CT_'+side+'_DRV'
    if x not in r.ins and j not in r.ins:return
    w.v(src)
    if x in r.ins:
        node=r.ins[x][1]
        assert r.ins[x][-1]=='dcsfq2' and any(z[1:3]==[src,r.ins[x][0]] for z in r.loads)
        w.v(r.ins[x][0])
        out=w.v(node)
        stages=[phase(x,s) for s in ('B01','B02','B03')]
        q=[w.ph(k) for k in stages]
        prev=stages[-1]
        dest=node
        nt=len(times(q[-1]))
        supported=all(good(z) and len(times(z))==nt for z in q) and unit(out,nt) and all(a<b<c for a,b,c in zip(*map(times,q)))
        link(r,'DCSFQ_EVENTS','TRIGGER_B03',src,prev,pulses,seq(q[-1]),S,J,supported,
             input_branch=side,junction_ps={k:seq(z) for k,z in zip(stages,q)},driver_out=node,
             driver_activity=presence(out),source_intervals_ps=np.diff(pulses).round(6).tolist(),
             expected_count=len(pulses),observed_count=nt if supported else U,signed_area_phi0=flux(out),
             measurement_note='supported driver activity only',load=r.input[node])
        link(r,'DCSFQ_EVENTS','B03_PORT',prev,node,seq(q[-1]),presence(out),J,V,supported,input_branch=side)
    if j in r.ins:
        assert r.ins[j][-1]=='jtl2' and r.ins[j][0]==(dest or src)
        sj=r.child(r.ins[j][1],'sJTL')
        assert sj
        dest=r.ins[sj][1]
        stages=[phase(j,'B01'),phase(j,'B02'),phase(sj,'BJ1')]
        w.v(r.ins[j][1])
        last=w.v(dest)
        for i,k in enumerate(stages):
            q=w.ph(k)
            source=w.ph(prev) if prev else None
            link(r,'JTL_EVENTS',['DC_jtl2' if x in r.ins else 'PWL_jtl2','jtl2_B01_B02','jtl2_sJTL'][i],
                 prev or src,k,seq(source) if prev else pulses,seq(q),J if prev else S,J,
                 (not prev or good(source)) and good(q),input_branch=side,cell_JJ=1 if i==2 else 2,
                 load=r.input[r.ins[j][1] if i<2 else dest],upstream=r.ins[j][0],route_depth=i+1)
            prev=k
        direct=dest==r.ins[r.t1['B',1]][0]
        k=phase(r.t1['B',1])
        nxt=w.ph(k)
        end=k if direct else dest
        vals=seq(nxt) if direct else presence(last)
        link(r,'JTL_EVENTS','sJTL_J1' if direct else 'sJTL_CB',prev,end,seq(q),vals,J,J if direct else V,
             good(q) and (good(nxt) if direct else unit(last,len(times(q)))),input_branch=side,load=r.input[dest])
        if direct:
            link(r,'JTL_EVENTS','SOURCE_J1',src,k,pulses,seq(nxt),S,J,
                 good(nxt) and all(good(w.ph(s)) and len(times(w.ph(s)))==len(pulses) for s in stages),
                 input_branch=side,route_depth=3)
    assert dest==r.ins[r.t1['B',1]][0] or any(r.ins[y][0]==dest for y in r.output[r.ins[r.t1['B',1]][0]])
    return dest

def ct(r):
    a=r.m['theory']
    short=r.m['stop_ps']==350
    t=a['data_ps']
    c=a.get('carry_ps',[])
    assert any(x['phase']=='COUNT' for x in r.plan)
    u,v=(165,330) if short else (460,650)
    preset=(75,150,50) if short else (180,400,140)
    r.set('B',1,'COUNT',min(t+c),1)
    for slot,l,h,pre,ds,cs in [('preset',*preset,a['preset_ps'],[]),('formal',u,v,150 if short else 400,t,c)]:
        r.set('B',1,'COUNT' if slot=='formal' else 'PRESET',min(ds+cs) if ds+cs else NA,1)
        w=r.win(l,h,(pre,l),slot)
        drivers={}
        for side,sources in [('D',ds),('C',cs)]:
            node=drive(r,w,side,sources)
            if node:drivers['Data' if side=='D' else 'Carry']=node
        # Signed phase histories include idle inputs and the complete measured downstream chain.
        for name in r.sig:
            if name.startswith('P('):w.ph(name[2:-1])
        for bit in (1,2):
            if ('B',bit) not in r.t1:continue
            x=r.t1['B',bit]
            r.context['bit']=bit
            goal=(a['s'] if bit==1 else 0) if slot=='preset' else a.get('count_B1',a.get('count_state')) if bit==1 else a.get('count_B2',a.get('count_end_B2_expected',a.get('carry_count',U)))
            last=(165 if short else 460) if slot=='preset' else (340 if short else 780)
            st=r.state(current(x),l,last,target=goal,tail=(15 if short else 60) if slot=='preset' else (40 if short else 60))
            r.add('T1_STATE_TRANSITIONS','CT_L9',NA,current(x),l,st['settled_ps'],'WINDOW_START','BAND_HELD',ST,**st)
            states=st['initial_state'],st['final_state']
            route(r,w,'B',bit,*states)
            if bit==1:
                # Shared nodes carry no intrinsic branch identity.
                distinct=len(set(drivers.values()))==len(drivers)
                assigned=drivers if distinct else {'Shared':r.ins[x][0]}
                receive(r,w,'B',bit,states,assigned,len(ds)+len(cs)>1)
                sv=r.hist.get('data_peaks_ps')
                if slot=='formal' and isinstance(sv,list) and 'Data' in drivers:
                    measured=peaks(w.v(drivers['Data']))
                    if measured==sv:r.checks['historical_peak_agreement']+=1
            else:
                chain,_=r.route(r.ins[r.t1['B',1]][3])
                receive(r,w,'B',bit,states,{'Carry':r.ins[chain[-1]][0]},len(ds+cs)>2)
    if short:
        for bit in (1,2):
            if ('B',bit) in r.t1:
                x=r.t1['B',bit]
                r.set('B',1,'QUIET',NA,bit)
                for op,pin in [('READ',r.ins[x][1])]+[(op,'LB_'+op+'_D2_B'+str(bit)) for op in ('SHIFT','DONE')]+[('SAMPLE','LB_SAMPLE_RESULT_B'+str(bit))]:
                    if voltage(pin) not in r.sig:continue
                    z=w.v(pin)
                    r.add('CONTROL_DISTRIBUTION_EVENTS',op+'_QUIET',r.control(pin)[0],pin,NA,peak(z),NA,V,status(z),
                          expected_count=0,activity=presence(z),signed_area_phi0=flux(z))
    else:
        from arrays import readbit
        for bit in (1,2):
            if ('B',bit) not in r.t1:continue
            r.set('B',1,'READ',800,bit)
            readbit(r,'B',bit,800,930)
