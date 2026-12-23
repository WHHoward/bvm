"""Emit only portable, non-secret evidence facts. No SSH identifiers or absolute paths."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from vault import BASE, series_for, directory, fetch, record, need, sha, valid

def portable(root,case,rid):
    rec,_=record(root,case,rid)
    files=rec['files']
    pin=files['metadata.json']
    meta=json.loads(fetch(root,pin['path'],pin=pin))
    tools=meta['tool_sha256']
    solver=tools['build/josim-cli']
    plotter=tools['scripts/josim-plot2.py']
    need(all(re.fullmatch('[a-f0-9]{64}',x) for x in (solver,plotter)))
    v=meta['solver'].split()[0]
    need(re.fullmatch(r'v[0-9.]+[a-zA-Z0-9.-]*',v))
    return dict(schema=2,series=series_for(case).split('/')[-1],case=case,run_id=rid,
                execution_host='remote_lab',git_input_commit=rec['execution_head'],
                started=rec['created'],finished=rec['finished'],delivery=rec['origin'],
                deck_sha256=files['deck.cir']['sha256'],inputs_manifest_sha256=files['inputs.sha256']['sha256'],
                solver_version=v,solver_sha256=solver,plotter_sha256=plotter,
                raw=dict(logical_path=f'{case}/{rid}/raw.csv',bytes=files['raw.csv']['size'],
                         sha256=rec['raw_sha256'],rows=rec['rows'],columns=rec['columns']),
                mechanical_qa=rec['mechanical'],qa_sha256=files['qa.json']['sha256'],
                scientific_review=rec['physical_review'],lifecycle=rec['lifecycle'],
                plot_group=rec['group'],access='separate grant required')

def emit(root,case,rid,write=False):
    valid(case,rid)
    data=(json.dumps(portable(root,case,rid),indent=2)+'\n').encode()
    if not write:
        sys.stdout.buffer.write(data)
        return
    parent=['active','research','run-index',case]
    with directory(root,parent,create=True) as d:
        fd=os.open(rid+'.json',os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=d)
        with os.fdopen(fd,'wb') as dst:
            dst.write(data)
            dst.flush()
            os.fsync(dst.fileno())
    rel='/'.join(parent+[rid+'.json'])
    need(fetch(root,rel)==data,'READBACK_FAILED')
    print('review and commit',rel,sha(data))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('case')
    p.add_argument('run_id')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    emit(BASE,a.case,a.run_id,a.write)
