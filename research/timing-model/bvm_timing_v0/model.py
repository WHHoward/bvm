"""Ideal pulse conservation with separate time, loading and uncertainty screens."""
from heapq import heappop, heappush
from pathlib import Path
from itertools import combinations
from math import isfinite
import json

HERE = Path(__file__).parent
UNKNOWN = 'UNKNOWN'
ARR = ('DATA_CB_ARRIVAL', 'CARRY_CB_ARRIVAL', 'SHIFT_CB_ARRIVAL', 'DIRECT_ARRIVAL')
N, L, H = ('time_'+k+'_ps' for k in ('nominal','earliest','latest'))


def parameters(file=None):
    return json.loads(Path(file or HERE/'parameters_v0.json').read_text())


def ps(x):
    return round(x, 6)


def weights(value):
    if len(value) != 4:
        raise ValueError('four rows required')
    out = []
    for word in value:
        if isinstance(word, list):
            if len(word)!=4 or any(b not in [0,1] for b in word):
                raise ValueError('C0..C3 binary row required')
            word = sum(b<<i for i,b in enumerate(word))
        if type(word)!=int or not 0<=word<16:
            raise ValueError('unsigned four-bit weight')
        out.append(word)
    return out


def masks(words, mask):
    if len(mask)!=4 or set(mask)-set('01'):
        raise ValueError('row_mask is R0..R3')
    return [''.join(str((word>>c)&1) if a=='1' else '0' for a,word in zip(mask,weights(words)))
            for c in range(4)]


def route(depth, p):
    if type(depth)!=int or depth<1 or depth not in p['allowed_sjtl_depths']:
        raise LookupError(f'uncharacterized sJTL depth {depth}')
    x=p['params']
    return ps(x['first']['value']+(depth-1)*x['stage']['value']+x['tail']['value'])


def screen(pair, params, threshold=None, interval=True):
    key=pair['class']
    limit = threshold if key=='cross' and threshold is not None else params[key]['value']
    gap=pair['gap_ps']
    worst=pair['gap_min_ps'] if interval else gap
    if gap<limit:
        status='NOMINAL_COLLISION_RISK'
    elif worst<limit:
        status='UNCERTAINTY_COLLISION_RISK'
    elif key=='same':
        status='UNCHARACTERIZED'
    else:
        status='NO_FLAG_AT_NOMINAL'
    return dict(constraint_ps=limit, nominal_margin_ps=ps(gap-limit),
                worst_margin_ps=ps(worst-limit), risk=status)


def simulate(config, library=None):
    p=library or parameters()
    try:
        return Engine(config,p).run()
    except (KeyError, LookupError) as e:
        return dict(summary=dict(status=UNKNOWN,reason=str(e),ideal_result=UNKNOWN,
                      physical_result_prediction=UNKNOWN,timing_risk='UNCHARACTERIZED'),
                    events=[],collisions=[],state_trace=[])


class Engine:
    def __init__(self,c,p):
        self.c,self.p=c,p
        self.width=c.get('width',10)
        self.initial=c.get('initial',0)
        if type(self.width)!=int or not 1<=self.width<=64 or type(self.initial)!=int or not 0<=self.initial<2**self.width:
            raise ValueError('invalid width or initial state')
        self.start=c.get('count_ps',0)
        self.queue=[]
        self.events=[]
        self.trace=[]
        self.arrivals=[[] for _ in range(self.width)]
        self.counts=[0]*self.width
        self.logical=self.initial
        self.overflow=0
        self.interval=c.get('mode','interval')=='interval'
        self.policy=c.get('propagation',p['propagation'])
        if c.get('mode','interval') not in ('nominal','interval') or self.policy not in ('additive','fixed'):
            raise ValueError('invalid interval policy')
        if self.width==10:
            self.depths=c.get('carry_depths',p['local_depths'])
        else:
            self.depths=c['carry_depths']
        if len(self.depths)!=self.width-1:
            raise ValueError('one depth per inter-bit route')
        default='REDUCER_PROXY' if self.width==11 else 'LOCAL_PROXY'
        self.loads=c.get('loads',[default]*self.width)
        self.fan=c.get('cb_counts',[1,3,3,3]+[2]*6 if self.width==10 else [2]+[3]*9+[1] if self.width==11 else [2]*self.width)
        if len(self.loads)!=self.width or len(self.fan)!=self.width:
            raise ValueError('one load and CB count per bit')
        for depth in self.depths:
            route(depth,p)
        self.used=set()
        self.warnings=set()
        self.controls={}
        self.control_flags=[]

    def value(self,name):
        self.used.add(name)
        value=self.p['params'][name]['value']
        if value is None:
            raise LookupError('unknown parameter '+name)
        if isinstance(value,list):
            if any(x is None for x in value):raise LookupError(name)
        elif value<0 or not isfinite(value):raise ValueError('invalid delay '+name)
        return value

    def emit(self,kind,bit,branch,marker,t,param,parent=None,delta=0,bounds=None,depth=0,level='PROVISIONAL'):
        if not isfinite(t):
            raise ValueError('nonfinite event')
        lo,hi=bounds if bounds is not None and self.interval else (t-delta,t+delta) if self.interval else (t,t)
        if not ps(lo)<=ps(t)<=ps(hi):
            raise ValueError('invalid event interval')
        uid=len(self.events)+1
        module=self.c.get('module','Local')
        event=dict(event_id=uid,parent_event_id=parent['event_id'] if parent else None,event_type=kind,
                   source_module=parent['target_module'] if parent else 'external',
                   source_bit=parent['target_bit'] if parent else None,target_module=module,target_bit=bit,
                   input_branch=branch,marker_type=marker,route_depth=depth,parameter_id=param,
                   evidence_level=level,**{N:ps(t),L:ps(lo),H:ps(hi)})
        self.events.append(event)
        if kind in ARR:
            if not 0<=bit<self.width or t<self.start:
                raise ValueError('invalid arrival')
            heappush(self.queue,(event[N],uid,event))
        return event

    def direct(self,bit,t,branch,root,param,err=0,level='PROVISIONAL',depth=0):
        self.counts[bit]+=1
        kind={'Shift':'SHIFT_CB_ARRIVAL','Carry':'CARRY_CB_ARRIVAL',
              'Direct':'DIRECT_ARRIVAL'}.get(branch,'DATA_CB_ARRIVAL')
        return self.emit(kind,bit,branch,'sJTL.BJ1' if kind=='DIRECT_ARRIVAL' else 'CB_PEAK',
                         t,param,root,err,depth=depth,level=level)

    def seed(self):
        c=self.c
        start=self.emit('COUNT_SOURCE',None,'Count','SOURCE',self.start,'schedule',level='CONFIGURED')
        if sum(k in c for k in ('injections','replay_peaks','pwl','weights'))!=1:
            raise ValueError('choose one input representation')
        if 'injections' in c:
            for a in c['injections']:
                self.direct(a['bit'],a['ps'],a['branch'],start,'external',a.get('error_ps',0),'CONFIGURED')
            return
        if 'pwl' in c:
            for side,stamps in c['pwl'].items():
                for t in stamps:
                    prev=self.emit('PWL_SOURCE',0,side,'SOURCE',t,'schedule',start)
                    for k,m in [('pwl','jtl2.B01'),('jtl','jtl2.B02'),('link','sJTL.BJ1')]:
                        if k=='link' and side=='Direct':
                            break
                        prev=self.emit('JTL_ACTIVITY',0,side,m,prev[N]+self.value(k),k,prev)
                    key='link' if side=='Direct' else 'tail'
                    self.direct(0,prev[N]+self.value(key),side,prev,key)
            return
        if 'replay_peaks' in c:
            for bit,points in enumerate(c['replay_peaks']):
                for t in points:
                    self.direct(bit,t,'Data',start,'CB_activity',level='OBSERVED')
            return
        if self.width<4 or c.get('column_sjtl',[1,2,2,1])!=self.p['array']['local_sjtl']:
            raise LookupError('unsupported column topology')
        extra=c.get('extra_sjtl',[0]*4)
        if len(extra)!=4 or any(type(d)!=int or d<0 for d in extra):
            raise ValueError('extra_sjtl')
        for i,mask in enumerate(masks(c['weights'],c['row_mask'])):
            points=self.p['array']['lut'].get(mask)
            if not isinstance(points,list) or len(points)!=mask.count('1'):
                raise LookupError('unknown mask '+mask)
            ext=extra[i]
            for offset in points:
                t=self.start+offset+(self.value('stage')*ext if ext else 0)
                self.direct(i,t,'Data',start,'lut.'+mask+('+extra_stage' if ext else ''),
                            self.value('array_error'),'EXTRAPOLATED' if ext else 'CALIBRATED',ext)

    def accept(self,a):
        i=a['target_bit']
        pre=(self.logical>>i)&1
        name=self.loads[i]
        proxy=name in ('LOCAL_PROXY','REDUCER_PROXY','B2_PROXY')
        if name=='DIRECT':
            delay=self.value('direct')
            key='direct'
        else:
            key='CT15' if proxy else name
            if key not in ('CT15','CT16','CT17'):
                raise LookupError('unknown receiver '+key)
            if not proxy and self.fan[i]!=dict(CT15=3,CT16=2,CT17=2)[key]:
                raise LookupError('receiver mismatch')
            delay=self.value(key)[pre]
        self.logical ^= 1<<i
        a.update(pre_state=pre,post_state=1-pre,cb_count=self.fan[i],load=name)
        t=ps(a[N]+delay)
        bounds=(a[L]+delay,a[H]+delay)
        history=self.arrivals[i]
        if history:
            prev=history[-1]
            if a[N]<prev['j1_ps']:
                self.warnings.add('PENDING_UPDATE')
            if t<=prev['j1_ps']:
                self.warnings.add('COMPLETION_ORDER')
        a['j1_ps']=t
        history.append(a)
        j1=self.emit('T1_INPUT',i,a['input_branch'],'J1',t,key+('.proxy' if proxy else ''),a,bounds=bounds)
        self.emit('T1_STATE_TRANSITION',i,a['input_branch'],'LOGICAL_TOGGLE',t,'ideal',j1,bounds=bounds,
                  level='IDEAL_LOGIC')
        self.trace.append(dict(arrival_id=a['event_id'],arrival_ps=a[N],j1_ps=t,bit=i,before=pre,
                               after=1-pre,integer=self.logical,carry=pre,branch=a['input_branch']))
        if not pre:
            return
        gen=self.value('generation')
        lower,upper=self.p['params']['generation'].get('observed_ps') or [gen,gen]
        g=self.emit('CARRY_GENERATED',i,'Carry','J11',t+gen,'generation',j1,
                    bounds=(j1[L]+min(lower,gen),j1[H]+max(upper,gen)))
        if i+1==self.width:
            self.overflow+=1
            self.emit('OVERFLOW',i,'Carry','J11',g[N],'overflow',g,bounds=(g[L],g[H]))
            return
        d=self.depths[i]
        t=g[N]+route(d,self.p)
        self.used.update(('first','stage','tail'))
        # The observed generation span is inside this end-to-end hop budget.
        err=max(self.value('hop_error'),gen-lower,upper-gen)
        prev_error=max(a[N]-a[L],a[H]-a[N])
        err=err+prev_error if self.policy=='additive' else max(err,prev_error)
        self.emit('CARRY_CB_ARRIVAL',i+1,'Carry','CB_PEAK',t,'first+stage*(N-1)+tail',g,err,
                  depth=d,level='PROVISIONAL' if d==6 else 'EXTRAPOLATED')
    def pairs(self):
        for i,hist in enumerate(self.arrivals):
            for a,b in combinations(hist,2):
                key='cross' if a['input_branch']!=b['input_branch'] else (
                    'no_cb' if self.loads[i]=='DIRECT' else 'same')
                gap=ps(b[N]-a[N])
                worst=max(0,ps(b[L]-a[H]))
                pair={'class':key,'bit':i,'first':a['event_id'],'second':b['event_id'],
                      'from_branch':a['input_branch'],'to_branch':b['input_branch'],
                      'first_ps':a[N],'second_ps':b[N],'gap_ps':gap,'gap_min_ps':worst,
                      'state_before_second':b['pre_state'],'simultaneous':gap==0,
                      'order':'ORDER_UNCERTAIN' if b[L]<=a[H] else 'NOMINAL_ORDER',
                      'pending':b[N]<a['j1_ps'],'inverted':b['j1_ps']<=a['j1_ps'],
                      'calibration':'SAME_CB_UNCALIBRATED' if key=='same' else 'PROVISIONAL'}
                self.used.add(key)
                pair.update(screen(pair,self.p['params']))
                if key=='cross':
                    pair['conservative_margin_ps']=ps(worst-self.value('conservative'))
                yield pair

    def controls_after(self,ready,worst):
        times=self.c.get('controls',{})
        allowed=['read','shift','done','sample']
        if set(times)-set(allowed):
            raise ValueError('unsupported control')
        prev=None
        for op,t in sorted(times.items(),key=lambda a:a[1]):
            src=self.emit('CONTROL_SOURCE',None,op,'SOURCE',t,'schedule')
            dt=self.value(op)
            span=self.p['params'][op]['observed_ps']
            low,high=min([dt]+(span or [])),max([dt]+(span or []))
            ev=self.emit('CONTROL_ARRIVAL',None,op,'PIN_030' if op=='read' else 'COMPOSITE_BAND_ESTIMATE',
                         t+dt,op,src,bounds=(t+low,t+high))
            if prev is not None and t<prev:
                self.control_flags.append(op+'_BEFORE_PRIOR_COMPLETION')
            if op=='read':
                margin=ps(ev[N]-ready)
                bound=ps(ev[L]-worst)
                self.controls.update(read_pin_ps=ev[N],read_margin_ps=margin,read_worst_margin_ps=bound)
                if bound<0:self.control_flags.append('READ_RISK')
                clear=self.value('clear')
                low,high=self.p['params']['clear'].get('observed_ps') or [clear,clear]
                ev=self.emit('CONTROL_COMPLETION',None,op,'CLEAR_BAND_ESTIMATE',
                             t+clear,'clear',src,bounds=(t+min(low,clear),t+max(high,clear)))
            prev=ev[H]
            self.controls[op+'_completion_ps']=ev[N]

    def run(self):
        self.seed()
        while self.queue:
            self.accept(heappop(self.queue)[2])
        collisions=list(self.pairs())
        total=self.initial+sum(n<<i for i,n in enumerate(self.counts))
        assert self.logical+(self.overflow<<self.width)==total
        def last(kind,col=N):
            return max((e[col] for e in self.events if e['event_type']==kind),default=None)
        guard=self.c.get('guard_ps',self.value('guard'))
        if guard<0:raise ValueError('negative guard')
        j1=last('T1_INPUT')
        ready=self.start if j1 is None else ps(j1+guard)
        worst=self.start if j1 is None else ps(last('T1_INPUT',H)+guard)
        for i,h in enumerate(self.arrivals):
            if h:
                e=max(h,key=lambda x:x['j1_ps'])
                src=next(z for z in self.events if z['event_type']=='T1_INPUT' and z['parent_event_id']==e['event_id'])
                self.emit('STATE_READY_ESTIMATE',i,e['input_branch'],'GUARDED_J1',src[N]+guard,'guard',src,
                          bounds=(src[L]+guard,src[H]+guard))
        self.controls_after(ready,worst)
        flags={v['risk'] for v in collisions if v['risk']!='NO_FLAG_AT_NOMINAL'}
        flags.update(self.warnings)
        flags.update(self.control_flags)
        if any(v['order']=='ORDER_UNCERTAIN' for v in collisions):flags.add('ORDER_UNCERTAIN')
        info=dict(status='MODELED',initial=self.initial,ideal_result=self.logical,untruncated=total,overflow_count=self.overflow,
                  direct_count=self.counts,timing_risk=sorted(flags) or ['NO_FLAG_AT_NOMINAL'],
                  physical_result_prediction=UNKNOWN,mode='interval' if self.interval else 'nominal',
                  propagation=self.policy,parameter_version=self.p['version'],parameters=sorted(self.used),
                  last_direct_ps=max((a[N] for h in self.arrivals for a in h if a['parameter_id']!='first+stage*(N-1)+tail'),default=None),
                  last_j1_ps=j1,last_generated_ps=last('CARRY_GENERATED'),
                  last_carry_arrival_ps=last('CARRY_CB_ARRIVAL'),last_state_estimate_ps=last('STATE_READY_ESTIMATE'),
                  ready_ps=ready,latest_ready_ps=worst,guard_ps=guard,**self.controls)
        return dict(summary=info,events=sorted(self.events,key=lambda e:(e[N],e['event_id'])),
                    collisions=collisions,state_trace=self.trace)
