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
from workflow import preflight,git,raw_qa,visual_qa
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
    # Test the real launcher and its scheduling, strictly inside this fixture.
    tools=tree/'tools/bvm_v2'
    tools.mkdir(parents=True)
    for src in (actual/'tools/bvm_v2').iterdir():
        if src.name=='v2' or src.suffix=='.py':
            shutil.copy2(src,tools/src.name)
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
    (root/'josim').write_text('''#!/bin/sh
set -eu
echo v0.0.synthetic
python3 -I -B -c 'import os;print("policy",os.nice(0),len(os.sched_getaffinity(0)),os.getenv("OMP_NUM_THREADS"))'
cp "$(dirname "$0")/mock.csv" raw.csv
''')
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
    cli=root/'active/tools/bvm_v2/v2'
    assert (root/'josim').read_bytes().startswith(b'#!/bin/sh')
    subprocess.run([cli,'check',c,head],cwd=root/'active',check=True)
    subprocess.run([cli,'run',c,head],cwd=root/'active',check=True)
    w=root/STORE
    (p,)=list((w/'registry'/c).glob('*.json'))
    rid=p.stem
    rec,reg=record(root,c,rid)
    assert rec['physical_review']=='PENDING' and rec['mechanical']=='PASS'
    run=root/rec['base']
    policy=f'policy {os.nice(0)} {len(os.sched_getaffinity(0))} None'
    assert policy in (run/'josim.log').read_text()
    print('PASS: synthetic child inherited nice, CPU mask and no OMP cap:',policy)
    manifest=json.loads((root/rec['files']['metadata.json']['path']).read_bytes())
    qa=json.loads((root/rec['files']['qa.json']['path']).read_bytes())
    assert manifest['postprocessor_sha256']==sha((cli.parent/'postprocess.py').read_bytes())
    # Corrupt only an unregistered disposable copy, never the canonical plot.
    bad=run/'plots_tampered'
    shutil.copytree(run/rec['group'],bad)
    out=bad/'res.html'
    clean=out.read_bytes()
    assert b'V(OUT_B0)' in clean
    out.write_bytes(clean.replace(b'V(OUT_B0)',b'V(OUT_X0)'))
    reject(lambda:visual_qa(root,rec['base'],bad.name,qa,manifest))
    out.write_bytes(clean)
    state=bad/'res_t1_state.csv'
    table=list(csv.reader(state.read_text().splitlines()))
    table[1][1]='1.2345'
    with state.open('w',newline='') as handle:
        csv.writer(handle).writerows(table)
    reject(lambda:visual_qa(root,rec['base'],bad.name,qa,manifest))
    print('PASS: independent QA rejects corrupted trace labels and state values')
    with (run/rec['group']/'PROBE_MAP.csv').open() as handle:
        plotted=list(csv.DictReader(handle))
    assert 'html_pages' in plotted[0] and all(None not in row for row in plotted)
    assert next(r for r in plotted if r['signal']=='V(OUT_B0)')['html_pages']=='res.html'

    # Negative tests on an isolated copy. No access to other runs or real raw.
    broken=root/'bad_raw'
    shutil.copytree(run,broken)
    import postprocess
    from unittest.mock import patch
    with (broken/'raw.csv').open() as handle:
        table=list(csv.reader(handle))
    test_file=broken/'raw.csv'
    test_file.chmod(0o600)
    with patch.object(postprocess,'BLOCK',512):
        for row,col,val in [(10,-1,'1e-6'),(11,0,table[10][0]),(12,0,'1.11e-11')]:
            old=table[row][col]
            table[row][col]=val
            with test_file.open('w',newline='') as handle:
                csv.writer(handle).writerows(table)
            reject(lambda:raw_qa(root,'bad_raw',manifest))
            table[row][col]=old
    print('PASS: PWL error, repeated time and off-grid timestamp rejected')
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
