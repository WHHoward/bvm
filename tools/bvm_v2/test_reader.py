"""Purely synthetic reader tests. No project dataset, no live grant or SSH involved."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parent))
import reader as lab
import lab_policy as policy
C,R,G=lab.M207
EXP=C+'/'+R
config,logs,waves=lab.allowed_files(G,True)

from vault import Denied, fetch, identify, encode, sha, store_new, record_path

def denied(op,code=None):
    try:op()
    except Denied as e:
        if code:assert str(e)==code,(code,e)
        return
    except OSError:
        if code:raise
        return
    raise AssertionError('accepted forbidden input')

with TemporaryDirectory() as d:
    root=Path(d)
    base='replay/'+lab.SERIES+'/'+C+'/results/'+R
    files={}
    for name in config+lab.RESULT+logs+waves:
        rel=base+'/'+name
        if name in ('qa.json','metadata.json'):rel='audit/'+name
        if name=='RESULT_BRIEF.md':rel=name
        p=root/rel
        p.parent.mkdir(parents=True,exist_ok=True)
        content='For testing\n'
        if name=='probe_manifest.csv':
            content='column,signal,unit\n1,time,s\n2,P(x),rad\n3,V(y),V\n4,V(y),V\n'
        if name=='raw.csv':
            content='time,P(x),V(y),V(y)\n'+''.join(f'{i}e-12,{i}.0000000000000001,0,0\n' for i in range(18000))
        if name=='josim.log':content='v2.7.abcd compiled on May 3 2026\nprivate@example.org\n/home/not-a-user\n'
        p.write_text(content)
        files[name]=identify(root,rel)
    obj=dict(schema=2,case=C,run_id=R,base=base,group=G,files=files,
             rows=18000,columns=4,mechanical='PASS',origin='imported-migration',lifecycle='AWAITING_SCIENTIFIC_REVIEW',
             created='2026-01-01T00:00:00+00:00',finished='2026-01-01T00:00:00+00:00',registered='2026-01-01T00:00:00+00:00',
             raw_sha256=files['raw.csv']['sha256'],execution_head='f'*40,physical_review='PENDING')
    need=record_path(C,R)
    store_new(root,need,encode(obj))
    denied(lambda:lab.Reader(root),'ROOT_DISABLED')
    grant=dict(root=lab.ROOT,enabled=True,scope=policy.SCOPE,series=policy.SERIES_NAME,
               pins={EXP:sha(encode(obj)),policy.SEQUENCE:'a'*64},exclude=[],
               future_after_utc='2026-12-22T11:57:32+00:00')
    store_new(root,lab.GRANT,encode(grant))
    r=lab.Reader(root)
    def call(op,**kw):return r.dispatch(op,dict(root=lab.ROOT,**kw))
    def wave(**kw):
        opts=dict(path=EXP+'/raw.csv',signals=['P(x)'],start='0',end='1e-8',max_points=500,max_bytes=4096)
        return call('read_waveform',**(opts|kw))
    a=wave()
    assert len(encode(a))<=4096 and a['columns'][1]['unit']=='rad' and a['truncated']
    b=wave(cursor=a['next_cursor'],version=a['version'])
    assert b['points'][0][0]==str(a['returned'])+'e-12'
    assert wave(start='1e-8')['points']==[['10000e-12','10000.0000000000000001']]
    for opts,code in [({'start':-1},'OUT_OF_RANGE'),({'end':1},'OUT_OF_RANGE'),
        ({'mode':'minmax'},'RAW_ONLY'),({'signals':['missing']},'SIGNAL_NOT_FOUND'),
        ({'signals':['V(y)']},'AMBIGUOUS_SIGNAL'),({'signals':[1,'P(x)']},'DUPLICATE_SIGNAL'),
        ({'signals':[0]},'SIGNAL_NOT_FOUND'),({'cursor':a['next_cursor']},'STALE_VERSION'),
        ({'cursor':a['next_cursor']+2,'version':a['version']},'INVALID_CURSOR'),
        ({'max_points':501},'OUT_OF_RANGE'),({'max_bytes':20001},'OUT_OF_RANGE'),
        ({'server':'evil'},'INVALID_ARGUMENT'),({'signals':[1]*13},'INVALID_SIGNALS')]:
        denied(lambda:wave(**opts),code)
    for bad in ('../../a','run.sh','sources_work/any.cir','/etc/passwd','.env','test.json',
                'log;id','x\x00','%2e%2e','..\\secret',G+'/res.html','raw.csv'):
        denied(lambda:call('get_experiment_config',experiment=EXP,file=bad))
    for k in ('shell','run_command','write_file','read_file','get_git_status','upload','delete_file','restart'):
        denied(lambda:call(k,path=EXP+'/raw.csv'))
    denied(lambda:call('get_experiment_files',experiment=C+'/different'),'RUN_NOT_AUTHORIZED')
    txt=call('get_experiment_logs',experiment=EXP,file='josim.log')
    assert txt['redacted']==2 and '@' not in str(txt)
    f=root/files['raw.csv']['path']
    f.write_text('changed\n')
    denied(lambda:wave(),'FILE_CHANGED')
    f.unlink()
    f.symlink_to(root/files['josim.log']['path'])
    denied(lambda:wave())
    f.unlink()
    f.hardlink_to(root/files['josim.log']['path'])
    denied(lambda:wave())
    (root/lab.GRANT).unlink()
    denied(lambda:lab.Reader(root),'ROOT_DISABLED')
    print('PASS: grant toggle, permissions, links, filters, version, cursor, size, bounds, precision, phase, ambiguous signals')
