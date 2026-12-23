"""Exercise automatic eligibility with synthetic metadata only; no solve or real registration."""
from pathlib import Path
from tempfile import TemporaryDirectory
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import reader
from vault import SERIES, STORE, Denied, encode, record_path, identify, sha
from lab_policy import ROOT, LEGACY, SEQUENCE, SCOPE, SERIES_NAME, permits, policy_id, parse_grant

grant=dict(root=ROOT,enabled=True,scope=SCOPE,series=SERIES_NAME,pins={LEGACY:'a'*64,SEQUENCE:'b'*64},
           future_after_utc='2026-12-22T11:57:32+00:00',exclude=[])
assert parse_grant(encode(grant))==grant
assert policy_id(grant)!=policy_id(grant|dict(exclude=[SEQUENCE]))
with TemporaryDirectory() as tmp:
    root=Path(tmp)
    def save(path,obj):
        f=root/path
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_bytes(encode(obj))
        return identify(root,path)
    save(reader.GRANT,grant)
    c='Future_R3'
    rid='20270101_080000_Test42'
    exp=c+'/'+rid
    group='plots_test42'
    base=f'active/{SERIES}/{c}/results/{rid}'
    page='res_t1_state.html'
    cfg,logs,waves=reader.allowed_files(group,False)
    files={}
    for n in cfg+logs+waves+reader.RESULT+(group+'/'+page,):
        parent=f'{STORE}/checks/{exp}' if n in reader.RESULT+('run.log',) else base
        files[n]=save(parent+'/'+n,{'sample':n})
    t='2027-01-01T00:00:00+00:00'
    item=dict(case=c,run_id=rid,group=group,base=base,schema=2,files=files,
              created=t,finished=t,registered=t,origin='server-local',mechanical='PASS',
              lifecycle='AWAITING_SCIENTIFIC_REVIEW',execution_head='d'*40,physical_review='PENDING',
              rows=8,columns=181,raw_sha256=files['raw.csv']['sha256'])
    qa=dict(case=c,server_run=rid,mechanical='PASS',solver_exit=0,plot_exit=0,
            rows=8,columns=181,raw_sha256=item['raw_sha256'],bytes=files['raw.csv']['size'],
            html_sha256={page:files[group+'/'+page]['sha256']})
    meta=dict(case=c,server_run=rid,delivery='server-local',experiment_risk_level='NORMAL',
              execution_head=item['execution_head'],execution_host='remote_lab',default_pages=[page])
    def arrange(record_delta={},pub_delta={},meta_delta={},qa_delta={}):
        files['metadata.json']=save(files['metadata.json']['path'],meta|meta_delta)
        files['qa.json']=save(files['qa.json']['path'],qa|qa_delta)
        pin=save(record_path(c,rid),item|record_delta)
        pub=dict(case=c,run_id=rid,group=group,registry_sha256=pin['sha256'],raw_sha256=item['raw_sha256'],
                 windows_ps={page:[0,1]},files={page:files[group+'/'+page]})
        save(f'{STORE}/publications/{exp}/{group}.json',pub|pub_delta)
    def check(ok):
        r=reader.Reader(root)
        listing=r.dispatch('list_experiments',dict(root=ROOT))
        assert listing['total']==int(ok)
        try:
            x=r.dispatch('get_experiment_files',dict(root=ROOT,experiment=exp))
        except Denied:
            assert not ok
        else:
            assert ok and permits(grant,x)
            assert not permits(grant|dict(future_after_utc=None),x)
            assert not permits(grant|dict(exclude=[exp]),x)
            assert not permits(grant,x|dict(experiment=SEQUENCE,case=SEQUENCE.split('/')[0],run_id=SEQUENCE.split('/')[1]))
    arrange()
    check(True)
    for change in [dict(record_delta={'mechanical':'FAIL'}),dict(record_delta={'origin':'imported-migration'}),
                   dict(record_delta={'registered':grant['future_after_utc']}),dict(record_delta={'base':'replay/other'}),
                   dict(pub_delta={'registry_sha256':'0'*64}),dict(pub_delta={'raw_sha256':'0'*64}),
                   dict(meta_delta={'experiment_risk_level':'FORMAL'}),dict(qa_delta={'mechanical':'FAIL'})]:
        arrange(**change)
        check(False)
    arrange()
    save(reader.GRANT,grant|dict(exclude=[exp]))
    check(False)
    save(reader.GRANT,grant|dict(future_after_utc=None))
    check(False)
    save(reader.GRANT,grant)
    check(True)
    print('PASS: owner policy, future publication, scope, failure and revocation checks')

# A1 cannot be admitted by the R3 cutoff or by a different run's digest.
from lab_policy import A1_CASE, A1_SERIES
key=A1_CASE+'/'+rid
a1=dict(case=A1_CASE,run_id=rid,experiment=key,series=A1_SERIES,root=ROOT,source='remote_lab',
        mechanical='PASS',published=True,origin='server-local',experiment_risk_level='NORMAL',
        registered=t,registration_sha256='1'*64,raw_sha256='2'*64)
assert not permits(grant,a1)
single=parse_grant(encode(grant|dict(pins=grant['pins']|{key:'1'*64})))
assert permits(single,a1)
for delta in [dict(published=False),dict(mechanical='FAIL'),dict(series=SERIES_NAME),
              dict(registration_sha256='0'*64),dict(origin='other')]:
    assert not permits(single,a1|delta)
assert not permits(single|dict(exclude=[key]),a1)
for x in ['Other/'+rid,A1_CASE+'/20270101_000000_Other1']:
    try:parse_grant(encode(single|dict(pins=single['pins']|{x:'3'*64})))
    except ValueError:continue
    raise AssertionError('Unexpected extra grant')
print('PASS: only one A1 registration can be pinned')

from lab_policy import A2_CASES,A2_SERIES,A3_CASES
pinned=single
for case in A2_CASES+A3_CASES:
    key=case+'/'+rid
    row=a1|dict(case=case,experiment=key,series=A2_SERIES)
    assert not permits(pinned,row)
    pinned=parse_grant(encode(pinned|dict(pins=pinned['pins']|{key:'1'*64})))
    assert permits(pinned,row) and permits(pinned,a1)
    assert not permits(pinned,row|dict(series=SERIES_NAME))
    assert not permits(pinned,row|dict(registration_sha256='2'*64))
    assert not permits(pinned,row|dict(published=False))
    assert not permits(pinned|dict(exclude=[key]),row)
    try:parse_grant(encode(pinned|dict(pins=pinned['pins']|{case+'/20270101_000000_Other1':'3'*64})))
    except ValueError:continue
    raise AssertionError('duplicate dual-Local grant')
print('PASS: A2 and A3 exact pins only')
