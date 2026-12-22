"""Operator-only redraw of a registered snapshot. Never invokes a solve."""
from pathlib import Path
import argparse
import os
import re
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from vault import BASE, GROUP, PAGE, identify, need, record
from registry import publish, verify
from workflow import quiet_env
import json

def redraw(root,c,rid,pages,window=None):
    item,identifier=record(root,c,rid)
    need(verify(root,c,rid)==identifier)
    r=root/item['base']
    meta=json.loads((root/item['files']['metadata.json']['path']).read_text())
    plotter=item['base'].split('/')[0]+'/scripts/josim-plot2.py'
    need(identify(root,plotter)['sha256']==meta['tool_sha256']['scripts/josim-plot2.py'],'PLOTTER_CHANGED')
    groups=json.loads((r/'PLOT_GROUPS.json').read_text())
    known={g['filename'] for g in groups['plot_groups']}
    args=['bash',str(r/'run.sh'),'--html-only',str(r)]
    for name in pages:
        need(re.fullmatch(PAGE,name) and name in known,'UNREGISTERED_PAGE')
        args+=['--page',name]
    if window is not None:
        lo,hi=window
        need(0<=lo<hi<=json.loads((r/'CASE_MANIFEST.json').read_text())['stop_ps'],'OUT_OF_RANGE')
        args+=['--time-start-ps',str(lo),'--time-end-ps',str(hi)]
    env=quiet_env(root)
    env.update(PLOTTER=str(root/plotter),JOSIM='/dev/null')
    output=subprocess.check_output(args,cwd=r,env=env,text=True)
    folder=Path(output.splitlines()[0])
    need(folder.parent==r and re.fullmatch(GROUP,folder.name))
    actual=publish(root,c,rid,folder.name)
    need(actual==list(dict.fromkeys(pages or groups['default_pages'])))
    print('bvm-view',c,rid,'--plots',folder.name)
    return folder.name

if __name__=='__main__':
    os.umask(0o077)
    os.nice(12)
    os.sched_setaffinity(0,{min(os.sched_getaffinity(0))})
    p=argparse.ArgumentParser()
    p.add_argument('case');p.add_argument('run_id')
    p.add_argument('--page',action='append',default=[])
    p.add_argument('--window-ps',type=float,nargs=2)
    a=p.parse_args()
    redraw(BASE,a.case,a.run_id,a.page,a.window_ps)
