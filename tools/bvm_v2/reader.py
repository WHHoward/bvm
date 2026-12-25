"""Read-only worker for two pinned runs and owner-approved future V2 publications."""
import os
import csv
from datetime import datetime, timezone, date
from decimal import Decimal
import io
import json
from pathlib import Path
import re
import signal
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import lab_policy as policy
from vault import (directory, valid, CASE, RUN, STORE, M207, SERIES, A1, A5, TS, CT, DUAL, A1_STATES, series_for, fetch, opened, need, Denied, record, encode)

ROOT=policy.ROOT
GRANT=STORE+'/bridge/grant.json'
RESULT=('RESULT_BRIEF.md','metadata.json','qa.json')

def allowed_files(group,legacy,a1=False):
    config=('EVENT_INDEX.csv','PROBE_MAP.csv','WRITE_INDEX.csv','probe_manifest.csv','PLOT_GROUPS.json',
            'CASE_MANIFEST.json','SOURCE_MANIFEST.json')
    if legacy:
        config+=('deck.cir','stimulus.inc')
    logs=('run.txt','josim.log',group+'/plot.log')
    if not legacy:
        logs+=('run.log',)
    waves=('raw.csv',)+tuple(group+'/res_'+k+'_state.csv' for k in ('t1','d2ff','result'))
    if a1:
        waves=('raw.csv',)+tuple(group+'/'+k+'.csv' for k in A1_STATES)
    return config+(group+'/PLOT_GROUPS.json',),logs,waves

PAGE={'offset','limit'}
READ={'start_line','lines'}
OPERATIONS={
 'list_experiments':PAGE|{'query','order','date_from','date_to'},
 'get_experiment_files':PAGE|{'experiment'},
 'get_experiment_config':PAGE|READ|{'experiment','file'},
 'get_experiment_result':PAGE|READ|{'experiment','file'},
 'get_experiment_logs':PAGE|READ|{'experiment','file'},
 'get_waveform_info':PAGE|{'path'},
 'read_waveform':{'path','signals','start','end','version','cursor','mode','max_points','max_bytes','row_start','row_end'}}
MAX_LINE=65536
CLEAN=re.compile(r"(?i)(/home/|/root/|/Users/|/mnt/|/tmp/|/etc/|/usr/|/var/|[a-z]:[\\/]|\\\\|\S+://|[\w+-]+@[\w.-]+|(?:\d{1,3}\.){3}\d{1,3}|\.env\b|\.ssh\b|\.codex\b|sk-[a-z0-9_-]{10,}|gh[pousr]_|github_pat_|-----BEGIN|api[ _-]?key|bearer |auth(?:orization)?[\s:=]|passwd|password|credential|secret|token\b|(?:user(?:name)?|author|email|phone|hostname|owner|identity|login)[\x22\x27]?\s*[:=]|口令|密钥|私钥|密码)")

def integer(n,low,high):
    need(type(n) is int and low<=n<=high,'OUT_OF_RANGE')
    return n

def validate(op,a):
    need(isinstance(op,str) and op in OPERATIONS and type(a) is dict and a.get('root')==ROOT)
    need(set(a)-{'root'} <= OPERATIONS[op],'INVALID_ARGUMENT')
    for k,lo,hi in [('limit',1,50),('offset',0,100000),('start_line',1,1000000),('lines',1,150),
                    ('max_points',1,500),('max_bytes',4096,20000),('cursor',0,2**53-1)]:
        if k in a:integer(a[k],lo,hi)

def page(items,a):
    i=a.get('offset',0)
    need(i<=len(items),'OUT_OF_RANGE')
    out=[]
    for x in items[i:i+a.get('limit',20)]:
        if len(encode(out+[x]))>15000:break
        out.append(x)
    end=i+len(out)
    need(out or i==len(items),'SIZE_LIMIT')
    return dict(items=out,total=len(items),truncated=end<len(items),next_offset=end if end<len(items) else None)

def number(x):
    need(type(x) in (int,float,str),'INVALID_NUMBER')
    s=str(x).strip()
    need(len(s)<=56 and re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,4})?',s),'INVALID_NUMBER')
    return Decimal(s)

def parse(row):
    need(0<len(row)<=MAX_LINE and b'\x00' not in row,'INVALID_CSV')
    return next(csv.reader([row.decode('utf-8-sig').rstrip('\r\n')],strict=True))

def stamp(row):
    need(0<len(row)<=MAX_LINE,'INVALID_CSV')
    return number(row.split(b',',1)[0].strip().strip(b'"').decode('ascii'))

def lower_bound(f,lo,hi,t):
    # Same lower-bound algorithm as the local WSL reader. The sealed file has
    # already passed the strict native-grid audit. No interpolation or rebinning.
    while hi-lo>2*MAX_LINE:
        mid=(lo+hi)//2
        f.seek(mid-1)
        need(len(f.readline(MAX_LINE+1))<=MAX_LINE,'INVALID_CSV')
        pos=f.tell()
        if pos>=hi:break
        if stamp(f.readline(MAX_LINE+1))<t:lo=f.tell()
        else:hi=pos
    f.seek(lo)
    while f.tell()<hi:
        pos=f.tell()
        if stamp(f.readline(MAX_LINE+1))>=t:return pos
    return hi

def filtered(line,leaf):
    if (len(line)>10000 or CLEAN.search(line) or any(ord(c)<32 and c!='\t' for c in line)):
        return '[redacted]'
    if leaf in ('run.txt','run.log','josim.log') or leaf.endswith('/plot.log'):
        if not line:return line
        if leaf=='run.txt' and re.fullmatch(r'(?:started|finished)=[0-9:T+.-]+|(?:solver_exit|plot_exit|exit)=-?[0-9]+|stage=完成',line):return line
        if leaf=='run.log' and re.fullmatch(r'res_(t1|d2ff|result)_state\.csv: [0-9]+ -> [0-9]+',line):return line
        if leaf in ('josim.log','run.log') and re.fullmatch(r'JoSIM: Josephson Junction Superconductive SPICE Circuit Simulator|v[0-9a-f.]+ compiled on [a-zA-Z0-9 :]+',line):return line
        if leaf.endswith('plot.log') and re.fullmatch(r'res(?:_[a-zA-Z0-9_]+)?\.html',line):return line
        return '[redacted]'
    return line

def text_page(data,leaf,a):
    need(b'\0' not in data)
    lines=data.decode('utf-8-sig').splitlines()
    start=a.get('start_line',1)
    need(start<=max(1,len(lines)),'OUT_OF_RANGE')
    result=[]
    for x in lines[start-1:start-1+a.get('lines',60)]:
        x=filtered(x,leaf)
        if len(encode(result+[x]))>15000:break
        result.append(x)
    need(result or not lines,'SIZE_LIMIT')
    nxt=start+len(result)
    return dict(lines=result,start_line=start,total_lines=len(lines),redacted=result.count('[redacted]'),
                next_line=nxt if nxt<=len(lines) else None,truncated=nxt<=len(lines))

def read_grant(root):
    try:
        return policy.parse_grant(fetch(root,GRANT,30720))
    except (OSError,ValueError,TypeError,KeyError,Denied):
        raise Denied('ROOT_DISABLED') from None

def candidates(root):
    with directory(root,[STORE,'registry']) as d:
        cases=sorted(n for n in os.listdir(d) if re.fullmatch(CASE,n))
    for c in cases:
        try:
            with directory(root,[STORE,'registry',c]) as d:
                ids=sorted(n[:-5] for n in os.listdir(d) if re.fullmatch(RUN+r'\.json',n))
        except (Denied,OSError):
            continue
        for rid in ids:
            yield c+'/'+rid

class Reader:
    def __init__(self,root):
        self.base=root
        self.grant=read_grant(root)

    def dispatch(self,op,a):
        validate(op,a)
        need(read_grant(self.base)==self.grant,'ROOT_DISABLED')
        if op!='list_experiments':
            exp=a.get('experiment')
            if op in ('read_waveform','get_waveform_info'):
                path=a.get('path')
                need(type(path) is str,'RUN_NOT_AUTHORIZED')
                exp='/'.join(path.split('/',2)[:2])
            need(type(exp) is str and re.fullmatch(policy.RUN_KEY,exp),'RUN_NOT_AUTHORIZED')
            try:
                run=Run(self.base,self.grant,exp)
            except (OSError,ValueError,TypeError,KeyError,Denied):
                if exp in self.grant['pins']:
                    raise
                raise Denied('RUN_NOT_AUTHORIZED') from None
            return run.dispatch(op,a)
        order=a.get('order','modified')
        need(order in ('modified','created','finished'),'INVALID_ARGUMENT')
        q=a.get('query','')
        need(type(q) is str and len(q)<=100 and not any(z in q for z in ('..','\\','\x00')) and not q.startswith('/'),'INVALID_ARGUMENT')
        lo=date.fromisoformat(a.get('date_from','0001-01-01'))
        hi=date.fromisoformat(a.get('date_to','9999-12-31'))
        need(lo<=hi,'OUT_OF_RANGE')
        rows=[]
        for exp in candidates(self.base):
            if q.casefold() not in exp.casefold():
                continue
            try:
                run=Run(self.base,self.grant,exp)
                def utc(key):
                    return datetime.fromisoformat(run.item[key]).astimezone(timezone.utc).isoformat()
                dates=dict(created=utc('created'),finished=utc('finished'),modified=utc('registered'))
                if lo<=date.fromisoformat(dates[order][:10])<=hi:
                    run.brief('raw.csv')
                    rows.append(run.common|dates)
            except (OSError,Denied,ValueError,TypeError,KeyError,AttributeError,OverflowError):
                continue
        rows.sort(key=lambda r:(r[order],r['experiment']),reverse=True)
        return dict(root=ROOT,source='remote_lab',order=order,date_basis='UTC; modified = registration time',
                    **page(rows,a))

class Run:
    def __init__(self,root,grant,exp):
        self.base=root
        need(exp not in grant['exclude'],'RUN_NOT_AUTHORIZED')
        c,rid=exp.split('/')
        pin=grant['pins'].get(exp)
        item,identity=record(root,c,rid,pin)
        self.item=item
        group=item['group']
        valid(c,rid,group)
        legacy=exp==policy.LEGACY
        prefix='replay' if legacy else 'active'
        series=series_for(c)
        if c==A1 or c in DUAL+CT:
            need(pin is not None,'RUN_NOT_AUTHORIZED')
        else:
            need(series==SERIES and series.split('/')[-1]==policy.SERIES_NAME)
        need(item['base']==f'{prefix}/{series}/{c}/results/{rid}')
        need(item['mechanical']=='PASS' and item['lifecycle']=='AWAITING_SCIENTIFIC_REVIEW')
        if legacy:
            need(pin and group==M207[2] and item['origin']=='imported-migration')
        else:
            need(item['origin']=='server-local')
            pub=json.loads(fetch(root,f'{STORE}/publications/{exp}/{group}.json',131072))
            need((pub['case'],pub['run_id'],pub['group'])==(c,rid,group)
                 and pub['registry_sha256']==identity and pub['raw_sha256']==item['raw_sha256'])
        self.config,self.logs,self.waves=allowed_files(group,legacy,c==A1 or c in DUAL)
        if c in A5+TS+CT:
            self.waves=('raw.csv',)
        self.all=self.config+RESULT+self.logs+self.waves
        self.pins={}
        for name in self.all:
            p=item['files'][name]
            expected=item['base']+'/'+name
            if legacy:
                if name in ('metadata.json','qa.json'):expected='audit/'+name
                if name=='RESULT_BRIEF.md':expected=name
            elif name in RESULT+('run.log',):
                expected=f'{STORE}/checks/{exp}/{name}'
            need(p['path']==expected and re.fullmatch(policy.DIGEST,p['sha256']))
            self.pins[name]=p
        need(self.pins['raw.csv']['sha256']==item['raw_sha256'])
        if not legacy:
            meta=json.loads(self.file('metadata.json'))
            qa=json.loads(self.file('qa.json'))
            need(all((x['case'],x['server_run'])==(c,rid) for x in (meta,qa))
                 and meta['delivery']=='server-local' and meta['experiment_risk_level']=='NORMAL'
                 and meta['execution_head']==item['execution_head'] and meta['execution_host']=='remote_lab'
                 and qa['mechanical']=='PASS' and qa['solver_exit']==qa['plot_exit']==0
                 and qa['raw_sha256']==item['raw_sha256'] and qa['columns']==item['columns']
                 and qa['rows']==item['rows'] and qa['bytes']==self.pins['raw.csv']['size'])
            pages=set(meta['default_pages'])
            need(pages and pages==set(pub['windows_ps'])==set(qa['html_sha256'])
                 and all(pub['files'][n]['sha256']==qa['html_sha256'][n]==item['files'][group+'/'+n]['sha256']
                         for n in pages))
        self.common=dict(root=ROOT,source='remote_lab',case=c,run_id=rid,experiment=exp,
                         registration_sha256=identity,raw_sha256=item['raw_sha256'],
                         commit=item['execution_head'],physical_review=item['physical_review'],
                         series=series.split('/')[-1],mechanical=item['mechanical'],registered=item['registered'],
                         origin=item['origin'],published=not legacy,experiment_risk_level='NORMAL' if not legacy else 'legacy')
        if legacy:
            self.common.pop('published')
        need(policy.permits(grant,self.common),'RUN_NOT_AUTHORIZED')

    def file(self,n):
        p=self.pins[n]
        return fetch(self.base,p['path'],1048576,p)

    def brief(self,n):
        p=self.pins[n]
        with opened(self.base,p['path'],p):pass
        return dict(path=self.common['experiment']+'/'+n,file=n,kind='wave' if n=='raw.csv' else 'state' if n in self.waves else 'log' if n in self.logs else 'text',
                    size=p['size'],version=p['version'],sha256=p['sha256'])

    def dispatch(self,op,a):
        exp=self.common['experiment']
        if op.startswith('get_experiment_'):
            items={'files':self.all,'config':self.config,'result':RESULT+self.waves,'logs':self.logs}[op.split('_')[-1]]
            if 'file' not in a:
                return self.common|page([self.brief(n) for n in items],a)
            n=a['file']
            need(n in items and n not in self.waves,'FILE_NOT_AUTHORIZED')
            return self.common|self.brief(n)|text_page(self.file(n),n,a)
        path=a.get('path')
        need(type(path) is str and path.startswith(exp+'/'),'RUN_NOT_AUTHORIZED')
        leaf=path[len(exp)+1:]
        need(leaf in self.waves,'FILE_NOT_AUTHORIZED')
        pin=self.pins[leaf]
        with opened(self.base,pin['path'],pin) as (f,s):
            return self.wave(f,s,leaf,a,op=='get_waveform_info')

    def wave(self,f,s,n,a,info):
        state=n!='raw.csv'
        hdr=parse(f.readline(MAX_LINE+1))
        first=f.tell()
        manifest=list(csv.DictReader(io.StringIO(self.file('probe_manifest.csv').decode())))
        width=12 if self.item['case'] in (A1,*DUAL) and n.endswith('/res_t1_state.csv') else 11
        need(hdr[0]=='time' and len(manifest)==self.item['columns'] and len(hdr)==(width if state else len(manifest)),'HEADER_MISMATCH')
        if not state:
            need(all(int(x['column'])==i+1 and x['signal']==hdr[i] for i,x in enumerate(manifest)),'HEADER_MISMATCH')
        seen={}; cols=[]
        for i,h in enumerate(hdr):
            if state:
                hit=[m for m in manifest if m['signal']==h]
                need(len(hit)==1,'HEADER_MISMATCH')
                u=hit[0]['unit']
            else:u=manifest[i]['unit']
            need(len(h)<=180 and filtered(h,'signal')==h and u in ('s','A','V','rad'),'HEADER_MISMATCH')
            need(not h.startswith('P(') or u=='rad','HEADER_MISMATCH')
            seen[h]=seen.get(h,0)+1
            cols.append(dict(index=i,name=h,unit=u,occurrence=seen[h]))
        need(cols[0]['unit']=='s','HEADER_MISMATCH')
        start=stamp(f.readline(MAX_LINE+1))
        f.seek(max(first,s.st_size-MAX_LINE-2))
        last=stamp(f.read(MAX_LINE+2).rstrip(b'\r\n').rsplit(b'\n',1)[-1])
        need(start<=last,'INVALID_CSV')
        rows=self.item['rows']
        if state:
            ref=json.loads(self.file('qa.json'))['states'][n.split('/')[-1]]
            need(ref['sha256']==self.pins[n]['sha256'],'FILE_CHANGED')
            rows=ref['rows']
        meta=self.common|self.brief(n)|dict(rows=rows,time_unit='s',time_range=[str(start),str(last)],
            data_kind='derived plateau-preserving current samples, not decoded bits' if state else 'raw JoSIM samples',
            phase='P(...) = rad, no event inference',signal_count=len(hdr)-1)
        if info:return meta|page(cols,a)
        need(a.get('mode','raw')=='raw','RAW_ONLY')
        selectors=a.get('signals')
        need(isinstance(selectors,list) and 1<=len(selectors)<=12,'INVALID_SIGNALS')
        sel=[0]
        for k in selectors:
            if isinstance(k,str):
                need(k in hdr,'SIGNAL_NOT_FOUND')
                need(hdr.count(k)==1,'AMBIGUOUS_SIGNAL')
                k=hdr.index(k)
            need(type(k) is int and 1<=k<len(hdr),'SIGNAL_NOT_FOUND')
            need(k not in sel,'DUPLICATE_SIGNAL')
            sel.append(k)
        cur=a.get('cursor',0)
        if cur or 'version' in a:need(a.get('version')==meta['version'],'STALE_VERSION')
        rowmode='row_start' in a or 'row_end' in a
        if rowmode:
            need(state and 'start' not in a and 'end' not in a,'INVALID_RANGE')
            left=integer(a.get('row_start'),1,rows)
            right=integer(a.get('row_end'),left,rows)
            need(s.st_size<=64*1024*1024,'SIZE_LIMIT')
            f.seek(first)
            j=1
            while (f.tell()<cur if cur else j<left):
                need(j<rows and 0<len(f.readline(MAX_LINE+1))<=MAX_LINE,'INVALID_CURSOR')
                j+=1
            need(left<=j<=right and (not cur or f.tell()==cur),'INVALID_CURSOR')
            meta.update(row_window=[left,right],first_row=j)
            lo,hi=start,last
        else:
            need('start' in a and 'end' in a,'INVALID_RANGE')
            lo,hi=number(a['start']),number(a['end'])
            need(start<=lo<=hi<=last,'OUT_OF_RANGE')
            meta['window']=[str(lo),str(hi)]
            pos=lower_bound(f,first,s.st_size,lo)
            if cur:
                need(pos<=cur<s.st_size,'INVALID_CURSOR')
                f.seek(cur-1)
                need(f.read(1)==b'\n','INVALID_CURSOR')
            else:f.seek(pos)
        limit=a.get('max_bytes',18000)
        meta.update(mode='raw',columns=[cols[i] for i in sel])
        cost=len(encode(meta))+320
        need(cost<limit,'SIZE_LIMIT')
        points=[];following=None;prev=lo
        while f.tell()<s.st_size:
            if rowmode and j+len(points)>right:break
            mark=f.tell()
            row=f.readline(MAX_LINE+1)
            t=stamp(row)
            need(t>=prev,'INVALID_CURSOR')
            if t>hi:
                need(not cur or points,'INVALID_CURSOR')
                break
            if len(points)>=a.get('max_points',150):
                following=mark;break
            fields=parse(row)
            need(len(fields)==len(hdr),'INVALID_CSV')
            point=[fields[i].strip() for i in sel]
            for value in point:number(value)
            delta=len(encode(point))+1
            if cost+delta>limit:
                need(points,'SIZE_LIMIT')
                following=mark;break
            points.append(point)
            cost+=delta;prev=t
        meta.update(points=points,returned=len(points),actual_range=[points[0][0],points[-1][0]] if points else [],
                    truncated=following is not None,next_cursor=following)
        need(len(encode(meta))<=limit,'SIZE_LIMIT')
        return meta

def main():
    signal.alarm(10)
    try:
        data=sys.stdin.buffer.read(16385)
        need(len(data)<=16384,'SIZE_LIMIT')
        op,a,policy_pin=json.loads(data)
        validate(op,a)
        root=Path(__file__).resolve().parents[2]
        reader=Reader(root)
        need(policy.policy_id(reader.grant)==policy_pin,'ROOT_DISABLED')
        body=encode(reader.dispatch(op,a))
        need(read_grant(root)==reader.grant,'ROOT_DISABLED')
        need(len(body)<=22000,'SIZE_LIMIT')
    except Denied as exc:
        body=encode(dict(error=str(exc)))
    except OSError:
        body=encode(dict(error='EVIDENCE_UNAVAILABLE'))
    except Exception:
        body=encode(dict(error='INVALID_ARGUMENT'))
    sys.stdout.buffer.write(body)

if __name__=='__main__':
    main()
