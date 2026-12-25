"""Native-grid instrumentation and topology traversal for timing extraction V0."""
import sys, re, json, collections, math, itertools, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sources import *
from bvmtools.sfq import PHI0
from ct_measure import BANDS
from ct_v8_measure import extrema
NA='N/A'
U='UNKNOWN'
NP='NOT_PROBED'
AMB='AMBIGUOUS'
OK='CONFIRMED'
VO='VOLTAGE_ONLY'
ST='STATE_BAND'
J='JJ_CROSSING'
V='V_PEAK'
S='SOURCE_TRIGGER'
def serial(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def pack(x):return '|'.join(map(str,x)) or 'NONE'
def flag(x):return isinstance(x,(int,float,np.number))
def delta(a,b):return round(float(b-a),6) if flag(a) and flag(b) else U
def voltage(net):return 'V('+net+')'
def current(x,l=9):return f'I(L{l}|{x})'
def phase(x,k='B_J1'):return f'{k}|{x}'
def scalar(q):return q[0] if len(q)==1 else U
def band(x,j=0):
    lo,hi=BANDS[j]
    return np.where(abs(x-lo)<=(hi-lo)/3,0,np.where(abs(x-hi)<=(hi-lo)/3,1,-1))
def state(x):
    return int(x[0]) if len(x) and x[0]>=0 and (x==x[0]).all() else U
def val(x):return int(x) if x>=0 else U
def number(bits):return sum(2**i*b for i,b in enumerate(bits)) if all(map(flag,bits)) else U
def moments(x):return [float(f(x)) for f in (np.min,np.median,np.max)]
def area(t,v):
    if len(t)<2:return 0.
    return float(((v[1:]+v[:-1])*np.diff(t)).sum()*.5/PHI0)

class Run:
    def __init__(self,a):
        self.a=a
        c=self.c=a['case']
        self.meta,buf=validate(a)
        self.sig=dict(zip(self.meta['labels'],buf))
        self.t=buf[0]
        self.ps=np.round(self.t*1e12,6)
        self.r=[]
        self.m=json.loads(location(a,'CASE_MANIFEST.json').read_bytes())
        self.plan=list(csv.DictReader(location(a,'EVENT_INDEX.csv').read_text().splitlines()))
        self.map={z['signal']:z for z in csv.DictReader(location(a,'PROBE_MAP.csv').read_text().splitlines())}
        assert set(self.sig)-{'time'}==set(self.map)-{'time'},(c,set(self.sig)-set(self.map),set(self.map)-set(self.sig))
        assert all(self.map[k]['unit']=={'P':'rad','I':'A','V':'V'}[k[0]] for k in self.sig if k!='time')
        self.ct=c.startswith('CT')
        self.hist={}
        self.histfile=NA
        if self.ct:
            h=next(INDEX.glob('CT_V*/'+c+'.json'),None)
            if h:
                d=json.loads(h.read_bytes())
                assert d['raw_sha256']==a['raw_sha256'] and d['run_id']==a['run_id']
                self.hist=d
                self.histfile=str(h.relative_to(ROOT))
        deck=location(a,'deck.cir').read_text().splitlines()
        ins=self.ins={z.split()[0]:z.split()[1:] for z in deck if z.startswith('X')}
        self.loads=[s.split() for s in deck if s.startswith('R')]
        self.sources=[s.split()[:3] for s in location(a,'stimulus.inc').read_text().splitlines() if s.startswith(('I','V'))]
        self.output=collections.defaultdict(list)
        self.input=collections.defaultdict(list)
        self.cells={k:v['sha256'] for k,v in a['files'].items() if k.startswith('sources_work/')}
        self.rev=hashlib.sha256(serial(sorted(self.cells.items())).encode()).hexdigest()[:16]
        self.top=hashlib.sha256(serial([sorted(ins.items()),sorted(self.loads),self.rev]).encode()).hexdigest()[:16]
        for x,p in ins.items():
            self.input[p[0]].append(x)
            if p[-1] in ('sJTL','CB','jtl2','dcsfq2','BQ'):
                self.output[p[1]].append(x)
        self.t1={}
        self.rows={}
        for x,p in ins.items():
            if p[-1]!='T1':continue
            i=int(re.search(r'_B(\d+)$',x)[1])
            mod='A' if x.startswith('XLA_') else 'B' if x.startswith('XLB_') else 'Local' if 'D2FF_FIG11_PROTO' in [v[-1] for v in ins.values()] and not any(y.startswith('XLA_') for y in ins) else 'Reducer'
            self.t1[mod,i]=x
        self.previous={}
        self.checks=collections.Counter()
        self.context={}
        self.windows={}
    def span(self,l,h):return slice(*np.searchsorted(self.ps,[l,h]))
    def child(self,node,kind):
        q=[x for x in self.input[node] if self.ins[x][-1]==kind]
        return scalar(q) if q else None
    def route(self,node):
        path=[]
        while True:
            links=[x for x in self.input[node] if self.ins[x][-1] in ('sJTL','jtl2','CB')]
            if len(links)!=1:break
            x=links[0]
            assert x not in path
            path.append(x)
            node=self.ins[x][1]
            if self.ins[x][-1]=='CB':break
        return path,node
    def control(self,pin):
        path=[]
        node=pin
        while len(self.output[node])==1:
            x=self.output[node][0]
            if self.ins[x][-1] not in ('jtl2','dcsfq2'):break
            path.insert(0,x)
            node=self.ins[x][0]
        for z in self.loads:
            if z[2]==node and z[1]!='0':node=z[1];path.insert(0,z[0]);break
        return node,path
    def set(self,mod,tx,op,t,b=NA,**kw):
        self.context=dict(module=mod,transaction=tx,operation=op,bit=b,trigger_ps=t,**kw)
    def add(self,table,kind,src=NA,dst=NA,t=NA,u=NA,sm=S,tm=V,status=AMB,**kw):
        ident=self.c+'#'+str(len(self.r)+1)
        srcid=self.c+'@'+str(self.context.get('trigger_ps',NA))+':'+str(src)+':'+str(sm)+':'+str(t)
        r=dict(table=table,event_id=ident,event_type=kind,source_event_id=srcid,source_signal=src,
            target_signal=dst,source_marker_type=sm,target_marker_type=tm,source_time_ps=t,target_time_ps=u,
            delay_ps=delta(t,u) if flag(t) and flag(u) else NA if t==NA or u==NA else U,
            matching_status=status,evidence_level=status,**self.context)
        r.update(kw)
        self.r.append(r)
        return r
    def win(self,l,h,pre=None,hist=None):
        key=(l,h,pre,hist)
        if key not in self.windows:self.windows[key]=Window(self,l,h,pre,hist)
        return self.windows[key]
    def state(self,sig,l,h,j=0,target=U,tail=5):
        if sig not in self.sig:return dict(initial_state=NP,final_state=NP,settled_ps=NP,target_held=NP)
        s=self.span(l,h)
        x=self.sig[sig][s]*1e6
        t=self.ps[s]
        b=band(x,j)
        start=state(band(self.sig[sig][self.span(l-5,l)]*1e6,j))
        ed=np.flatnonzero(np.diff(b))+1
        w=x[t>=h-tail]
        final=state(band(w,j))
        same=flag(final) and target==final
        settled=float(t[ed[-1]]) if len(ed) else float(t[0])
        changes=[[float(t[k]),val(b[k-1]),val(b[k])] for k in ed]
        return dict(initial_state=start,final_state=final,settled_ps=settled if flag(final) else U,
            already_in_band=not len(ed) and flag(final),target_held=same if flag(target) else U,
            target_held_from_ps=settled if same else U,expected_state=target,band_trace=changes,
            last_target_entry_ps=next((z[0] for z in reversed(changes) if z[2]==target),NA) if flag(target) else U,
            tail_start_ps=h-tail,tail_end_ps=h,tail_uA=moments(w),window_start_ps=l,window_end_ps=h)
    def at(self,x,t):
        if not flag(t):return U
        k=current(x)
        if k not in self.sig:return NP
        i=int(np.searchsorted(self.ps,t))
        return val(band(self.sig[k][max(i-1,0)]*1e6))

class Window:
    def __init__(self,r,l,h,pre,hist):
        self.r=r
        self.l=l
        self.h=h
        self.s=r.span(l,h)
        self.ps=r.ps[self.s]
        self.t=r.t[self.s]
        self.hist=r.hist.get(hist,{})
        self.pre=pre or (l-5,l)
        self.vv={}
        self.jj={}
    def v(self,node):
        if node in self.vv:return self.vv[node]
        sig=voltage(node)
        if sig not in self.r.sig:return None
        x=self.r.sig[sig][self.s]
        pos=x>=.00030
        e=np.diff(np.r_[False,pos,False].astype(int))
        spans=[]
        for i,k in zip(np.flatnonzero(e==1),np.flatnonzero(e==-1)):
            m=i+int(np.argmax(x[i:k]))
            spans.append([float(self.ps[i]),float(self.ps[k-1]),float(self.ps[m]),float(x[m]*1e3),area(self.t[i:k],x[i:k])])
        hi,lo=extrema(x)
        idx=np.sort(np.r_[hi[abs(x[hi])>=.0003],lo[abs(x[lo])>=.0003]])
        ref=self.hist.get('voltage_mV',{}).get(node,{})
        if ref and 'area_phi0' in ref:
            total,plus,minus=[ref[k] for k in ('area_phi0','pos_phi0','neg_phi0')]
            self.r.checks['reused_integrals']+=1
        else:total,plus,minus=[area(self.t,z) for z in (x,x.clip(min=0),x.clip(max=0))]
        pts=[s[2] for s in spans]
        obj=dict(start_ps=self.l,end_ps=self.h,segments=spans,peaks=pts,
                 extrema=[[float(self.ps[k]),float(x[k]*1e3)] for k in idx],
                 signed_area_phi0=total,positive_phi0=plus,negative_phi0=minus,
                 activity_gaps_ps=np.diff(pts).round(6).tolist())
        self.vv[node]=obj
        if '|' not in node:
            self.r.add('VOLTAGE_ACTIVITY','native_regions',NA,sig,NA,scalar(pts),NA,V,VO,**obj)
        return obj
    def ph(self,k):
        if k in self.jj:return self.jj[k]
        key='P('+k+')'
        if key not in self.r.sig:return None
        r=self.r
        q=self.hist.get('junctions',{}).get(k)
        v=self.v(k)
        if q:
            edges=q['crossings'];n=q['turns'];zero=q['baseline_rad']
            r.checks['reused_junctions']+=1
        else:
            # Same unwrap and half-turn bands as ct_v5_measure.activity, on a contiguous grid.
            p=r.sig[key]
            st=r.span(*self.pre)
            a=np.unwrap(p[st.start:self.s.stop])
            zero=float(np.median(a[:st.stop-st.start]))
            z=(a[self.s.start-st.start:]-zero)/(2*np.pi)
            bars=np.floor(z+.5).astype(int)
            n=float(z[-1]-z[0])
            edges=[[float(self.ps[i]),int(bars[i-1]),int(bars[i])] for i in np.flatnonzero(np.diff(bars))+1]
        turns=[t for t,i,j in edges if j>i]
        neg=[t for t,i,j in edges if j<i]
        integral=v['signed_area_phi0'] if v else NP
        err=n-integral if v else NP
        agree=bool(v and not neg and abs(n-len(turns))<=.2 and abs(err)<=.03 and abs(integral-len(turns))<=.2 and all(j-i==1 for t,i,j in edges))
        info=dict(positive_ps=turns,negative_ps=neg,crossings=edges,net_turns=n,delta_rad=n*2*np.pi,
                  signed_area_phi0=integral,residual_turns=err,baseline_rad=zero,consistent=agree)
        self.jj[k]=info
        rec=r.map[key]
        if v:
            assert all(rec[q]==r.map[voltage(k)][q] for q in ('positive_from','negative_to'))
        r.add('JUNCTION_ACTIVITY','signed_crossings',NA,key,NA,scalar(turns),NA,J,OK if agree and turns else AMB,
              start_ps=self.l,end_ps=self.h,positive_from=rec['positive_from'],negative_to=rec['negative_to'],
              voltage_details=v or NP,**info)
        return info

def peaks(v):return v['peaks'] if v else []
def peak(v):return scalar(peaks(v)) if v else NP
def flux(v):return v['signed_area_phi0'] if v else NP
def times(q):return q['positive_ps'] if q else []
def seq(q):return times(q) if q else NP
def good(q):return bool(q and q['consistent'])
def unit(v,n):return v and abs(flux(v)-n)<=.2
def marker(v):return v['segments'][0][0] if peaks(v) else U if v else NP
def status(v):return NP if not v else VO if len(peaks(v))<=1 else AMB
def presence(v):return peaks(v) if v else NP
