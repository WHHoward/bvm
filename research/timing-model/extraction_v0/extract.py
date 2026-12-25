"""One read-only extraction per registration. No solver imports."""
import sys, gzip, traceback, time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from local_ct import *
from arrays import arrays

PART=WORK/'pieces'
def piece(a):
    return PART/(a['case']+'.json.gz')
def process(a):
    c=a['case']
    r=Run(a)
    topology(r)
    if r.ct:ct(r)
    else:arrays(r)
    raw=check(a)
    assert r.a['raw_sha256']==r.meta['raw_sha256']
    manifest=dict(case=c,run_id=a['run_id'],input_commit=a['execution_head'],raw_sha256=a['raw_sha256'],
                  topology_id=r.top,cell_revision=r.rev,bridge_path=c+'/'+a['run_id']+'/raw.csv')
    if r.ct:
        theory=r.m['theory']
        stim=[theory['s'],theory['data_ps'],theory.get('carry_ps',[])]
        family=c[:4]
    else:
        stim=[r.weights,[(x['module'],x['mask']) for x in r.r if x['table']=='COUNT_WINDOWS']]
        if c.startswith('A1'):stim=r.m['operands']
        family='LONG10' if 'LONG10' in c else 'LONG9' if 'LONG9' in c else c.split('_')[0]
    source_hash=hashlib.sha256(serial(stim).encode()).hexdigest()
    meta=dict(manifest,series=raw.parents[3].name,version=r.m.get('revision',NA),JJ=r.m.get('JJ',U),
        input_family=family,input_sequence=stim,input_group=source_hash[:20],raw_available=True,
        bytes=raw.stat().st_size,raw_rows=a['rows'],signals=a['columns']-1,
        phases=sum(k.startswith('P(') for k in r.sig),voltages=sum(k.startswith('V(') for k in r.sig),
        prior_use='YES_OR_RELATED' if c.startswith(('CT14','CT15','CT16','CT17','A5','TS07')) else U,
        split=NA,physical_review='PENDING',diagnostics=r.histfile,raw_path=str(raw.relative_to(BASE)),
        raw_pre_post_match=True,**{k:v for k,v in r.meta.items() if k not in ('labels','raw_sha256','cache_sha','rows')})
    geometry=dict(cells=r.cells,instances=r.ins,resistors=r.loads,
                  probes={k:[v['unit'],v.get('positive_from'),v.get('negative_to')] for k,v in r.map.items()})
    return dict(meta=meta,geometry=geometry,checks=dict(r.checks),common=manifest,events=r.r)

def task(a):
    try:
        result=process(a)
        p=piece(a)
        data=serial(result).encode()
        with gzip.open(p.with_suffix('.part'),'wb',compresslevel=2) as f:f.write(data)
        p.with_suffix('.part').replace(p)
        print('OK',a['case'],len(result['events']),flush=True)
    except Exception:
        print('ERROR',a['case'],traceback.format_exc(),flush=True)

if __name__=='__main__':
    PART.mkdir(exist_ok=True)
    aa=[a for a in records() if not piece(a).exists() and (len(sys.argv)==1 or a['case'].startswith(tuple(sys.argv[1:])))]
    with cf.ProcessPoolExecutor(7) as pool:
        jobs=[]
        for k in range(240):
            for a in aa[:]:
                if (CACHE/(a['raw_sha256']+'.json')).exists():
                    jobs.append(pool.submit(task,a))
                    aa.remove(a)
            if not aa:break
            time.sleep(5)
        for j in jobs:j.result()
    if aa:print('missing native', [a['case'] for a in aa])
