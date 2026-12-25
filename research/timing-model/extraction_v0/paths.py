"""Measured stage pairs. A phase pair is not a downstream digital verdict."""
from native import *

def link(r,table,label,src,dst,a,b,sm,tm,proof,**kw):
    # Preserve ambiguous candidates once. Never use a nominal flight time to choose.
    aa,bb=[x if isinstance(x,list) else [] for x in (a,b)]
    good_order=(len(aa)==len(bb)>0 and all(x<y for x,y in zip(aa,bb))
                and all(x<y for x,y in zip(aa,aa[1:])) and all(x<y for x,y in zip(bb,bb[1:])))
    is_v=V in (sm,tm)
    if NP in (a,b):st=NP
    elif proof and good_order:st=OK
    elif is_v and (len(aa)<=1 and len(bb)<=1) and (not aa or not bb or good_order):st=VO
    else:st=AMB
    pairs=zip(aa,bb) if good_order and st in (OK,VO) else [(scalar(aa) if a!=NP else NP,U if b!=NP else NP)]
    for j,(x,y) in enumerate(pairs):
        r.add(table,label,src,dst,x,y,sm,tm,st,source_candidates=a,target_candidates=b,
              previous_event_gap_ps=delta(aa[j-1],x) if j else NA,**kw)

def topology(r):
    for (mod,i),x in sorted(r.t1.items()):
        r.set(mod,NA,'STATIC',NA,i)
        node,clk,su,co=r.ins[x][:4]
        path,end=r.route(co)
        fan=r.output[node]
        cb=[q for q in fan if r.ins[q][-1]=='CB']
        load={n:sorted(r.input[n]+[s[0] for s in r.loads if s[1]==n]) for n in (clk,su,co)}
        r.add('T1_TOPOLOGY','NETLIST',node,x,NA,NA,NA,NA,'STRUCTURAL',ports=r.ins[x][:-1],drivers=fan,
              cb_count=len(cb),cb_inputs={q:r.ins[q][0] for q in cb},shift_cb=[q for q in cb if 'SHIFT' in q],
              route_depth=sum(r.ins[y][-1]=='sJTL' for y in path),carry_path=path,endpoint=end,
              j1_phase_probed='P('+phase(x)+')' in r.sig,loads=load,clock_driver=r.control(clk),
              receiver='12_OHM' if any(z[0]=='RTERM_CLK' for z in r.loads) else pack(r.input[su]))

def route(r,w,mod,i,initial,final):
    x=r.t1[mod,i]
    p=r.ins[x]
    node,co=p[0],p[3]
    a,b=phase(x),phase(x,'B_J11')
    qa,qb=w.ph(a),w.ph(b)
    vi,vc=w.v(node),w.v(co)
    n=times(qa)
    times11=times(qb)
    h=r.t1.get((mod,i+1))
    expected=(initial+len(n))//2 if flag(initial) and good(qa) else U
    consistent=(good(qa) and good(qb) and flag(initial) and final==(initial+len(n))%2 and
                expected==len(times11) and unit(vc,expected))
    trig=[t for j,t in enumerate(n) if flag(initial) and (initial+j)%2==1] if consistent else []
    meta=dict(initial_state=initial,final_state=final,expected_count=expected,
              observed_count=len(times11) if consistent else U,signed_area_phi0=flux(vc),
              j1_candidates=seq(qa),carry_peaks=presence(vc),j11_candidates=seq(qb),
              trigger_pre_state=[r.at(x,t) for t in trig],input_activity=presence(vi))
    link(r,'CARRY_GENERATION_EVENTS','J1_J11',a,b,trig if qa else NP,seq(qb),J,J,consistent,**meta)
    link(r,'CARRY_GENERATION_EVENTS','J11_PORT',b,co,seq(qb),presence(vc),J,V,consistent,**meta)
    if not qa:
        link(r,'CARRY_GENERATION_EVENTS','INPUT_PORT_CARRY',node,co,presence(vi),presence(vc),V,V,False,**meta)
    if not h:return
    path,end=r.route(co)
    assert end==r.ins[h][0],(x,end,h)
    chain=[q for q in path if r.ins[q][-1]=='sJTL']
    cb=path[-1] if path and r.ins[path[-1]][-1]=='CB' else None
    mid=r.ins[cb][0] if cb else end
    vm,ve=w.v(mid),w.v(end)
    k2=phase(h)
    q2=w.ph(k2)
    tt=times(q2) or peaks(ve)
    opts=dict(route_depth=len(chain),path=path,initial_state=initial,final_state=final,
              target_state_before=[r.at(h,t) for t in tt],carry_port_ps=presence(vc),cb_input_ps=presence(vm),
              next_input_ps=presence(ve),next_j1_ps=seq(q2),first_stage=chain[0] if chain else NA,
              first_stage_peaks=presence(w.v(r.ins[chain[0]][1])) if chain else NA,
              last_stage=chain[-1] if chain else NA,signed_area_phi0=flux(vm),input_branch='Carry')
    prev=b;pr=qb
    for j,y in enumerate(chain):
        l=phase(y,'BJ1')
        q=w.ph(l)
        if q or pr:
            link(r,'JTL_EVENTS','J11_sJTL' if not j else 'sJTL_sJTL',prev,l,seq(pr),seq(q),J,J,good(pr) and good(q),
                 step=j+1,cell_JJ=1,**opts)
        prev,pr=l,q
    if pr and chain:
        link(r,'JTL_EVENTS','sJTL_CB',prev,mid,seq(pr),presence(vm),J,V,good(pr) and unit(vm,len(times(pr))),**opts)
    if cb:
        for name in ('BJ1','BJ2'):w.ph(phase(cb,name))
    proof=consistent and good(q2) and bool(chain) and all(good(w.ph(phase(y,'BJ1'))) and len(times(w.ph(phase(y,'BJ1'))))==expected for y in chain)
    link(r,'CARRY_ROUTE_EVENTS','PORT_CB',co,mid,presence(vc),presence(vm),V,V,proof and unit(vm,expected),**opts)
    link(r,'CARRY_ROUTE_EVENTS','CB_NEXT',mid,k2 if q2 else end,presence(vm),seq(q2) if q2 else presence(ve),V,J if q2 else V,
         proof and unit(vm,expected) and len(tt)==expected,**opts)
    link(r,'CARRY_ROUTE_EVENTS','INPUT_NEXT',a if qa else node,k2 if q2 else end,
         trig if consistent else seq(qa) if qa else presence(vi),seq(q2) if q2 else presence(ve),
         J if qa else V,J if q2 else V,proof and len(tt)==expected,**opts)
    if proof:
        link(r,'CARRY_ROUTE_EVENTS','J11_NEXT_J1',b,k2,seq(qb),seq(q2),J,J,True,**opts)

def receive(r,w,mod,i,states,branches,collision=False):
    x=r.t1[mod,i]
    node=r.ins[x][0]
    j=phase(x)
    p=w.ph(j)
    v=w.v(node)
    fan=r.output[node]
    cbs={y:{q:seq(w.ph(phase(y,q))) for q in ('BJ1','BJ2')} for y in fan if r.ins[y][-1]=='CB'}
    seen=[]
    opts={}
    for kind,k in branches.items():
        z=w.v(k)
        opts[kind]=dict(node=k,peaks_ps=presence(z),area=flux(z))
        seen.extend((t,kind,k) for t in peaks(z))
    seen.sort()
    prev=r.previous.get(x)
    meta=dict(initial_state=states[0],final_state=states[1],route_inputs=opts,CB_activity=cbs,
              common_peaks=presence(v),signed_area_phi0=flux(v),J1_ps=seq(p),competition_context=collision,
              prior_window_last=prev or NA,ordered_candidates=seen)
    for idx,(t,kind,k) in enumerate(seen):
        predecessor=seen[idx-1] if idx else prev
        before=r.at(x,t)
        one=len(seen)==1 and (not collision) and all(z['peaks_ps']!=NP for z in opts.values())
        target=scalar(times(p)) if p else peak(v)
        cb=next((y for y in cbs if r.ins[y][0]==k),None)
        evidence=(one and good(p) and len(times(p))==1 and unit(w.v(k),1) and unit(v,1) and
                  cb and good(w.ph(phase(cb,'BJ1'))) and len(cbs[cb]['BJ1'])==1)
        match=one and flag(target) and t<target and (p is not None or k!=node)
        r.add('CB_T1_RECEIVE_EVENTS','BRANCH_TO_INPUT',k,j if p else node,t,target if match else U,V,J if p else V,
              OK if evidence and match else VO if match or (k==node and not p and len(seen)==1) else AMB,
              input_branch=kind,pre_activity_state=before,previous_event_gap_ps=delta(predecessor[0],t) if predecessor else NA,
              previous_input=predecessor[1] if predecessor else NA,**meta)
    if seen:r.previous[x]=seen[-1]
    else:
        r.add('CB_T1_RECEIVE_EVENTS','BRANCH_CONTEXT',pack(branches.values()),node,U,U,V,V,
              NP if not branches or any(z['peaks_ps']==NP for z in opts.values()) else AMB,**meta)
    if collision or len(seen)>1 or len(cbs)>1:
        d=opts.get('Data',{}).get('peaks_ps',[])
        c=opts.get('Carry',{}).get('peaks_ps',[])
        r.add('T1_COLLISION_EVENTS','INPUT_CONTEXT',NA,node,NA,NA,NA,V,AMB if len(seen)>1 else NP if any(z['peaks_ps']==NP for z in opts.values()) else VO,
              actual_gaps_ps=[delta(a[0],b[0]) for a,b in zip(seen,seen[1:])],
              delta_CB_ps=delta(d[0],c[0]) if len(d)==len(c)==1 else U,
              delta_J1_ps=delta(*times(p)) if good(p) and len(times(p))==2 else U,**meta)
