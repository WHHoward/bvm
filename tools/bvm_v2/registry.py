"""Local operator CLI. Never imported by the SSH reader or HTTP server."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import io
import json
import os
from pathlib import Path
import re
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault import (BASE, A1, A3, A4, A5, A6, A6_STATES, TS, DUAL, A1_STATES, series_for, STORE, M207, PAGE, JS, Denied, need, valid, pieces,
                   sha, fetch, encode, identify, opened, store_new, record, record_path)

INPUTS = ('CASE_MANIFEST.json','SOURCE_MANIFEST.json','EVENT_INDEX.csv','PROBE_MAP.csv',
          'PLOT_GROUPS.json','WRITE_INDEX.csv','run.sh','deck.cir','stimulus.inc')
PINNED_JS = '122e3be346d66616944d0b83eaaf7242581508c3c1cfa0995a17af0d83eff770'
MAX_PAGE = 96*1024*1024

def filemap(root, run):
    hashes = {}
    for line in fetch(root, run+'/inputs.sha256').decode().splitlines():
        h, name = line.split('  ',1)
        ps = pieces(name)
        need(name in INPUTS or (len(ps)==2 and ps[0]=='sources_work' and
                               name.endswith(('.cir','.inc'))))
        need(name not in hashes and re.fullmatch('[0-9a-f]{64}',h))
        hashes[name] = h
    need(set(INPUTS) <= hashes.keys() and len(INPUTS) < len(hashes) <= 100)
    return hashes

def plot_files(root, run, group):
    prefix = run+'/'+group+'/'
    groups = json.loads(fetch(root,prefix+'PLOT_GROUPS.json'))['plot_groups']
    spec = json.loads(fetch(root,run+'/PLOT_GROUPS.json'))['plot_groups']
    allowed = {s['filename']:s['signals'] for s in spec}
    if any(g['filename'] not in allowed for g in groups):
        from a5 import allow_extra
        allowed=allow_extra(run,groups)
    pages = {}
    need(0 < len(groups) <= 32)
    for g in groups:
        n = g['filename']
        need(re.fullmatch(PAGE,n) and n not in pages and allowed.get(n)==g['signals'])
        a,b = g['window_ps']
        need(type(a) in (int,float) and type(b) in (int,float) and 0<=a<b<=10**9)
        pages[n] = [a,b]
    return pages

def published_path(c, rid, group):
    valid(c,rid,group)
    return f'{STORE}/publications/{c}/{rid}/{group}.json'

def _pool():
    # Each member still goes through the descriptor, hash and version checks.
    return ThreadPoolExecutor(max_workers=min(4,len(os.sched_getaffinity(0))))


def register(root, c, rid, group, legacy=False):
    valid(c,rid,group)
    # Only an explicit one-time import can refer to the original locked run.
    if legacy:
        need((c,rid,group)==M207)
    src = 'replay' if legacy else 'active'
    run = f'{src}/{series_for(c)}/{c}/results/{rid}'
    audit = 'audit' if legacy else f'{STORE}/checks/{c}/{rid}'
    hashes = filemap(root,run)
    qa = json.loads(fetch(root,audit+'/qa.json'))
    meta = json.loads(fetch(root,audit+'/metadata.json'))
    for m in (qa,meta):
        need(m['case']==c and m['server_run']==rid)
    need(qa['solver_exit']==0 and qa['plot_exit']==0 and qa['nonfinite']==0 and qa['monotonic'] is True)
    need(hashes==meta['input_sha256'] and re.fullmatch('[0-9a-f]{40}',meta['execution_head']))
    if legacy:
        need(qa['migration']=='PASS' and qa['reference_equal_every_byte'] is True)
        need(qa['raw_sha256']=='f0aff09edd2456826fbb7a84dcb64aaf0f311acd16edd18a896f23b5a6ac9588')
    else:
        need(qa['mechanical']=='PASS' and meta['delivery']=='server-local')
        need(meta['experiment_risk_level'] in ('QUICK','NORMAL'))
    entries = {s:run+'/'+s for s in [*hashes,'inputs.sha256','run.txt','josim.log','probe_manifest.csv','raw.csv']}
    entries.update({'qa.json':audit+'/qa.json','metadata.json':audit+'/metadata.json',
                    'PREFLIGHT.md':'acceptance/PREFLIGHT.md' if legacy else audit+'/PREFLIGHT.md',
                    'RESULT_BRIEF.md':'RESULT_BRIEF.md' if legacy else audit+'/RESULT_BRIEF.md',
                    'run.log':'run.log' if legacy else audit+'/run.log'})
    if c in A3+A4+A5+TS+A6:
        entries['PREDICTION.json']=audit+'/PREDICTION.json'
    if c in A6:
        entries['experiment.yaml']=audit+'/experiment.yaml'
    if c in A4[:3]:
        from a4_diagnostics import TABLES
        for filename in TABLES:
            entries['a4/'+filename]=audit+'/a4/'+filename
        summary=json.loads(fetch(root,entries['a4/summary.json']))
        need(summary['case']==c and summary['run_id']==rid and summary['raw_sha256']==qa['raw_sha256']
             and summary['input_commit']==meta['execution_head'],'A4_DIAGNOSTIC_IDENTITY')
    pages = plot_files(root,run,group)
    plot_names = [JS,'PLOT_GROUPS.json','plot.log','PROBE_MAP.csv','EVENT_INDEX.csv',*pages]
    for name in qa['states']:
        allowed = tuple(x+'.csv' for x in A1_STATES) if c==A1 or c in DUAL else ('res_t1_state.csv','res_d2ff_state.csv','res_result_state.csv')
        if c in A6:
            allowed=tuple(x+'.csv' for x in A6_STATES)
        need(name in allowed)
        plot_names.append(name)
    for n in plot_names:
        entries[group+'/'+n] = run+'/'+group+'/'+n
    with _pool() as pool:
        files = dict(zip(entries, pool.map(lambda path: identify(root,path), entries.values())))
    if c in A3+A4+A5+TS+A6:
        need(files['PREDICTION.json']['sha256']==meta['prediction_sha256'],'A3_SNAPSHOT')
    if c in A6:
        need(files['experiment.yaml']['sha256']==meta['experiment_sha256'],'A6_RECIPE')
        need(set(qa['states'])=={n+'.csv' for n in A6_STATES},'A6_STATE_SET')
    if c in A4[:3]:
        for n in TABLES[:-1]:
            need(summary['data_sha256'][n]==files['a4/'+n]['sha256'],'A4_DIAGNOSTIC_HASH')
    for n,h in hashes.items():
        need(files[n]['sha256']==h,'INPUT_CHANGED')
    need(files['raw.csv']['sha256']==qa['raw_sha256'] and files['raw.csv']['size']==qa['bytes'],'RAW_CHANGED')
    need(files[group+'/'+JS]['sha256']==PINNED_JS,'WRONG_JS')
    for n,v in qa['states'].items():
        need(files[group+'/'+n]['sha256']==v['sha256'],'STATE_CHANGED')
    if legacy:
        # Read the hash-pinned local archive rather than a mutable staging copy.
        import zipfile
        frozen=fetch(root,'delivery/M207_T200-ChatGPT.zip',6*1024*1024)
        need(sha(frozen)=='81aeabffc2b0d2392e5ed4830fdc32af9135f708a1cf096515936d64e58a2836')
        with zipfile.ZipFile(io.BytesIO(frozen)) as z:
            expected=json.loads(z.read('analysis/html_compare.json'))
            need(z.read('analysis/qa.json')==fetch(root,'audit/qa.json'))
            need(z.read('analysis/metadata.json')==fetch(root,'audit/metadata.json'))
        need(set(expected)==set(pages))
        for n in pages:
            need(expected[n]['server_sha256']==files[group+'/'+n]['sha256'])
    else:
        need(set(pages)==set(qa['html_sha256']))
        for n in pages:
            need(qa['html_sha256'][n]==files[group+'/'+n]['sha256'])
    status=dict(l.split('=',1) for l in fetch(root,run+'/run.txt').decode().splitlines() if '=' in l)
    need(all(status.get(k)=='0' for k in ('exit','solver_exit')))
    # The runner only solves. V2 validates raw before its separate rendering pass.
    need(status.get('plot_exit')==('0' if legacy else 'not_requested'))
    if not legacy:
        need(meta['preflight_sha256']==files['PREFLIGHT.md']['sha256'])
        need(meta['delivery']=='server-local' and qa['plot_exit']==0)
    for field in ('started','finished'):
        need(datetime.fromisoformat(status[field]).tzinfo is not None)
    item=dict(schema=2,case=c,run_id=rid,base=run,group=group,files=files,
              created=status['started'],finished=status['finished'],execution_head=meta['execution_head'],
              registered=datetime.now(timezone.utc).isoformat(),rows=qa['rows'],columns=qa['columns'],
              raw_sha256=qa['raw_sha256'],mechanical='PASS',physical_review='PENDING',
              lifecycle='AWAITING_SCIENTIFIC_REVIEW',next_solve_authorized=False,
              origin='imported-migration' if legacy else 'server-local')
    # Recheck each identity before the atomic commit. No overwriting an existing run.
    for pin in files.values():
        with opened(root,pin['path'],pin):
            pass
    data=encode(item)
    store_new(root,record_path(c,rid),data)
    record(root,c,rid,sha(data))
    return sha(data)

def verify(root,c,rid):
    item,identity=record(root,c,rid)
    def check(pin):
        need(identify(root,pin['path'])==pin,'FILE_CHANGED')
    with _pool() as pool:
        list(pool.map(check,item['files'].values()))
    # Catch a replacement of an early member while the larger ones were read.
    for pin in item['files'].values():
        with opened(root,pin['path'],pin):
            pass
    return identity

def publish(root,c,rid,group):
    valid(c,rid,group)
    item,digest=record(root,c,rid)
    run=item['base']
    need(run in [f'{s}/{series_for(c)}/{c}/results/{rid}' for s in ('active','replay')])
    pins=item['files']
    with opened(root,run+'/raw.csv',pins['raw.csv']):
        pages=plot_files(root,run,group)
        if group!=item['group']:
            # A redraw must still be tied to the same immutable input and raw.
            need(identify(root,run+'/raw.csv')==pins['raw.csv'],'RAW_CHANGED')
            for n in ('run.sh','PLOT_GROUPS.json','PROBE_MAP.csv','EVENT_INDEX.csv'):
                need(identify(root,run+'/'+n)==pins[n],'INPUT_CHANGED')
        dest=f'{STORE}/plots/{c}/{rid}/{group}'
        def copy_page(name):
            key=group+'/'+name
            pin=pins[key] if group==item['group'] else None
            data=fetch(root,run+'/'+key,MAX_PAGE,pin)
            # fetch already checked SHA-256 for pinned files. Redraws need a new digest.
            checksum=pin['sha256'] if pin is not None else sha(data)
            if name==JS:
                need(checksum==PINNED_JS,'WRONG_JS')
            else:
                need(b'src="plotly.min.js"' in data and b'Plotly.newPlot(' in data)
                need(re.findall(rb'<script\b[^>]*\bsrc\s*=\s*["\x27]([^"\x27]+)',data,re.I)==[b'plotly.min.js'])
            store_new(root,dest+'/'+name,data)
            return name,dict(size=len(data),sha256=checksum)
        # The publication manifest is written only after every fsync and readback.
        with _pool() as pool:
            result=dict(pool.map(copy_page,[JS,*pages]))
    obj=dict(case=c,run_id=rid,group=group,registry_sha256=digest,raw_sha256=item['raw_sha256'],
             windows_ps=pages,files=result)
    store_new(root,published_path(c,rid,group),encode(obj))
    return list(pages)

def main():
    os.umask(0o077)
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['import-m207','register','verify','publish'])
    p.add_argument('case')
    p.add_argument('run_id')
    p.add_argument('group',nargs='?')
    a=p.parse_args()
    c,rid,g=a.case,a.run_id,a.group
    if a.action=='verify':
        print('verified',verify(BASE,c,rid))
    elif a.action=='publish':
        print('published',publish(BASE,c,rid,g or record(BASE,c,rid)[0]['group']))
    else:
        need(g is not None)
        print('registered',register(BASE,c,rid,g,legacy=a.action=='import-m207'))

if __name__=='__main__':
    main()
