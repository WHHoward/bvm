"""Smoke test in a disposable synthetic repository. The only solver is a stub
that copies a prebuilt table. No JoSIM executable, BVM input, or live output is used.
"""
from pathlib import Path
import csv
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import shutil
sys.path.insert(0,str(Path(__file__).resolve().parent))
from vault import SERIES,STORE,sha,encode,record,Denied
from workflow import execute,preflight,git
from registry import verify,register
from archive import archive
from redraw import redraw

def fixture(root):
    actual=Path(__file__).resolve().parents[2]
    c='SYNTHETIC_ONLY'
    tree=root/'active'
    g=tree/SERIES
    h=g/c
    (h/'sources_work').mkdir(parents=True)
    (tree/'scripts').mkdir()
    (root/'python/bin').mkdir(parents=True)
    (root/'python/bin/python3').symlink_to(sys.executable)
    (root/'solver').mkdir()
    (root/'solver/josim-cli').write_bytes(b'not an executable')
    (root/'solver.sha256').write_text(sha(b'not an executable')+'  solver/josim-cli\n')
    shutil.copyfile(actual/SERIES/'run_full_state.sh',g/'run_full_state.sh')
    shutil.copyfile(actual/'scripts/josim-plot2.py',tree/'scripts/josim-plot2.py')
    (h/'run.sh').symlink_to('../run_full_state.sh')
    (h/'deck.cir').write_text('* synthetic placeholder, no circuit\n')
    (h/'sources_work/dummy.inc').write_text('* no device\n')
    (h/'PREFLIGHT.md').write_text('This experiment is governed by docs/EXPERIMENT_CONTRACT.md.\n'
        'delivery: server-local\nauthorized_case: SYNTHETIC_ONLY\nexperiment_risk_level: NORMAL\n')
    (h/'WRITE_INDEX.csv').write_text('entry\nsynthetic\n')
    (h/'EVENT_INDEX.csv').write_text('operation,role,entry,source_start_ps,checkpoint_start_ps,checkpoint_end_ps_exclusive\n'
                                      'SAMPLE,synthetic,all,10,11,19\n')
    groups=[]
    labels=['time']
    for i,name in enumerate(['res_t1_state','res_d2ff_state','res_result_state','res']):
        names=[f'I(s{i}_{j})' if i<3 else f'V(OUT_B{j})' for j in range(10)]
        labels+=names
        groups.append(dict(filename=name+'.html',title='Synthetic',signals=names,window_ps=[0,20],
                           merge_exact_plateaus=i<3,y_group='current' if i<3 else 'out'))
    drives=[f'I_WL_TEST{i}' for i in range(12)]
    labels+=['I('+s+')' for s in drives]
    (h/'stimulus.inc').write_text(''.join(s+' 0 X PWL(0 0 20p 0)\n' for s in drives))
    (h/'PLOT_GROUPS.json').write_bytes(encode(dict(default_pages=[x['filename'] for x in groups],plot_groups=groups)))
    with (h/'PROBE_MAP.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow(['signal','unit','html_pages'])
        for k in labels:w.writerow([k,'s' if k=='time' else 'V' if k[0]=='V' else 'A',''])
    with (root/'mock.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow(labels)
        for i in range(20):w.writerow([str(i)+'e-12']+[0.0001 if i==10 else 0]*40+[0]*12)
    (root/'josim').write_text('#!/bin/sh\nset -eu\necho v0.0.synthetic\ncp "$(dirname "$0")/mock.csv" raw.csv\n')
    (root/'josim').chmod(0o700)
    (h/'SOURCE_MANIFEST.json').write_bytes(encode(dict(runner_sha256=sha((h/'run.sh').read_bytes()),
        plotter_sha256=sha((tree/'scripts/josim-plot2.py').read_bytes()),solver_sha256=sha(b'not an executable'),
        sources={'dummy.inc':{'sha256':sha((h/'sources_work/dummy.inc').read_bytes())}})))
    (h/'CASE_MANIFEST.json').write_bytes(encode(dict(case=c,revision='R3',dt_ps=1,stop_ps=20,
        columns=len(labels),signals=len(labels)-1,input_sha256={
            x.name:sha(x.read_bytes()) for x in h.iterdir() if x.is_file() and x.name!='PREFLIGHT.md'})))
    git(tree,'init','-q')
    git(tree,'add','.')
    git(tree,'-c','user.name=Synthetic','-c','user.email=test@localhost','-c','commit.gpgsign=false','commit','-qm','test')
    return c,git(tree,'rev-parse','HEAD')

def reject(fn):
    try:fn()
    except (Denied,FileExistsError):return
    raise AssertionError('expected refusal')

with tempfile.TemporaryDirectory(prefix='bvm-synthetic-') as tmp:
    root=Path(tmp)
    c,head=fixture(root)
    reject(lambda:preflight(root,c,'0'*40))
    execute(root,c,head)
    w=root/STORE
    (p,)=list((w/'registry'/c).glob('*.json'))
    rid=p.stem
    rec,reg=record(root,c,rid)
    assert rec['physical_review']=='PENDING' and rec['mechanical']=='PASS'
    assert not list(root.rglob('*.zip')) and not (w/'archives').exists()
    assert (root/'active/research/run-index'/c/p.name).exists()
    assert len(list((w/'plots'/c/rid/rec['group']).iterdir()))==5
    reject(lambda:register(root,c,rid,rec['group']))
    assert verify(root,c,rid)==reg
    fresh=redraw(root,c,rid,['res_t1_state.html'],[5,15])
    assert fresh!=rec['group'] and verify(root,c,rid)==reg
    dest=w/'plots'/c/rid/fresh
    assert {x.name for x in dest.iterdir()}=={'res_t1_state.html','plotly.min.js'}
    reject(lambda:redraw(root,c,rid,['res_t1_state.html'],[0,25]))
    reject(lambda:redraw(root,c,rid,['../../x']))
    assert not list(root.rglob('*.zip'))
    print('PASS: synthetic data only, ordinary run registered with zero ZIP files.')
    archive(root,c,rid,'test')
    assert not list(root.rglob('*.zip'))
    qa=archive(root,c,rid,'test',write=True)
    assert qa['status']=='PASS' and qa['raw_sha256']==rec['raw_sha256']
    reject(lambda:archive(root,c,rid,'test',write=True))
    f=root/rec['base']/'deck.cir'
    f.write_bytes(b'changed synthetic file')
    reject(lambda:verify(root,c,rid))
    print('PASS: explicit archive, all members verified, duplicate and modified evidence denied')
