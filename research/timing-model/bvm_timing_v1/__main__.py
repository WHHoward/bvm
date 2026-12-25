"""Explicit opt-in replay of a saved fold. No evaluation inputs after constructing cfg."""
import argparse
import json
from pathlib import Path
from .calibration import snapshot
from bvm_timing_v0.validation import put
from .engine import inputs,infer,completion,interval,gap_interval,N
from .evaluate import gaps


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--case',required=True)
    ap.add_argument('--module',required=True,choices=('A','B'))
    ap.add_argument('--start',type=float,required=True)
    ap.add_argument('--model',required=True,help='explicit key such as replay_V1')
    ap.add_argument('--mode',required=True,choices=('A','B'))
    ap.add_argument('--policy',choices=('nominal','U0','U1','U2'),default='U2')
    ap.add_argument('--results',type=Path,default=Path(__file__).parent/'results')
    ap.add_argument('--out',type=Path,required=True)
    a=ap.parse_args()
    data=snapshot()
    rows=[x for x in data['counts'] if (x['case'],x['module'],x['source'])==(a.case,a.module,a.start)]
    if len(rows)!=1:ap.error('window not found')
    cfg=inputs(rows[0],a.mode)
    cal=json.loads((a.results/'parameters_v1_candidate.json').read_text())['models'][a.model]
    bands=json.loads((a.results/'UNCERTAINTY_MODELS.json').read_text())[a.model]
    if a.mode not in bands:ap.error('strict folds require Mode B')
    model={k:[min(v['minimum'],0),max(v['maximum'],0)] for k,v in bands[a.mode].items() if v['supported']}
    result=infer(cfg,cal)
    if 'unknown' in result:
        print('UNKNOWN',result['unknown'])
        return
    a.out.mkdir(parents=True,exist_ok=False)
    lo,hi,src=completion(result,a.policy,model)
    events=list(result['events'].values())
    pairs=[]
    for group in result['groups'].values():
        for e in group:
            e['policy_lo'],e['policy_hi'],e['interval_source']=interval(e,a.policy,model)
    for u,v,key,d,_ in gaps(result,{}):
        l,h,method=gap_interval(u,v,key,a.policy,model)
        nearest=0 if l<=0<=h else min(abs(l),abs(h))
        pairs.append(dict(a=u['event_id'],b=v['event_id'],bit=u['target_bit'],kind=key,gap=d,lo=l,hi=h,
                          order_uncertain=l<=0<=h,source=method,screen=nearest<8 if key=='Data_Carry' else 'SAME_CB_UNCALIBRATED'))
    info=result['res']['summary']
    summary=dict(configuration=cfg,model=a.model,mode=a.mode,policy=a.policy,ready=info['ready_ps'],
                 earliest=lo,latest=hi,interval_source=src,ideal_result=info['ideal_result'],
                 physical_result_prediction='UNKNOWN',risk8=any(r['screen'] is True for r in pairs),
                 read_margin=(info['read_pin_ps'] if a.policy=='nominal' else cfg['controls']['read']+20.35)-hi)
    put(a.out/'events.csv',sorted(events,key=lambda e:(e[N],e['event_id'])))
    put(a.out/'collisions.csv',pairs)
    put(a.out/'state_trace.csv',result['res']['state_trace'])
    (a.out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(summary)


if __name__=='__main__':main()
