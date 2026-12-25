"""Fold-local training, joint comparisons and read-only evidence summaries."""
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
import hashlib
import csv
import json
import argparse
from statistics import mean
from bvm_timing_v0.validation import put,stats
from .calibration import database,stages,route_controls,BASE,P,ps,describe,DB,quantile,shift_controls
from .evaluate import train,assess,key_for,local_estimate,POLICIES,bucket,N
from .engine import B0,LOW,HIGH

HERE=Path(__file__).parent


def save(out,k,obj):
    (out/(k+'.json')).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n')


def partitions(xs):
    yield 'replay',xs,xs,False
    for a,b in [('LONG9','LONG10'),('LONG10','LONG9')]:
        trainset=[x for x in xs if x['family']==a]
        test=[x for x in xs if x['family']==b]
        assert {x['case'] for x in trainset}.isdisjoint(x['case'] for x in test)
        for kind in ['conditional','strict']:
            yield kind+'_'+a+'_to_'+b,trainset,test,kind=='strict'


def decompose(x,result,stage,cal):
    if stage['excluded']!='NO':return
    estimate=local_estimate(stage,cal)
    if estimate is None:return
    sim=result['sim']
    i=stage['bit']
    r=dict(**stage,fold=cal['fold'],version=result['summary']['version'],mode=result['summary']['mode'],
           estimated_local=estimate,local_error=ps(estimate-stage['observed']),
           residual=ps(stage['observed']-estimate),pair_status='ORDER_OR_COUNT_UNRESOLVED')
    # Separate upstream and local contributions only when the simulated parent is the same branch/ordinal.
    root=x['columns'][i]['times'] if stage['branch']=='Data' else x['carry'][i-1][0]
    rank=root.index(stage['input_ps'])
    source=result['events'].get((i,stage['branch'],rank))
    if not source:return r
    seq=sorted([e for k in ('Data','Carry') for e in sim['groups'].get((i,k),[])],key=lambda e:(e[N],e['event_id']))
    if stage['ordinal']>=len(seq):return r
    parent=seq[stage['ordinal']]
    if parent[N]!=source['predicted'] or parent['input_branch']!=stage['branch']:return r
    if stage['stage']=='CB_J1':
        dst=result['events'].get((i,'J1',stage['ordinal']))
    else:
        dst=result['events'].get((i+1,'Carry',stage['carry_index']))
        if stage['stage']=='J1_NEXT_CB':
            source=result['events'].get((i,'J1',stage['ordinal']))
    if not source or not dst:return r
    calculated=ps(dst['predicted']-source['predicted'])
    if calculated!=estimate:return r
    up=ps(source['predicted']-source['observed'])
    total=ps(dst['predicted']-dst['observed'])
    assert abs(total-up-r['local_error'])<.00001
    r.update(upstream_error=up,cumulative_error=total,pair_status='ALIGNED')
    return r


def intervals(rows,group):
    out=[]
    for key,g in groupby(rows,group):
        for p in POLICIES:
            covered=[a[p+'_lo']<=a['observed']<=a[p+'_hi'] for a in g]
            widths=[a[p+'_hi']-a[p+'_lo'] for a in g]
            out.append(dict(**key,policy=p,coverage=ps(mean(covered)),mean_width=ps(mean(widths)),
                            fallbacks=sum(a[p+'_source']=='U0_FALLBACK' for a in g),
                            **stats([ps(a['predicted']-a['observed']) for a in g])))
    return out


def groupby(rows,fields):
    groups=defaultdict(list)
    for r in rows:
        groups[tuple(r[k] for k in fields)].append(r)
    for key,items in sorted(groups.items()):
        yield dict(zip(fields,key)),items


def risk(counts):
    matrix=[]
    missed=[]
    for key,g in groupby(counts,['fold','version','mode']):
        for basis in ('local','sequence'):
            for p in POLICIES:
                for limit in (5,6,8,10):
                    q=Counter()
                    for row in g:
                        if row.get('unknown'):
                            q['unknown']+=1
                            continue
                        gap=row[p+'_gap']
                        flag=gap is not None and gap<limit
                        err=row[basis+'_error']
                        q[('failure' if err else 'correct')+('_flag' if flag else '_no_flag')]+=1
                        q['read_flags']+=row[p+'_read_margin']<0
                        if err and not flag:
                            missed.append(dict(**key,basis=basis,policy=p,limit=limit,case=row['case'],
                                               module=row['module'],start=row['start'],initial=row['initial'],
                                               observed=row['observed'],inherited=row['inherited'],gap=gap))
                    matrix.append(dict(**key,basis=basis,policy=p,limit=limit,
                              **{z:q[z] for z in ['correct_no_flag','correct_flag','failure_flag',
                                                  'failure_no_flag','unknown','read_flags']}))
    return matrix,missed


def comparison(events):
    out=[]
    for key,g in groupby(events,['fold','mode','kind']):
        def identity(e):
            return (e['case'],e['start'],e['module'],e['bit'],e['ordinal'])
        pools=[{identity(e):e for e in g if e['version']==version} for version in ('V0','V1')]
        common=set(pools[0]) & set(pools[1])
        row=dict(**key,V0_n=len(pools[0]),V1_n=len(pools[1]),common=len(common))
        for v,items in zip(['V0','V1'],pools):
            if common:
                row.update({v+'_'+k:u for k,u in stats([ps(-items[j]['residual']) for j in sorted(common)]).items() if k!='n'})
        out.append(row)
    return out


def schemes(counts):
    out=[]
    for key,rows in groupby([z for z in counts if z['fold']=='replay' and z['case'].startswith('TS')],
                            ['family','version','mode','case']):
        measured=max(rows,key=lambda r:r['band']-r['start'])
        times=[ps(r['ready']-r['start']) for r in rows]
        actual=[ps(r['band']-r['start']) for r in rows]
        slow=[r for r,t in zip(rows,times) if t==max(times)]
        out.append(dict(**key,observed=max(actual),predicted=max(times),last_J1=ps(max(times)-5),
                        error=ps(max(times)-max(actual)),actual_slowest=[r['module']+str(r['start']) for r,t in zip(rows,actual) if t==max(actual)],
                        predicted_slowest=[r['module']+str(r['start']) for r in slow],
                        same_slowest=any(ps(r['band']-r['start'])==max(actual) for r in slow),
                        median_ready=quantile(times,.5),p95_ready=quantile(times,.95),
                        median_actual=quantile(actual,.5),p95_actual=quantile(actual,.95)))
    diffs=[]
    for key,g in groupby(out,['family','version','mode']):
        for a,b in combinations(g,2):
            u=ps(b['predicted']-a['predicted'])
            v=ps(b['observed']-a['observed'])
            diffs.append(dict(**key,first=a['case'],second=b['case'],predicted_delta=u,observed_delta=v,
                              delta_error=ps(u-v),order_agrees=(u*v>0 or u==v==0)))
    return out,diffs


def run(out):
    out.mkdir(parents=True,exist_ok=False)
    data,loads=database()
    xs=data['counts']
    index={tuple(key_for(x).values()):stages(x) for x in xs}
    samples=[z for records in index.values() for z in records]
    splits=[]
    params=[]
    use=Counter()
    configurations={}
    uncertainty={}
    counts=[]
    resids=[]
    gaps=[]
    decomp=[]
    skipped=[]
    bits=[]
    critical=[]
    flags=[]
    for fold,tr,te,strict in partitions(xs):
        for c in sorted({x['case'] for x in xs}):
            r=data['runs'][c]
            splits.append(dict(fold=fold,case=c,train=c in {x['case'] for x in tr},
                         evaluate=c in {x['case'] for x in te},array='train_only' if strict else 'joint_V0',
                         **{k:v for k,v in r.items() if k!='input_sequence'}))
        for version in ('V0','V1'):
            cal,meta=train(tr,samples,fold,strict,version=='V0')
            params.extend(meta)
            key=fold+'_'+version
            configurations[key]={k:v for k,v in cal.items() if k not in ('uncertainty','residual_stats')}
            uncertainty[key]=cal['residual_stats']
            for x in te:
                for mode in ('B',) if strict else ('A','B'):
                    tag=dict(**key_for(x),fold=fold,version=version,mode=mode)
                    z=assess(x,cal,mode,version)
                    if 'unknown' in z:
                        counts.append(dict(**tag,unknown=z['unknown']))
                        skipped.append(dict(**tag,reason=z['unknown'],kind='COUNT'))
                        continue
                    rec=z['summary']
                    counts.append(rec)
                    gaps.extend(z['gaps'])
                    resids.extend(z['events'].values())
                    skipped.extend(dict(**tag,**e) for e in z['skip'])
                    if not rec['censored']:
                        r=dict(**tag,bit='chain',ordinal=0,kind='Ready_vs_band',predicted=rec['ready'],
                               observed=rec['band'],residual=-rec['ready_error'],hops=rec['hops'])
                        for pol in POLICIES:
                            for suffix in ('_lo','_hi','_source'):r[pol+suffix]=rec[pol+suffix]
                        resids.append(r)
                    for r in index[tuple(key_for(x).values())]:
                        d=decompose(x,z,r,cal)
                        if d:decomp.append(d)
                    sim=z['sim']
                    for e in sim['events'].values():
                        use[fold,version,mode,e['parameter_id'],e['evidence_level']]+=1
                    for i in range(10):
                        if fold!='replay':continue
                        arr=sim['groups'].get((i,'Carry'),[])
                        actual=x['carry'][i-1][0] if i else []
                        bits.append(dict(**tag,bit=i,cb_count=x['network']['cb_counts'][i],
                            observed=actual,predicted=[e[N] for e in arr],matched=sum((i,'Carry',j) in z['events'] for j in range(len(arr))),
                            j1=[e[N] for e in sim['groups'].get((i,'J1'),[])],obs_j1=x['j1'][str(i)]))
                    if fold=='replay' and (rec['local_error'] or (x['module']=='B' and x['source'] in (800,1880) and x['case'].startswith(('TS07','A5_LONG10')))):
                        for g in z['gaps']:
                            if g['kind']=='Data_Carry':
                                flags.append(g)
                        ev=sim['critical']
                        while ev:
                            row=dict(**tag,id=ev['event_id'],parent=ev['parent_event_id'],type=ev['event_type'],
                                     bit=ev['target_bit'],predicted=ev[N],parameter=ev['parameter_id'])
                            label={'T1_INPUT':'J1','DATA_CB_ARRIVAL':'Data','CARRY_CB_ARRIVAL':'Carry'}.get(ev['event_type'])
                            if label:
                                obs=z['events'].get((ev['target_bit'],label,ev['rank']))
                                if obs:row.update(observed=obs['observed'],error=ps(-obs['residual']))
                            critical.append(row)
                            ev=sim['events'].get(ev['parent_event_id'])
    matrix,missed=risk(counts)
    common=comparison(resids)
    summary=intervals(resids,['fold','mode','version','kind'])
    byroute=intervals([e for e in resids if e['kind']=='Carry'],['fold','mode','version','bit','route'])
    gsummary=intervals([e for e in gaps if e['observed'] is not None],['fold','mode','version','kind','bit'])
    paths=intervals([e for e in resids if e['kind']=='Ready_vs_band'],['fold','version','mode','hops'])
    stagesummary=[]
    for tag,g in groupby(decomp,['fold','version','stage','bit','depth','branch','state','density','mode']):
        stagesummary.append(dict(**tag,**stats([r['local_error'] for r in g])))
    plans,diffs=schemes(counts)
    selected=[q for q in counts if not q.get('unknown') and (q['local_error'] or
             (q['case'].startswith(('A5_LONG10','TS07')) and q['module']=='B' and q['start'] in (800,1880)))]
    worst=[]
    for _,g in groupby(resids,['fold','mode','version','kind']):
        worst.extend(sorted(g,key=lambda z:-abs(z['residual']))[:4])
    component=[]
    for key,g in groupby([r for r in decomp if r['pair_status']=='ALIGNED'],['fold','version','mode','stage','bit']):
        component.append(dict(**key,n=len(g),upstream=ps(mean(r['upstream_error'] for r in g)),
                     local=ps(mean(r['local_error'] for r in g)),total=ps(mean(r['cumulative_error'] for r in g))))
    raw_band=[]
    for key,g in groupby([r for r in counts if not r.get('unknown') and not r['censored']],['fold','version','mode']):
        for p in POLICIES:
            raw_band.append(dict(**key,policy=p,n=len(g),
                before_guard_coverage=ps(mean(ps(r[p+'_lo']-r['guard'])<=r['band']<=ps(r[p+'_hi']-r['guard']) for r in g)),
                guarded_coverage=ps(mean(r[p+'_lo']<=r['band']<=r[p+'_hi'] for r in g)),
                mean_width=ps(mean(r[p+'_hi']-r[p+'_lo'] for r in g)),
                upper_contains=ps(mean(r['band']<=r[p+'_hi'] for r in g))))
    tables=dict(BAND_COVERAGE=raw_band,SHIFT_DIAGNOSTIC=shift_controls(data),
        ERROR_COMPONENTS=component,CALIBRATION_EVENTS=samples,DELAY_DECOMPOSITION=decomp,PARAMETER_CANDIDATES=params,
        PARAMETER_USAGE=[dict(fold=f,version=v,mode=m,parameter=k,status=s,events=n)
                         for (f,v,m,k,s),n in sorted(use.items())],
        RESIDUAL_EVENTS=resids,GAP_ERROR_EVENTS=gaps,PATH_ERROR_SUMMARY=paths,
        DATA_SPLIT_MANIFEST=splits,VALIDATION_SUMMARY=summary,V0_V1_COMPARISON=common,
        COUNT_COMPARISON=counts,BIT_COMPARISON=bits,RISK_MATRIX=matrix,MISSES=missed,WORST=worst,
        UNSUPPORTED_CASES=skipped,LOAD_MAP=loads,ROUTE_SUMMARY=byroute,GAP_SUMMARY=gsummary,
        STAGE_SUMMARY=stagesummary,SCHEMES=plans,SCHEME_DIFFERENCES=diffs,
        KEY_CASES=selected,KEY_PAIRS=flags,CRITICAL_PATHS=critical)
    for k,rows in tables.items():put(out/(k+'.csv'),rows)
    exclusions=Counter((r['fold'],r['version'],r['mode'],r['kind'],r['reason']) for r in skipped)
    put(out/'EXCLUSIONS.csv',[dict(fold=f,version=v,mode=m,kind=k,reason=r,n=n)
          for (f,v,m,k,r),n in sorted(exclusions.items())])
    save(out,'parameters_v1_candidate',dict(status='CANDIDATE_ONLY',base=BASE,defaults=P,models=configurations))
    save(out,'UNCERTAINTY_MODELS',uncertainty)
    save(out,'CT_ROUTE_DIAGNOSTIC',route_controls())
    save(out,'EVIDENCE',dict(base=BASE,dataset=P['dataset_commit'],predeclared_plan=hashlib.sha256((HERE/'PLAN.md').read_bytes()).hexdigest(),
         inputs={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [*DB.glob('*.csv'),DB/'TOPOLOGY_MAP.json']},
         counts={k:len(z) for k,z in tables.items()},physical_review='PENDING'))
    from .report import render
    render(out,tables)
    put(out/'FILES.csv',[dict(file=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
                         for p in sorted(out.iterdir()) if p.is_file() and p.name!='FILES.csv'])
    return tables


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=Path,required=True)
    run(parser.parse_args().out)
