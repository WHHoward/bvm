"""Prediction only. Inputs are sanitized before entry, measurements join after return."""
from bvm_timing_v0.model import Engine, ps, N,L,H,route,masks,UNKNOWN
from .calibration import P,B0,LOW,HIGH


def inputs(x,mode):
    net=x['network']
    cfg=dict(width=net['width'],module=x['module'],initial=x['initial'],count_ps=x['source'],
             controls={'read':x['read']},carry_depths=net['carry_depths'],cb_counts=net['cb_counts'],
             loads=['LOCAL_PROXY']*10)
    if mode=='A':
        cfg['replay_peaks']=[z['times'] for z in x['columns']]
    elif mode=='B':
        cfg.update(weights=x['weights'],row_mask=x['mask'],extra_sjtl=[z['extra'] for z in x['columns']])
    else:raise ValueError(mode)
    return cfg


def receive(coeff,state,branch):
    for key in [f'rx/{state}/{branch}',f'rx/{state}']:
        if key in coeff:return coeff[key],key
    return P['params']['CT15']['value'][state],'CT15.proxy'


def combo(coeff,i,branch,d):
    keys=['B0_combo'] if not i else ['low_combo/'+branch,'low_combo']
    if i<=2:
        for key in keys:
            if key in coeff:
                return ps(coeff[key]+route(d,P)),key
    return None,'V0.proxy'


class Candidate(Engine):
    def __init__(self,cfg,cal):
        super().__init__(cfg,P)
        self.cal=cal
        self.coeff=cal['coefficients']
        self.is_local=(self.width==10 and self.fan==[1,3,3,3]+[2]*6
                       and all(label=='LOCAL_PROXY' for label in self.loads))

    def seed(self):
        if self.cal['lut'] is None or 'weights' not in self.c:
            return super().seed()
        if self.c.get('column_sjtl',[1,2,2,1])!=[1,2,2,1]:raise LookupError('column topology')
        source=self.emit('COUNT_SOURCE',None,'Count','SOURCE',self.start,'schedule')
        for i,mask in enumerate(masks(self.c['weights'],self.c['row_mask'])):
            n=self.c.get('extra_sjtl',[0]*4)[i]
            topology='J1221+'+str(n)
            points=self.cal['lut'].get(topology,{}).get(mask)
            if points is None:raise LookupError(topology+'/'+mask)
            for offset in points:
                self.direct(i,self.start+offset,'Data',source,topology+'/'+mask,self.value('array_error'),'TRAIN_ONLY',n)

    def accept(self,a):
        self.active=a
        super().accept(a)

    def value(self,name):
        if name=='CT15' and self.is_local and 1<=self.active['target_bit']<=3:
            return [receive(self.coeff,s,self.active['input_branch'])[0] for s in (0,1)]
        return super().value(name)

    def emit(self,kind,bit,branch,marker,t,param,parent=None,delta=0,bounds=None,depth=0,level='PROVISIONAL'):
        if self.is_local and kind=='T1_INPUT' and 1<=bit<=3:
            _,param=receive(self.coeff,parent['pre_state'],branch)
            level='PROXY' if 'proxy' in param else 'CANDIDATE'
        if self.is_local and kind=='CARRY_CB_ARRIVAL' and parent['event_type']=='CARRY_GENERATED':
            a=self.active
            dt,key=combo(self.coeff,bit-1,a['input_branch'],depth)
            if dt is not None:
                # Replace the entire combination. The intermediary J11 is a trace proxy only.
                t=ps((a[N] if bit==1 else a['j1_ps'])+dt)
                if t<parent[N]:raise ValueError('noncausal combo')
                param,level=key,'CANDIDATE'
        if kind in ('T1_INPUT','CARRY_GENERATED') and level=='PROVISIONAL':
            level='PROXY'
        return super().emit(kind,bit,branch,marker,t,param,parent,delta,bounds,depth,level)


def infer(cfg,cal):
    try:
        res=Candidate(cfg,cal).run()
    except LookupError as exc:
        return {'unknown':str(exc)}
    events={v['event_id']:v for v in res['events']}
    groups={}
    for event in res['events']:
        typ=event['event_type']
        i=event['target_bit']
        if typ not in ('CARRY_CB_ARRIVAL','DATA_CB_ARRIVAL','T1_INPUT'):continue
        key={'DATA_CB_ARRIVAL':'Data','CARRY_CB_ARRIVAL':'Carry','T1_INPUT':'J1'}[typ]
        path=[]
        anc=event
        while True:
            if anc['event_type']=='CARRY_CB_ARRIVAL':path.append(anc['route_depth'])
            if not anc['parent_event_id']:break
            anc=events[anc['parent_event_id']]
        group=groups.setdefault((i,key),[])
        event.update(hops=len(path),chain=list(reversed(path)),rank=len(group))
        group.append(event)
    j1=[e for e in res['events'] if e['event_type']=='T1_INPUT']
    critical=max(j1,key=lambda e:e[N],default=None)
    return dict(groups=groups,events=events,critical=critical,res=res)


def bucket(hops):
    return '0' if not hops else '1-2' if hops<3 else '3-5' if hops<6 else '6+'


def envelope(keys,model):
    for key in keys:
        if key in model:return model[key],key
    return None,'U0_FALLBACK'


def interval(e,policy,model):
    t=e[N]
    if policy=='nominal':return (t,t,'nominal')
    if policy=='U0':return (e[L],e[H],'U0')
    if policy=='U1':
        # Fixed is the maximum of the inherited array budget and a single hop.
        d=4 if e['hops'] else ps(e[H]-t)
        return ps(t-d),ps(t+d),'U1'
    bounds,k=envelope(event_keys(e),model)
    if bounds is None:return e[L],e[H],k
    return ps(t+bounds[0]),ps(t+bounds[1]),k


def event_keys(e):
    name=e['event_type']
    if name=='DATA_CB_ARRIVAL':return ['Data/'+str(e['route_depth'])]
    b=e['target_bit']
    return [name+'/'+str(b)+'/h'+str(e['hops']),name+'/'+str(b)]


def gap_keys(b,pair):
    return [f'gap/{pair}/{b}',f'gap/{pair}']


def gap_interval(a,b,key,policy,model):
    diff=ps(b[N]-a[N])
    if policy=='U2':
        span,k=envelope(gap_keys(a['target_bit'],key),model)
        if span is not None:return ps(diff+span[0]),ps(diff+span[1]),k
        policy='U0'
        label='U0_FALLBACK'
    else:label=policy
    l,h,_=interval(a,policy,model)
    m,n,_=interval(b,policy,model)
    return ps(m-h),ps(n-l),label


def completion(sim,policy,model):
    s=sim['res']['summary']
    ready=s['ready_ps']
    last=sim['critical']
    if last is None:return ready,ready,'ZERO'
    if policy=='U2':
        key='finish/'+bucket(last['hops'])
        if key in model:
            lo,hi=model[key]
            return ps(ready+lo),ps(ready+hi),key
        policy='U0'
        label='U0_FALLBACK'
    else:label=policy
    spans=[interval(e,policy,model) for (b,k),g in sim['groups'].items() if k=='J1' for e in g]
    return tuple(ps(max(row[j] for row in spans)+s['guard_ps']) for j in (0,1))+(label,)
