"""Array, standalone reducer and pipelined per-module operation windows."""
from paths import *

def ctrl(r,w,pin,op):
    node,route0=r.control(pin)
    a=w.v(pin)
    z=w.v(node)
    y=r.sig.get(voltage(pin))
    k=np.flatnonzero(y[w.s]>=.00060) if y is not None else []
    t60=float(w.ps[k[0]]) if len(k) else NP if y is None else U
    r.add('CONTROL_DISTRIBUTION_EVENTS',op,node,pin,w.l,peak(a),S,V,status(a),path=route0,
          source_activity=presence(z),start_ps=marker(a),first_060_ps=t60,pin_peaks=presence(a),
          signed_area_phi0=flux(a),trigger_to_start_ps=delta(w.l,marker(a)),trigger_to_060_ps=delta(w.l,t60))
    return a,t60

def readbit(r,mod,i,t,h,chain=NA):
    w=r.win(t,h)
    x=r.t1[mod,i]
    node,pin,su,co=r.ins[x][:4]
    v,threshold=ctrl(r,w,pin,'READ')
    edge=marker(v)
    st=r.state(current(x),edge if flag(edge) else t,h,target=0)
    start=st['initial_state']
    clear=st['target_held_from_ps'] if start==1 and st['target_held'] else NA if start==0 else U
    r.add('T1_STATE_TRANSITIONS','READ_CLEAR',pin,current(x),edge,clear,'V_START','BAND_HELD',ST,**st)
    path,end=r.route(su)
    q=w.v(su)
    downstream=w.v(end)
    r.add('READ_EVENTS','READ',r.control(pin)[0],pin,t,peak(v),S,V,status(v),initial_state=start,final_state=st['final_state'],
          read_start_ps=edge,read_060_ps=threshold,pin_candidates=presence(v),sum_node=su,sum_peaks=presence(q),
          downstream_node=end,receiver=r.input[end],receiver_peaks=presence(downstream),sum_area=flux(q),
          signed_area_phi0=flux(downstream),pin_peak_to_SUM_peak_ps=delta(peak(v),peak(q)),
          pin_peak_to_receiver_peak_ps=delta(peak(v),peak(downstream)),clear_ps=clear,
          pin_peak_to_clear_ps=delta(peak(v),clear),count_held_to_pin_start_ps=delta(chain,edge) if chain!=NA else NA,
          expected_count=start,storage_read_pre_uA=moments(r.sig[current(x)][r.span((edge if flag(edge) else t)-1,edge if flag(edge) else t)]*1e6))

def samples(r,mod,i,op,t,h):
    w=r.win(t,h)
    if r.c.startswith('A1'):
        ff=f'XD{mod}_B{i}'
        d2=None
    else:
        x=r.t1[mod,i]
        buf=r.child(r.ins[x][2],'jtl2')
        d2=r.child(r.ins[buf][1],'D2FF_FIG11_PROTO')
        d=r.ins[d2]
        ff=r.child(r.ins[r.child(d[4],'jtl2')][1],'THmitll_DFF')
    a=r.ins[ff]
    if op=='SAMPLE':
        table='RESULT_SAMPLE_EVENTS'
        pin,port=a[1:3]
        sig=current(ff,3)
        idx=4
    else:
        shift=op=='SHIFT'
        table='D2FF_SHIFT_EVENTS' if shift else 'D2FF_DONE_EVENTS'
        pin,port=d[1 if shift else 2],d[3 if shift else 4]
        sig=current(d2,7)
        idx=2
    pin_v,_=ctrl(r,w,pin,op)
    v=w.v(port)
    path,end=r.route(port)
    after=w.v(end)
    source_state=r.state(sig,t,h,idx,target=0)
    transfer=r.ins[path[-1]][0] if path and r.ins[path[-1]][-1]=='CB' else end
    vm=w.v(transfer)
    receiver=r.child(end,'T1')
    to=current(receiver) if receiver else current(ff,3) if op=='DONE' else None
    dest_state=r.state(to,t,h,0 if receiver else 4) if to else {}
    r.add(table,op,pin,port,peak(pin_v),peak(v),V,V,status(v),control_pin_ps=presence(pin_v),output_ps=presence(v),
          signed_area_phi0=flux(v),downstream=end,receivers=r.input[end],path=path,pre_CB=transfer,
          pre_CB_activity=presence(vm),received_ps=presence(after),received_phi0=flux(after),
          pin_to_pre_CB_ps=delta(peak(pin_v),peak(vm)),pin_to_destination_ps=delta(peak(pin_v),peak(after)),
          expected_count=source_state['initial_state'],initial_state=source_state['initial_state'],
          final_state=source_state['final_state'],source_state=source_state,destination_state=dest_state or NA,
          target_storage=to or NA,target_settled_ps=dest_state.get('settled_ps',NA))

def column(r,w,mod,b,mask,weights):
    prefix='L'+mod+'_' if mod!='Local' else ''
    target=r.ins[r.t1[mod,b]][0]
    tail=prefix+f'LINK_3_C{b}'
    extra,end=r.route(tail)
    assert end==target and r.ins[extra[-1]][-1]=='CB'
    actual=r.ins[extra[-1]][0]
    lv=w.v(tail)
    av=w.v(actual)
    bits=[(z>>b)&1 for z in weights]
    expected=sum(v*int(sel) for v,sel in zip(bits,mask))
    depths=[]
    cells=[]
    for j in range(4):
        cell='X'+prefix+f'BVM_R{j}C{b}'
        wl,bl,se,sl,kind=r.ins[cell]
        assert kind=='BVM'
        qb=r.child(sl,'BQ')
        out=r.ins[qb][1]
        stages,next_node=r.route(out)
        assert stages and r.ins[stages[-1]][-1]=='CB'
        depth=sum(r.ins[x][-1]=='sJTL' for x in stages)
        depths.append(depth)
        cells.append((cell,qb,se,sl,out,stages,next_node))
    assert all(cells[j][-1]==cells[j+1][4] for j in range(3))
    depths[-1]-=sum(r.ins[x][-1]=='sJTL' for x in extra)
    assert r.ins[cells[-1][-2][depths[-1]-1]][1]==tail
    assert cells[-1][-2][depths[-1]:]==extra
    context=dict(column=b,row_mask=mask,weight_bits=pack(bits),expected_count=expected,
                 local_sjtl=depths,extra_sjtl=len(extra)-1,tail_node=tail,actual_CB=actual,tail_is_CB=tail==actual,
                 post_tail_path=extra,row_assignment=U,observed_count=U)
    r.add('ARRAY_COLUMN_CONTEXT','COUNT_TO_TAIL','COUNT',tail,w.l,peak(lv),S,V,status(lv),**context,
          signed_area_phi0=flux(lv),activities=presence(lv),gaps_ps=lv['activity_gaps_ps'] if lv else NP,
          last_peak_ps=peaks(lv)[-1] if peaks(lv) else U,last_end_ps=lv['segments'][-1][1] if peaks(lv) else U,
          CB_activity=presence(av),CB_area=flux(av),window_end_ps=w.h)
    for name,q in [(tail,lv)]+([(actual,av)] if tail!=actual else []):
        for k,(lo,hi,p,v,area0) in enumerate(q['segments'] if q else []):
            r.add('ARRAY_COLUMN_EVENTS','COUNT_TO_ACTIVITY','COUNT',name,w.l,p,S,V,VO,**context,
                  start_ps=lo,end_ps=hi,max_mV=v,signed_area_phi0=area0,slot_phi0=flux(q),
                  previous_event_gap_ps=delta(peaks(q)[k-1],p) if k else NA)
    for j,(cell,qb,se,sl,out,path,next_node) in enumerate(cells):
        active=mask[j]=='1'
        src=next(y[0] for y in r.sources if y[2]==se)
        inj=r.sig.get('I('+src+')')
        sense=r.sig.get('I(L_M2|'+cell+')')
        l3=r.sig.get(current(qb,3))
        port=w.v(out)
        intermediate=w.v(sl)
        bj=w.ph(phase(qb,'BJ3'))
        to=phase(qb,'BJ3') if bj else out
        point=scalar(times(bj)) if bj else peak(port) if j==0 else U
        # Only row zero has a private merge voltage. Other rows share it with the preceding CB.
        r.add('BVM_QB_EVENTS','SE_TO_QB',src,to,w.l if active else NA,point,S,J if bj else V,
              AMB if bj or j and port else status(port),row=j,column=b,cell=cell,qb=qb,
              input_branch=se,weight_bit=bits[j],selected=active,expected_count=int(active)*bits[j],
              BVM_probe='I(L_M2|'+cell+')',BVM_before_uA=moments(sense[r.span(w.l-5,w.l)]*1e6) if sense is not None else NP,
              BVM_end_uA=moments(sense[r.span(w.h-5,w.h)]*1e6) if sense is not None else NP,
              SE_max_uA=float(inj[w.s].max()*1e6) if inj is not None else NP,
              BVM_JJ_ps=NP,QB_input=sl,QB_input_activity=presence(intermediate),QB_phase_ps=seq(bj),
              merge_node=out,merge_shared=j!=0,merge_activity=presence(port),signed_area_phi0=flux(port),
              QB_L3_uA=moments(l3[w.s]*1e6) if l3 is not None else NP,
              QB_L3_max_ps=float(w.ps[l3[w.s].argmax()]) if l3 is not None else NP,
              QB_L3_min_ps=float(w.ps[l3[w.s].argmin()]) if l3 is not None else NP,path=path,observed_count=U)
    return expected<<b

def branches(r,mod,i):
    x=r.t1[mod,i]
    node=r.ins[x][0]
    arms={}
    for q in r.output[node]:
        a=r.ins[q]
        if a[-1]!='CB':continue
        if 'CARRY' in q:key='Carry'
        elif 'SHIFT' in q:key='Shift'
        elif mod=='Reducer':key='A' if a[0].startswith('A_') else 'B'
        else:key='Data'
        assert key not in arms
        arms[key]=a[0]
    return arms

def chain(r,mod,t,h,target,op,mask=None,weight=None):
    is_count=op=='PLANE_COUNT'
    width=11 if mod=='Reducer' else 10
    nominal=r.win(t,h)
    ready=[]
    expected=[]
    before=[]
    final=[]
    source_boundary=[]
    pins=[]
    last=[]
    if is_count:
        inc=sum(column(r,nominal,mod,i,mask,weight) for i in range(4))
    for i in range(width):
        r.context['bit']=i
        x=r.t1[mod,i]
        node,pin,_,co=r.ins[x][:4]
        read=marker(r.win(h,h+70).v(pin)) if is_count else NA
        end=read if flag(read) else h
        w=r.win(t,end)
        bit=target>>i&1
        st=r.state(current(x),t,end,target=bit,tail=1 if is_count else 5)
        a=st['initial_state'];b=st['final_state']
        before.append(a);final.append(b)
        ready.append(st['settled_ps'])
        expected.append(st['target_held_from_ps'])
        edge=state(band(r.sig[current(x)][r.span(h-.01,h)]*1e6))
        source_boundary.append(edge)
        pins.append(read)
        inp=w.v(node);carry=w.v(co)
        last.append([peaks(v)[-1] if peaks(v) else U if v else NP for v in (inp,carry)])
        r.add('T1_STATE_TRANSITIONS','L9_'+op,op,current(x),t,st['settled_ps'],S,'BAND_HELD',ST,
              last_input_ps=last[-1][0],last_carry_ps=last[-1][1],pin_start_ps=read,
              at_source_boundary=edge,source_boundary_ps=h,**st)
        arms=branches(r,mod,i)
        receive(r,w,mod,i,(a,b),arms)
        route(r,w,mod,i,a,b)
    if is_count:
        r.context['bit']=NA
        established=max(expected) if all(map(flag,expected)) else U
        known=[e for e in pins if flag(e)]
        first=min(known) if len(known)==width else U
        actual=max(ready) if all(map(flag,ready)) else U
        assert 0<=target-inc<1024
        r.add('COUNT_WINDOWS','COUNT_TO_HELD',op,'L9[0:9]',t,established,S,'CHAIN_HELD',
              ST if flag(established) else AMB,initial_state=number(before),expected_initial=target-inc,
              plane_sum=inc,mask=mask,expected_state=target,final_state=number(final),final_bits_LSB=final,
              comparison='UNKNOWN' if not flag(number(final)) else 'MATCH' if number(final)==target else 'DIFFERENT',
              actual_held_ps=actual,expected_held_ps=established,source_boundary_state=number(source_boundary),
              actual_per_bit_ps=ready,target_per_bit_ps=expected,read_source_ps=h,
              first_pin_ps=first,margin_to_first_pin_ps=delta(established,first),last_input_carry_ps=last,
              measurement_note='Last 1 ps per bit before pin onset. Censored at COUNT start if unchanged.')
        return established

def arrays(r):
    local=sorted({m for m,i in r.t1 if m!='Reducer'})
    m=r.m
    weights=m.get('weights')
    if r.c=='M207_T200':
        z=list(csv.DictReader(location(r.a,'WRITE_INDEX.csv').read_text().splitlines()))[-1]
        weights=[int(k[::-1],2) for k in z['expected_W_R0_to_R3'].split('/')]
    if local==['Local']:weights=[weights]
    r.weights=weights
    held={}
    for row in r.plan:
        t=float(row['source_start_ps'])
        h=float(row.get('next_related_ps') or row['end_ps_exclusive'])
        tx=row.get('transaction') or row.get('sample_id') or row.get('group_id') or 1
        op=row['operation']
        action=row.get('action','')
        who=row.get('module','')
        if op=='COUNT' and action=='LOAD_AB':
            for side in 'AB':
                for i in range(10):
                    r.set(side,tx,'LOAD',t,i)
                    x=f'XD{side}_B{i}'
                    pin=r.ins[x][0]
                    ctrl(r,r.win(t,h),pin,'LOAD')
            continue
        if op=='READ' or op=='SAMPLE' and (who=='Reducer' or not who and 'Local' not in local):
            if op=='SAMPLE':
                target=int(row.get('expected_REDUCER') or row['expected_T1'])
                r.set('Reducer',tx,action,t)
                chain(r,'Reducer',t,h,target,action)
            else:
                for i in range(11):
                    r.set('Reducer',tx,'REDUCE_READ',t,i)
                    readbit(r,'Reducer',i,t,h)
            if who or op=='READ':continue
        if who:mods=[who[-1]]
        elif op=='SAMPLE' and not 'Local' in local:mods=[action[-1]]
        else:mods=local
        for mod in mods:
            prefix=mod+'_' if not who and mod!='Local' else ''
            r.set(mod,tx,op,t,plane=row.get('plane') or row.get('role',NA))
            if op in ('PLANE_COUNT','SHIFT'):
                target=int(row['expected_'+prefix+'T1'+('_decimal' if mod=='Local' else '')])
                mask=row.get(prefix+'SE_R0_to_R3') or row.get('row_SE_mask_R0_to_R3')
                value=chain(r,mod,t,h,target,op,mask,weights[local.index(mod)])
                if op=='PLANE_COUNT':held[mod]=value
            if op in ('READ_T1','SHIFT','DONE','SAMPLE'):
                for i in range(10):
                    r.context['bit']=i
                    if op=='READ_T1':readbit(r,mod,i,t,h,held.get(mod,U))
                    else:samples(r,mod,i,op,t,h)
        r.windows.clear()
