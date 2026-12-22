"""Local Windows operator. Adds a staging entry to the existing A3 install, then selects it on approval."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import sys

HERE=Path(__file__).resolve().parent
A3='89185c59aa5d0e34bebc03cd1bed6b624322808a5b5985b208c3b3d3bb654356'
ADAPTER='ee63cb358f51d14d6f678bf6b612f82597e049c004ef2e8f9edcb94a06f96533'

def require(cond,msg):
    if not cond:raise SystemExit(msg)
def digest(data):return hashlib.sha256(data).hexdigest()
def save(path,data):
    if path.exists():
        require(path.read_bytes()==data,'File exists and differs: '+path.name)
    else:
        with path.open('xb') as f:f.write(data)
def replace(path,data):
    tmp=path.with_name(path.name+'.v2tmp')
    save(tmp,data)
    os.replace(tmp,path)

def build(phase):
    old=(phase/'adapter.py').read_bytes()
    require(digest(old)==ADAPTER,'Review upstream A3 adapter change first.')
    s=old.decode('utf-8-sig').replace('\r\n','\n')
    s='import lab_client\n'+s
    s=s.replace("discover A3","discover A3+lab")
    s=s.replace("'roots':public()","'roots':public()+lab_client.roots()")
    key='                else:\n                    async with gate:result=await asyncio.to_thread(invoke,name,a)'
    require(s.count(key)==1,'Upstream dispatch changed')
    block="""                elif a.get('root')==lab_client.ROOT:
                    async with gate:result=await asyncio.to_thread(lab_client.invoke,name,a)
                    if 'error' in result:
                        host.log.warning('%s remote_error=%s',label,result['error'])
                        return types.CallToolResult(isError=True,content=[types.TextContent(type='text',
                            text=json.dumps(result,separators=(',',':')))])
"""
    s=s.replace(key,block+key)
    compile(s,'adapter_v2.py','exec')
    return s.encode()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=['stage','enable','disable','rollback'])
    ap.add_argument('bridge',type=Path)
    ap.add_argument('--grant',type=Path)
    a=ap.parse_args()
    r=a.bridge.resolve()
    phase=r/'phase3'
    base=(phase/'server_A3.py').read_bytes()
    require(digest(base)==A3,'Unknown base entry; review before editing.')
    new=base.replace(b'    import adapter\r\n',b'    import adapter_v2 as adapter\r\n')
    if new==base:new=base.replace(b'    import adapter\n',b'    import adapter_v2 as adapter\n')
    require(base!=new,'No A3 adapter import')
    current=(r/'server.py').read_bytes()
    require(current in (new,base),'Entry changed; refusing overwrite.')
    grant=phase/'lab_grant.json'
    if a.action in ('disable','rollback'):
        if grant.exists():replace(grant,b'{"enabled":false}\n')
        if a.action=='rollback':replace(r/'server.py',base)
        print('Server data disabled. Restart only for rollback.')
        return
    client=(HERE/'lab_client.py').read_bytes()
    save(phase/'lab_client.py',client)
    save(phase/'adapter_v2.py',build(phase))
    save(r/'server_stage_v2.py',new)
    if a.action=='stage':
        require(a.grant,'Supply the reviewed local grant file')
        g=json.loads(a.grant.read_text(encoding='utf-8-sig'))
        require(g['root']=='lab.bvm.runs' and g['experiment']=='M207_T200/20261222_161807_kUoj0h'
                and g['scope']=='m207-r1' and g['enabled'] is True and re.fullmatch('[a-f0-9]{64}',g['sha256']),'Invalid grant')
        data=(json.dumps(g,indent=2)+'\n').encode()
        if grant.exists() and json.loads(grant.read_bytes()).get('enabled') is False:replace(grant,data)
        else:save(grant,data)
        print('Staged. A3 server.py unchanged.')
    if a.action=='enable':
        require(grant.is_file() and json.loads(grant.read_bytes()).get('enabled') is True,'No active grant')
        replace(r/'server.py',new)
        print('V2 selected. Restart the existing bridge.')
if __name__=='__main__':main()
