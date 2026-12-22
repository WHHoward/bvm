"""Explicit, private archive for an already registered run. No solve, Git push or upload."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import zipfile
sys.path.insert(0,str(Path(__file__).resolve().parent))
from vault import (BASE, STORE, directory, opened, fetch, record, record_path, encode,
                   store_new, need, sha, identify, digest)
from registry import verify

def archive(root, case, rid, label, write=False):
    need(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,39}',label))
    rec,identity=record(root,case,rid)
    group=rec['group']
    rdir='runs/'+rid+'/'
    entries={}
    for name,pin in rec['files'].items():
        if name.startswith(group+'/'):
            key='plots/'+name
        elif name=='qa.json':
            key='analysis/qa.json'
        elif name in ('RESULT_BRIEF.md','PREFLIGHT.md'):
            key=name
        else:
            key=rdir+name
        need(key not in entries)
        entries[key]=pin
    required={'analysis/qa.json','PREFLIGHT.md','RESULT_BRIEF.md',
              *(rdir+x for x in ['raw.csv','deck.cir','run.log','metadata.json','CASE_MANIFEST.json',
                                  'PROBE_MAP.csv','probe_manifest.csv','SOURCE_MANIFEST.json','stimulus.inc'])}
    need(required<=entries.keys())
    need(any(k.endswith('.html') for k in entries))
    # JSON is valid YAML 1.2. Keep the actual experiment definition and
    # preflight unmodified; this index only points to their exact members.
    pre=rec['files']['PREFLIGHT.md']
    levels=re.findall(rb'(?m)^experiment_risk_level: (NORMAL|QUICK|FORMAL)\b',fetch(root,pre['path'],pin=pre))
    need(len(levels)==1,'RISK_UNDECLARED')
    extras={
        'EVIDENCE_MANIFEST.md':(f'# {case} / {rid}\n\nServer-local immutable evidence. See RESULT_BRIEF.md and analysis/qa.json. '
                                 f'Input commit {rec["execution_head"]}. Physical review {rec["physical_review"]}.\n').encode(),
        'experiment.yaml':encode(dict(experiment_id=case+'_'+rid,case=case,run_id=rid,
                                      experiment_risk_level=levels[0].decode(),execution_head=rec['execution_head'],
                                      definition=rdir+'CASE_MANIFEST.json',preflight='PREFLIGHT.md')),
        'analysis/visualization.json':encode(dict(raw_sha256=rec['raw_sha256'],group=group,
                                    files={k:p['sha256'] for k,p in entries.items() if k.startswith('plots/')})),
        rdir+'README.md':b'raw.csv is the full solver output in the units in probe_manifest.csv. See ../../plots/ and ../../analysis/.\n'
    }
    hashes={k:p['sha256'] for k,p in entries.items()}|{k:sha(b) for k,b in extras.items()}
    manifest='RAW_ANALYSIS_HANDOFF_MANIFEST.json'
    raw=rdir+'raw.csv'
    need(hashes[raw]==rec['raw_sha256'])
    extras[manifest]=encode(dict(case=case,run_id=rid,registry_sha256=identity,raw=raw,qa='analysis/qa.json',
                                  files=hashes))
    hashes[manifest]=sha(extras[manifest])
    dirs=[STORE,'archives',case,rid,label]
    name=case+'_'+rid+'_raw_handoff.zip'
    path='/'.join(dirs+[name])
    if not write:
        print('DRY RUN:',path,len(hashes),'members, private only')
        return
    need(verify(root,case,rid)==identity)
    with directory(root,dirs,create=True) as d:
        fd=os.open(name,os.O_RDWR|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=d)
        with os.fdopen(fd,'w+b') as f:
            with zipfile.ZipFile(f,'w',compression=8,compresslevel=4,allowZip64=True) as z:
                for n,p in sorted(entries.items()):
                    with opened(root,p['path'],p) as (src,_),z.open(n,'w',force_zip64=True) as dst:
                        shutil.copyfileobj(src,dst,1024*1024)
                for n,b in extras.items():z.writestr(n,b)
            f.flush()
            os.fchmod(fd,0o400)
            os.fsync(fd)
    pin=identify(root,path)
    with opened(root,path,pin) as (f,_),zipfile.ZipFile(f) as z:
        need(set(z.namelist())==set(hashes) and len(z.namelist())==len(hashes))
        for k,h in hashes.items():
            with z.open(k) as member:
                need(digest(member)==h,'ARCHIVE_INVALID')
        need(json.loads(z.read(manifest))['run_id']==rid)
        need(json.loads(z.read('experiment.yaml'))['experiment_risk_level']==levels[0].decode())
        need(json.loads(z.read('analysis/qa.json'))['raw_sha256']==hashes[raw])
    qa=dict(status='PASS',run_id=rid,case=case,archive=pin,member_count=len(hashes),
            raw_sha256=hashes[raw],deck_sha256=hashes[rdir+'deck.cir'],qa_sha256=hashes['analysis/qa.json'],
            visualization_sha256=hashes['analysis/visualization.json'],readback='all members CRC + SHA-256')
    store_new(root,'/'.join(dirs+['PACKAGE_QA.json']),encode(qa))
    print('Private archive verified. No transfer or commit.',pin['sha256'])
    return qa

if __name__=='__main__':
    os.umask(0o077)
    p=argparse.ArgumentParser()
    p.add_argument('case');p.add_argument('run_id');p.add_argument('label')
    p.add_argument('--write',action='store_true')
    a=p.parse_args()
    archive(BASE,a.case,a.run_id,a.label,a.write)
