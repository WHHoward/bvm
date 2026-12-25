"""Read frozen server evidence. Cache columns on disk without transforming samples."""
from pathlib import Path
import csv, sys, json, os, hashlib, concurrent.futures as cf
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
BASE=ROOT.parent
REG=BASE/'v2-store/registry'
WORK=BASE/'v2-store/staging/timing-v0'
INDEX=ROOT/'research/run-index'
sys.path[:0]=[str(ROOT/'tools/bvm_v2'),str(ROOT/'scripts')]
CACHE=WORK/'native'

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4<<20),b''):h.update(b)
    return h.hexdigest()

def records():
    for line in (HERE/'RUNS.txt').read_text().splitlines():
        c,r,seal=line.split()
        p=REG/c/(r+'.json')
        assert sha(p)==seal
        a=json.loads(p.read_bytes())
        assert a['case']==c and a['run_id']==r and a['mechanical']=='PASS'
        yield a

def location(a,k):
    s=a['files'][k]
    p=BASE/s['path']
    assert p.resolve().is_relative_to(BASE) and p.stat().st_size==s['size']
    return p

def check(a):
    c=a['case']
    for k,v in a['files'].items():
        if k in ('CASE_MANIFEST.json','PROBE_MAP.csv','EVENT_INDEX.csv','deck.cir','stimulus.inc','SOURCE_MANIFEST.json') or k.startswith('sources_work/'):
            assert sha(location(a,k))==v['sha256'],(c,k)
    raw=location(a,'raw.csv')
    assert sha(raw)==a['raw_sha256']==a['files']['raw.csv']['sha256'],c
    return raw

def prepare(a):
    CACHE.mkdir(exist_ok=True)
    raw=check(a)
    key=a['raw_sha256']
    info=CACHE/(key+'.json')
    if info.exists():
        validate(a)
        return
    dest=CACHE/(key+'.npy')
    buf=np.lib.format.open_memmap(dest,mode='w+',dtype='float64',shape=(a['columns'],a['rows']))
    n=0
    with raw.open() as f:
        labels=next(csv.reader(f))
    assert len(set(labels))==len(labels)==a['columns'] and labels[0]=='time'
    for chunk in pd.read_csv(raw,chunksize=16384,float_precision='round_trip',dtype=np.float64):
        x=chunk.to_numpy()
        assert list(chunk.columns)==labels and np.isfinite(x).all()
        buf[:,n:n+len(x)]=x.T
        n+=len(x)
    assert n==a['rows']
    finish(a,buf,labels)

def finish(a,buf,labels):
    key=a['raw_sha256']
    info=CACHE/(key+'.json')
    dest=CACHE/(key+'.npy')
    n=a['rows']
    t=buf[0]
    dt=np.diff(t)*1e12
    gap=int(np.count_nonzero(abs(dt-.01)>1e-7))
    assert (dt>0).all() and (not gap or (gap==1 and abs(t[17]*1e12-.17)<1e-7 and abs(t[18]*1e12-.19)<1e-7)),(a['case'],gap,dt.min(),dt.max())
    buf.flush()
    meta=dict(labels=labels,raw_sha256=key,cache_sha=sha(dest),rows=n,first_ps=t[0]*1e12,
              last_ps=t[-1]*1e12,dt_min_ps=dt.min(),dt_max_ps=dt.max(),gaps=gap)
    info.write_text(json.dumps(meta))
    print('cached',a['case'],n,len(labels),flush=True)

def validate(a):
    key=a['raw_sha256']
    m=json.loads((CACHE/(key+'.json')).read_text())
    f=CACHE/(key+'.npy')
    assert m['cache_sha']==sha(f) and m['raw_sha256']==key
    return m,np.load(f,mmap_mode='r')

if __name__=='__main__':
    with cf.ProcessPoolExecutor(9) as pool:
        jobs={pool.submit(prepare,a):a['case'] for a in records()}
        for q in cf.as_completed(jobs):
            if q.exception():print('ERROR',jobs[q],repr(q.exception()))
