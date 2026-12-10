import json, pathlib, subprocess,tempfile,time,urllib.request,sys
import websocket
import pandas as pd,numpy as np
d=pathlib.Path(__file__).resolve().parent
root=d.parents[2]
exe=next(pathlib.Path.home().glob('.cache/puppeteer/chrome/linux-*/chrome-linux64/chrome'))
result=[]
for case,name in [('U0','res.html'),('U1','res_column_C0.html'),('MIX','res_storage.html')]:
 r=root/'runs'/f'C2_LOCAL4X4_{case}_A01'
 p=r/name
 m=next(q for q in json.loads((r/'review_manifest.json').read_text())['pages'] if q['file']==name)
 with tempfile.TemporaryDirectory() as tmp:
  with tempfile.TemporaryFile() as log:
   proc=subprocess.Popen([str(exe),'--headless','--no-sandbox','--disable-dev-shm-usage','--remote-allow-origins=*',
     '--use-angle=swiftshader','--enable-unsafe-swiftshader','--window-size=1600,1000','--remote-debugging-port=0','--user-data-dir='+tmp,'about:blank'],stdout=log,stderr=log)
   try:
    portfile=pathlib.Path(tmp)/'DevToolsActivePort'
    for i in range(200):
     if portfile.exists(): break
     if proc.poll() is not None: raise RuntimeError('Chrome launch: '+str(proc.returncode))
     time.sleep(.1)
    port=portfile.read_text().splitlines()[0];tabs=json.load(urllib.request.urlopen(f'http://127.0.0.1:{port}/json/list'))
    ws=websocket.create_connection(tabs[0]['webSocketDebuggerUrl'],timeout=240,suppress_origin=True)
    seq=0
    def rpc(method,params={}):
     global seq
     seq+=1; ws.send(json.dumps(dict(id=seq,method=method,params=params)))
     while True:
      ans=json.loads(ws.recv())
      if ans.get('id')==seq:
       if 'error' in ans: raise RuntimeError(ans['error'])
       return ans.get('result',{})
    def js(expr):
     val=rpc('Runtime.evaluate',dict(expression=expr,returnByValue=True,awaitPromise=True))
     if 'exceptionDetails' in val: raise RuntimeError(str(val)[:500])
     return val['result'].get('value')
    rpc('Network.enable')
    rpc('Network.emulateNetworkConditions',dict(offline=True,latency=0,downloadThroughput=0,uploadThroughput=0))
    rpc('Page.navigate',dict(url=p.as_uri()))
    for _ in range(160):
     state=js("document.body?.dataset.ready || document.body?.dataset.error || ''")
     if state: break
     time.sleep(.5)
    assert state=='1',state
    data=js("g.data.map(d=>[d.name,d.x.length,...[0,Math.floor(d.x.length/2),d.x.length-1].flatMap(i=>[d.x[i],d.y[i]])])")
    raw=pd.read_csv(r/'raw.csv',usecols=['time',*m['signals']],float_precision='round_trip')
    raw=raw[(raw.time*1e12>=m['start_ps'])&(raw.time*1e12<=m['last_ps'])]
    assert len(data)==len(m['signals'])
    for sig,n,*pairs in data:
     assert n==len(raw)==m['samples']
     ids=[0,n//2,n-1]
     xx=raw.time.to_numpy()[ids]*1e12;yy=raw[sig].to_numpy()[ids]
     if sig.startswith('P'):yy=yy/(2*np.pi)
     assert np.allclose(pairs,np.stack((xx,yy),axis=1).ravel(),rtol=1e-13,atol=1e-18)
    btns=js("Array.from(document.querySelectorAll('td button')).map(b=>b.textContent)")
    knots=js("layout.shapes.map(s=>s.x0)")
    ev=json.loads((r/'event_schedule.json').read_text())['events']
    relevant=[e for e in ev if m['start_ps']-1e-6<=e['start_ps']<=m['last_ps']]
    assert knots==[e['start_ps'] for e in relevant] and len(knots)==len(btns)
    a=knots[-1]
    js("document.querySelectorAll('td button')[document.querySelectorAll('td button').length-1].click()")
    assert js("g.layout.xaxis.range")==[a,a+100]
    js("document.querySelector('p button').click()")
    assert np.allclose(js("g.layout.xaxis.range"),[m['start_ps'],m['last_ps']])
    js("Plotly.restyle(g,{visible:'legendonly'},[0]).then(()=>true)")
    assert js("g.data[0].visible")=='legendonly'
    assert js("!!g.querySelector('canvas')") and js("g.data.every(d=>d.hovertemplate.includes('ps'))")
    result.append(dict(run=r.name,file=name,offline_open=True,raw_spotcheck_all_traces=len(data),event_lines=len(knots),
                event_zoom_reset=True,trace_toggle=True,canvas_present=True,hover_template_present=True,engine='Chrome '+js("navigator.userAgent")))
    print(case,name,"PASS",flush=True)
    ws.close()
   finally:
    proc.terminate();proc.wait(timeout=20)
(d/'analysis/browser_qa.json').write_text(json.dumps(result,indent=2)+'\n')
