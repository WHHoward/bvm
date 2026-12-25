"""Run from research/timing-model using python3 -m bvm_timing_v0."""
import argparse
import json
from pathlib import Path
from .model import parameters,simulate
from .history import load,configuration
from .validation import validate,put


def main():
    parser=argparse.ArgumentParser(prog='bvm_timing_v0')
    sub=parser.add_subparsers(dest='cmd',required=True)
    for cmd in ['simulate','replay','validate']:
        arg=sub.add_parser(cmd)
        arg.add_argument('--out',type=Path,default=Path('timing-output')/cmd)
        arg.add_argument('--parameters',type=Path)
        if cmd!='simulate':arg.add_argument('--data',type=Path,help='full extraction_v0 directory')
        if cmd=='simulate':
            arg.add_argument('--config',type=Path,required=True)
        elif cmd=='replay':
            arg.add_argument('--case',required=True)
            arg.add_argument('--module',choices=('A','B'))
            arg.add_argument('--count',type=float)
            arg.add_argument('--mode',choices=('A','B'),default='A')
        else:
            arg.add_argument('--suite',choices=('all','local','long9_long10'),default='all')
    args=parser.parse_args()
    p=parameters(args.parameters)
    if args.out.exists() and any(args.out.iterdir()):
        parser.error('use a new output directory')
    if args.cmd=='validate':
        v=validate(load(args.data),p,args.out,args.suite)
        print(f'{len(v.local)} local runs, {len(v.counts)} COUNT predictions. {args.out}')
        return
    if args.cmd=='simulate':
        selected=[(args.out,json.loads(args.config.read_text()),{})]
    else:
        data=load(args.data)
        rows=[x for x in data['counts'] if x['case']==args.case and
              (args.module is None or args.module==x['module']) and
              (args.count is None or args.count==x['source'])]
        if not rows:parser.error('no matching case or COUNT')
        selected=[]
        for x in rows:
            folder=args.out if len(rows)==1 else args.out/(x['module']+'_'+str(x['source']))
            selected.append((folder,configuration(data,x,args.mode),
                             dict(mode=args.mode,case=x['case'],observed=x['observed'],expected=x['expected'],
                                  run_id=data['runs'][args.case]['run_id'])))
    for folder,cfg,reference in selected:
        res=simulate(cfg,p)
        folder.mkdir(parents=True,exist_ok=True)
        for name in ('events','collisions','state_trace'):
            put(folder/(name+'.csv'),res[name])
        report=dict(res['summary'],config=cfg,reference=reference,parameters=p)
        (folder/'summary.json').write_text(json.dumps(report,indent=2)+'\n')
        print(folder,res['summary']['ideal_result'],res['summary']['timing_risk'])


if __name__=='__main__':
    main()
