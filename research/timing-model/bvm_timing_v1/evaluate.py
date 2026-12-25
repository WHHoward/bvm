"""Event identities use physical bit, branch and ordered ordinal, never nearest predicted time."""
from collections import defaultdict,Counter
from itertools import combinations
from statistics import median
from bvm_timing_v0.history import build_lut
from .calibration import P,valid,ps,support,describe,fit,LOW,B0,route
from .engine import (inputs, infer, interval, gap_interval, completion, gap_keys,
                     event_keys, bucket, receive, combo, N,L,H)

POLICIES=('nominal','U0','U1','U2')


def pairings(x,sim):
    refs={}
    rejects=[]
    for i in range(10):
        for kind in ('Data','Carry','J1'):
            if (kind=='Data' and i>=4) or (kind=='Carry' and not i):continue
            pred=sim['groups'].get((i,kind),[])
            if kind=='J1':
                measured=x['j1'][str(i)]
                reason='NOT_PROBED' if measured is None else '' if x['phase_ok'].get(i) else 'PHASE'
            else:
                if kind=='Data':
                    z=x['columns'][i]
                    measured,area=z['times'],z['area']
                else:
                    measured,area=x['carry'][i-1]
                reason=valid(measured,area)
            if not reason and len(pred)!=len(measured):reason='COUNT_MISMATCH'
            if reason:
                rejects.append(dict(bit=i,kind=kind,reason=reason,predicted=len(pred),
                                    observed=None if measured is None else len(measured)))
            else:
                for e,t in zip(pred,measured):
                    refs[i,kind,e['rank']]=(e,t)
    return refs,rejects


def gaps(sim,refs):
    for i in range(10):
        data=sim['groups'].get((i,'Data'),[])
        carry=sim['groups'].get((i,'Carry'),[])
        for a,b in combinations(data+carry,2):
            u,v=a['input_branch'],b['input_branch']
            x=refs.get((i,u,a['rank']))
            y=refs.get((i,v,b['rank']))
            obs=ps(y[1]-x[1]) if x and y else None
            yield a,b,u+'_'+v,ps(b[N]-a[N]),obs


def train(trainset,stages,fold,strict,baseline=False):
    cases={x['case'] for x in trainset}
    coeff,stats=fit([r for r in stages if r['case'] in cases],fold)
    if baseline:coeff,stats={},[]
    lut=None
    if strict:
        table,bad=build_lut([z for x in trainset for z in x['columns']])
        lut={k:{m:s['offsets_ps'] for m,s in v.items()} for k,v in table.items()}
    cal=dict(fold=fold,training=sorted(cases),coefficients=coeff,lut=lut,
             topology_support=sorted({str(x['network']['carry_depths']) for x in trainset}),
             uncertainty={},residual_stats={})
    for mode in ('B',) if strict else ('A','B'):
        pool=defaultdict(list)
        for x in trainset:
            sim=infer(inputs(x,mode),cal)
            if 'unknown' in sim:continue
            refs,_=pairings(x,sim)
            def add(keys,v):
                for k in keys:pool[k].append(dict(case=x['case'],residual=ps(v)))
            for e,t in refs.values():add(event_keys(e),t-e[N])
            for a,b,k,g,obs in gaps(sim,refs):
                if obs is not None:add(gap_keys(a['target_bit'],k),obs-g)
            last=sim['critical']
            if last and len(x['censored'])<10:
                add(['finish/'+bucket(last['hops'])],x['established']-last[N])
        cal['uncertainty'][mode]={}
        cal['residual_stats'][mode]={}
        for key,group in sorted(pool.items()):
            z=describe([r['residual'] for r in group])
            z['runs']=len({r['case'] for r in group})
            z['supported']=support(group)
            cal['residual_stats'][mode][key]=z
            if z['supported']:
                cal['uncertainty'][mode][key]=[min(0,z['minimum']),max(0,z['maximum'])]
    return cal,stats


def local_estimate(r,cal):
    i=r['bit']
    branch=r['branch']
    key=cal['coefficients']
    rx=receive(key,r['state'],branch)[0] if i else P['params']['CT15']['value'][r['state']]
    if r['stage']=='CB_J1':return rx
    if r['stage'] not in ('CB_NEXT_CB','J1_NEXT_CB'):return None
    dt,_=combo(key,i,branch,r['depth'])
    if dt is None:dt=ps(6+route(r['depth'],P)+(rx if i==0 else 0))
    if i==0:return dt
    return ps(dt+(rx if r['stage']=='CB_NEXT_CB' else 0))


def key_for(x):
    return dict(case=x['case'],module=x['module'],start=x['source'],family=x['family'])


def gap_label(lo,hi):
    return 0 if lo<=0<=hi else min(abs(lo),abs(hi))


def assess(x,cal,mode,version):
    cfg=inputs(x,mode)
    if cal['lut'] is not None and str(cfg['carry_depths']) not in cal['topology_support']:
        return {'unknown':'unsupported route vector'}
    sim=infer(cfg,cal)
    if 'unknown' in sim:return sim
    refs,reject=pairings(x,sim)
    s=sim['res']['summary']
    model=cal['uncertainty'].get(mode,{})
    expected=x['initial']+x['expected']-x['expected_initial']
    assert s['untruncated']==expected
    last=sim['critical']
    hops=last['hops'] if last else 0
    meta=dict(**key_for(x),fold=cal['fold'],mode=mode,version=version)
    rec=dict(**meta,initial=x['initial'],expected_initial=x['expected_initial'],ideal=s['ideal_result'],
             local_target=expected,sequence_target=x['expected'],observed=x['observed'],
             local_error=x['observed']!=expected,sequence_error=x['observed']!=x['expected'],
             inherited=x['initial']!=x['expected_initial'],last_J1=s['last_j1_ps'],guard=s['guard_ps'],
             ready=s['ready_ps'],band=x['established'],censored=len(x['censored'])==10,
             ready_error=ps(s['ready_ps']-x['established']),hops=hops,
             critical_bit=last['target_bit'] if last else None,depth_chain=last['chain'] if last else [],
             read_pin=x['first_pin'],predicted_pin=s['read_pin_ps'],physical_prediction='UNKNOWN')
    signed=[]
    for a,b,k,g,obs in gaps(sim,refs):
        row=dict(**meta,bit=a['target_bit'],kind=k,first=a['rank'],second=b['rank'],
                 first_id=a['event_id'],second_id=b['event_id'],predicted=g,observed=obs,
                 residual=ps(obs-g) if obs is not None else None,
                 same_cb=k!='Data_Carry',screen='CROSS' if k=='Data_Carry' else 'SAME_CB_UNCALIBRATED')
        for policy in POLICIES:
            lo,hi,src=gap_interval(a,b,k,policy,model)
            row[policy+'_lo'],row[policy+'_hi']=lo,hi
            row[policy+'_min']=gap_label(lo,hi)
            row[policy+'_order']='ORDER_UNCERTAIN' if lo<=0<=hi else 'ORDERED'
            row[policy+'_source']=src
        signed.append(row)
    for policy in POLICIES:
        lo,hi,source=completion(sim,policy,model)
        rec[policy+'_lo'],rec[policy+'_hi'],rec[policy+'_source']=lo,hi,source
        rec[policy+'_read_margin']=ps((s['read_pin_ps'] if policy=='nominal' else x['read']+P['params']['read']['observed_ps'][0])-hi)
        cross=[r for r in signed if not r['same_cb']]
        rec[policy+'_gap']=min((r[policy+'_min'] for r in cross),default=None)
        rec[policy+'_pairs']=['B%d:D%d/C%d'%(r['bit'],r['first'],r['second']) for r in cross if r[policy+'_min']<8]
    residuals={}
    for ident,(e,t) in refs.items():
        i,k,j=ident
        row=dict(**meta,bit=i,kind=k,ordinal=j,hops=e['hops'],route=e['route_depth'],parameter=e['parameter_id'],
                 load=B0 if i==0 else LOW if i<=3 else 'LOCAL_HIGH_TWO_CB',
                 predicted=e[N],observed=t,residual=ps(t-e[N]))
        for policy in POLICIES:
            lo,hi,src=interval(e,policy,model)
            row[policy+'_lo'],row[policy+'_hi'],row[policy+'_source']=lo,hi,src
        residuals[ident]=row
    return dict(summary=rec,events=residuals,gaps=signed,skip=reject,sim=sim)
