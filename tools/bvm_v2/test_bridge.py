"""Run from Windows with the installed Bridge venv. Prints no waveform values."""
import asyncio
import json
from pathlib import Path
import subprocess
import sys
import time
from unittest.mock import patch
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

path=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(path/'phase3'))
import lab_client as lab

async def main():
    for ex,expected in [(subprocess.CalledProcessError(255,'ssh'),'REMOTE_UNAVAILABLE'),
                        (subprocess.TimeoutExpired('ssh',15),'REMOTE_TIMEOUT')]:
        with patch.object(lab.subprocess,'run',side_effect=ex):
            err=lab.invoke('list_experiments',dict(root=lab.ROOT))
            assert err['error']==expected and err['fallback'] is False
    with patch.object(lab,'active',return_value=None):
        assert lab.roots()==[] and lab.invoke('list_experiments',dict(root=lab.ROOT))['error']=='ROOT_DISABLED'
    server=path/('server.py' if '--live' in sys.argv else 'server_stage_v2.py')
    params=StdioServerParameters(command=sys.executable,args=['-B','-I',str(server)])
    async with stdio_client(params) as io,ClientSession(*io) as c:
        await c.initialize()
        tools=(await c.list_tools()).tools
        assert len(tools)==18 and all(t.annotations.readOnlyHint for t in tools)
        async def ask(name,expected=None,**args):
            if name not in ('list_roots','ping'):args.setdefault('root',lab.ROOT)
            t=time.monotonic()
            res=await c.call_tool(name,args)
            raw=res.content[0].text
            assert bool(res.isError)==bool(expected), (name,raw[:150] if res.isError else 'unexpected success')
            assert len(raw.encode())<=args.get('max_bytes',22000)
            x=json.loads(raw)
            if expected:assert x['error']==expected and x['fallback']==False,(x,expected)
            elif args.get('root')==lab.ROOT:assert x['source']=='remote_lab'
            print(name,expected or 'ok',len(raw.encode()),round(time.monotonic()-t,3),flush=True)
            return x
        roots=(await ask('list_roots'))['roots']
        assert len([x for x in roots if x['source']=='local_wsl'])==12
        assert [x['root'] for x in roots if x['source']=='remote_lab']==[lab.ROOT]
        assert (await ask('ping'))['reply']=='pong'
        assert (await ask('get_git_status',root='bvm_project',limit=1))['dirty'] is False
        assert (await ask('get_project_memory',root='bvm_memory',path='BVM_CURRENT_CONTEXT.md',lines=1))['lines']
        exp=lab.EXP
        listing=await ask('list_experiments',order='finished',query='M207_T200')
        assert listing['total']==1 and listing['items'][0]['experiment']==exp
        assert not (await ask('list_experiments',query='M900'))['items']
        items=(await ask('get_experiment_files',experiment=exp,limit=50))['items']
        assert len(items)==20 and not any(x['file'].endswith(('.html','.js','.env','.sh')) for x in items)
        for f in items:
            leaf=f['file']
            if f['kind'] in ('wave','state'):continue
            mode='logs' if f['kind']=='log' else 'result' if leaf in ['metadata.json','qa.json','RESULT_BRIEF.md'] else 'config'
            r=await ask('get_experiment_'+mode,experiment=exp,file=leaf,lines=150)
            assert r['lines'] and r['sha256']==f['sha256']
            assert '/home/' not in str(r['lines']) and '@' not in str(r['lines'])
            if leaf=='EVENT_INDEX.csv':assert r['total_lines']==14
            if leaf=='PROBE_MAP.csv':assert r['total_lines']==182 and r['next_line']>1
            if leaf=='qa.json':assert r['raw_sha256'].startswith('f0aff09edd24')
        raw=exp+'/raw.csv'
        head=await ask('get_waveform_info',path=raw,limit=50)
        assert head['rows']==209998 and head['signal_count']==180 and head['time_unit']=='s'
        for sel,lo,hi in [('I(L9|XT1_B0)', '1.76e-9','1.79e-9'),
                          ('I(L7|XD2_B0)','1.86e-9','1.89e-9'),
                          ('I(L3|XRESULT_B0)','1.96e-9','1.99e-9'),
                          ('P(BJ3|XBQ_R0C0)','2e-9','2.001e-9')]:
            x=await ask('read_waveform',path=raw,version=head['version'],signals=[sel],start=lo,end=hi,max_points=12)
            assert x['returned']==12 and x['columns'][1]['unit']==('rad' if sel.startswith('P(') else 'A')
        for obj in items:
            if obj['kind']!='state':continue
            z=await ask('get_waveform_info',path=obj['path'])
            assert z['data_kind'].startswith('derived')
            y=await ask('read_waveform',path=obj['path'],signals=[1,10],start='1.99e-9',end='2.04e-9',max_points=12)
            assert y['returned']>0 and y['columns'][1]['unit']=='A'
        query=dict(path=raw,version=head['version'],signals=[f'V(OUT_B{i})' for i in range(10)],
                   start='2e-9',end='2.06e-9',max_points=40)
        a=await ask('read_waveform',**query)
        b=await ask('read_waveform',cursor=a['next_cursor'],**query)
        assert len(a['points'][0])==11 and a['returned']==b['returned']==40
        assert abs(float(b['actual_range'][0])-float(a['actual_range'][1])-1e-14)<1e-21
        assert all(x['unit']=='V' for x in a['columns'][1:])
        for field,err in [({'signals':['NO_SUCH_SIGNAL']},'SIGNAL_NOT_FOUND'),({'end':'3e-9'},'OUT_OF_RANGE'),
                          ({'version':'stale'},'STALE_VERSION'),({'mode':'minmax'},'RAW_ONLY'),
                          ({'path':'/etc/passwd'},'RUN_NOT_AUTHORIZED'),({'path':exp+'/../../raw.csv'},'FILE_NOT_AUTHORIZED')]:
            await ask('read_waveform',err,**(query|field))
        await ask('get_experiment_config','FILE_NOT_AUTHORIZED',experiment=exp,file='run.sh')
        await ask('list_files','ACCESS_DENIED',directory='samples')
        await ask('get_experiment_files','RUN_NOT_AUTHORIZED',experiment='M207_T200/20261218_163437_jCOfvu')
        assert (await ask('list_experiments',root='bvm_manual',query='M207_T200'))['total']>0
        print('BRIDGE PASS')
asyncio.run(main())
