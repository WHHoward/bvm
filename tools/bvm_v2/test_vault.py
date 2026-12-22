"""Local synthetic file and HTTP cases. No simulation, network to lab, or account data."""
import tempfile
import sys
from pathlib import Path
import os
import json
import http.client
import threading
sys.path.insert(0,str(Path(__file__).resolve().parent))
from vault import fetch, store_new, identify, encode, sha, Denied
from serve import Local,Display,Handler

def reject(f):
    try:f()
    except (Denied,OSError,ValueError):return
    raise AssertionError('unexpected success')

with tempfile.TemporaryDirectory() as d:
    r=Path(d)
    (r/'run').mkdir()
    (r/'run/ok').write_text('test')
    (r/'soft').symlink_to('run/ok')
    (r/'dirlink').symlink_to('run')
    (r/'hard').hardlink_to(r/'run/ok')
    os.mkfifo(r/'pipe')
    for k in ['run/../soft','../run','/etc/passwd','.env','dirlink/ok','soft','hard','pipe','run/ok']:
        reject(lambda:fetch(r,k))
    (r/'now').write_text('current')
    pin=identify(r,'now')
    (r/'now').write_text('altered')
    reject(lambda:fetch(r,'now',pin=pin))
    store_new(r,'v2-store/one',b'first')
    reject(lambda:store_new(r,'v2-store/one',b'second'))
    assert fetch(r,'v2-store/one')==b'first'
    s=Local(('127.0.0.1',0),Handler)
    port=s.server_address[1]
    case,rid,group='SYN','20261201_010101_aaaaaa','plots_abcd'
    suffix=f'{case}/{rid}/{group}'
    data={'res.html':b'hello','plotly.min.js':b'test'}
    for name,b in data.items():store_new(r,'v2-store/plots/'+suffix+'/'+name,b)
    obj=dict(case=case,run_id=rid,group=group,windows_ps={'res.html':[0,1]},raw_sha256='0'*64,
             files={n:dict(size=len(b),sha256=sha(b)) for n,b in data.items()})
    store_new(r,'v2-store/publications/'+suffix+'.json',encode(obj))
    x=s.display=Display(r,dict(case=case,run=rid,group=group,local=port,port=port))
    threading.Thread(target=s.serve_forever,daemon=True).start()
    def request(path,verb='GET',headers={}):
        c=http.client.HTTPConnection('127.0.0.1',port,timeout=2)
        c.request(verb,path,headers=headers)
        result=c.getresponse()
        c.close()
        return result.status
    assert request(x.url)==200 and request(x.url+'res.html')==200
    for name in ['../','%2e%2e/','res.html?raw','raw.csv','.env','run.log','/','plotly.min.js/..']:
        assert request(x.url+name)==404
    assert request('/')==404 and request(x.url,'POST')==501
    assert request(x.url,headers={'Host':'test.invalid'})==404
    assert request(x.url,headers={'Sec-Fetch-Site':'cross-site'})==404
    f=r/'v2-store/plots'/suffix/'res.html'
    f.unlink()
    f.symlink_to(r/'now')
    assert request(x.url+'res.html')==404
    s.shutdown()
    s.server_close()
    print('PASS: exclusive publication, stale file, traversal, links, FIFO, token, method, host and origin')
