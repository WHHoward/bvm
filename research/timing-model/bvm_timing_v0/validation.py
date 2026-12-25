"""Ordered, same-marker comparisons with explicit exclusions and whole-window risk labels."""
import csv
import json
from collections import defaultdict, Counter
from math import sqrt
from statistics import mean
from pathlib import Path
from .history import configuration, quantile, screen_column, build_lut, lookup
from .model import simulate, ps, N, UNKNOWN, ARR


def put(path,rows):
    fields=list(dict.fromkeys(k for row in rows for k in row)) or ['status']
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fields,lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k:json.dumps(v,separators=(',',':')) if isinstance(v,(dict,list)) else
                        UNKNOWN if v is None else v for k,v in row.items()})


def stats(values):
    return dict(n=len(values),bias=ps(mean(values)),mae=ps(mean(map(abs,values))),
                rmse=ps(sqrt(mean(x*x for x in values))),p95_abs=quantile(list(map(abs,values)),.95),
                max_abs=ps(max(map(abs,values))))


def series(result,kind,bit):
    return [e[N] for e in result['events'] if e['event_type']==kind and e['target_bit']==bit]


def intervals(a):
    return [ps(v-u) for u,v in zip(a,a[1:])]


def risk_label(pairs,policy,threshold):
    field='gap_ps' if policy=='nominal' else 'gap_min_ps'
    return any(p[field]<threshold for p in pairs if p['class']=='cross')


class Validation:
    def __init__(self,data,p):
        self.data=data
        self.p=p
        self.obs=[]
        self.skip=[]
        self.counts=[]
        self.pairs=[]
        self.groups=defaultdict(list)
        self.risk=[]
        self.use=Counter()
        self.luts={}
        self.local=[]
        self.cover=[]
        self.special=[]
        self.bits=[]

    def support(self,tag,metric,bit,why,model=None,actual=None):
        self.skip.append(dict(**tag,metric=metric,bit=bit,reason=why,model=model,reference=actual))

    def compare(self,tag,metric,bit,model,actual,reason=None):
        if reason or actual is None or model is None or len(model)!=len(actual):
            why=reason or ('NOT_PROBED' if actual is None else 'UNPAIRED')
            self.support(tag,metric,bit,why,model,actual)
            return
        for j,(u,v) in enumerate(zip(model,actual)):
            if u is None or v is None:
                self.support(tag,metric,bit,'UNKNOWN')
                continue
            err=ps(u-v)
            self.obs.append(dict(**tag,metric=metric,bit=bit,ordinal=j+1,model_ps=u,observed_ps=v,error_ps=err))
            self.groups[tag['suite'],metric].append(err)

    def log_params(self,res):
        self.use.update(res['summary'].get('parameters',[]))
        self.use.update(set(e['parameter_id'] for e in res['events'] if e['parameter_id'].startswith('lut.') or
                            e['parameter_id'].endswith('.proxy') or e['parameter_id']=='CB_activity'))

    def array(self):
        by={case:[z for x in self.data['counts'] if x['case'].startswith(case) for z in x['columns']]
            for case in ('TS07','TS08')}
        for name,train,test in [('TS07_to_TS08',by['TS07'],by['TS08']),('TS08_to_TS07',by['TS08'],by['TS07']),
                                ('joint_backtest',sum(by.values(),[]),sum(by.values(),[]))]:
            table,errors=build_lut(train)
            self.luts[name]=dict(table=table,rejected=errors)
            valid=0
            for idx,z in enumerate(test):
                mask=z['mask']
                tag=dict(case=z['case'],suite=name,source=z['start'],module='column',window=idx,mask=mask)
                pred=self.p['array']['lut'].get(mask,UNKNOWN) if name=='joint_backtest' else lookup(table,z['topology'],mask)
                if pred==UNKNOWN or screen_column(z)!='INCLUDED':
                    self.support(tag,'array_peak',mask,UNKNOWN if pred==UNKNOWN else screen_column(z))
                    continue
                valid+=1
                ref=[ps(t-z['start']) for t in z['times']]
                self.compare(tag,'array_peak',mask,pred,ref)
                self.compare(tag,'array_gap',mask,intervals(pred),intervals(ref))
            self.cover.append(dict(suite=name,covered=valid,total=len(test),training=len(train)))

    def record_risk(self,tag,res,correct,kind):
        for policy in ('nominal','interval'):
            for threshold in (5,6,8,10):
                flag=risk_label(res['collisions'],policy,threshold)
                label='unknown' if correct is None else ('correct' if correct else 'failure')+('_flag' if flag else '_no_flag')
                self.risk.append(dict(**tag,truth=kind,policy=policy,threshold=threshold,label=label))

    def ct(self):
        for x in self.data['local']:
            c=x['case']
            top=c[:4]
            g=self.data['networks'][c+'/B']
            direct=int(c[2:4])<15
            branch={'Direct':x['data']} if direct else {'Data':x['data'],'Carry':x['carry']}
            cfg=dict(g,initial=x['s'],module=top,pwl=branch,count_ps=min(x['data']+x['carry']),
                     loads=['DIRECT' if direct else top]+['B2_PROXY']*(g['width']-1))
            result=simulate(cfg,self.p)
            self.log_params(result)
            tag=dict(suite=top,case=c)
            s=result['summary']
            if s['status']==UNKNOWN:
                self.support(tag,'local',1,s['reason'])
                continue
            inputs=sorted(x['data']+x['carry'])
            for b,kind,k in [(0,'T1_INPUT','j1'),(0,'CARRY_GENERATED','j11'),
                              (1,'T1_INPUT','j2'),(1,'CARRY_GENERATED','j22')]:
                if b>=g['width']:continue
                y=series(result,kind,b)
                self.compare(tag,'source_to_'+('J1' if kind=='T1_INPUT' else 'J11')+'_B'+str(b+1),b+1,y,x[k])
            if direct and len(x['j1'])==len(inputs):
                # Match the observed count sequence only if cardinality and measured parity agree.
                fired=x['j1'][1-x['s']::2]
                if len(fired)==len(x['j11']) and (x['s']+len(inputs))%2==x['final']:
                    latency=[ps(b-a) for a,b in zip(fired,x['j11'])]
                    self.compare(tag,'J1_to_J11',1,[self.p['params']['generation']['value']]*len(fired),latency)
                    if x['j2'] is not None and len(fired)==len(x['j2']):
                        for origin,start,reference in [('J1',series(result,'T1_INPUT',0)[1-x['s']::2],fired),
                                                      ('J11',series(result,'CARRY_GENERATED',0),x['j11'])]:
                            self.compare(tag,origin+'_to_next_J1',2,
                                [ps(b-a) for a,b in zip(start,series(result,'T1_INPUT',1))],
                                [ps(b-a) for a,b in zip(reference,x['j2'])])
            if not direct:
                for side,k in [('Data','D'),('Carry','C')]:
                    if not branch[side]:continue
                    pred=series(result,side.upper()+'_CB_ARRIVAL',0)
                    self.compare(tag,'source_to_'+k+'_CB_peak',1,pred,[x['main'].get(k)])
                if len(inputs)==1:
                    t=x['main'].get('D' if x['data'] else 'C')
                    arrivals=series(result,'DATA_CB_ARRIVAL',0)+series(result,'CARRY_CB_ARRIVAL',0)
                    self.compare(tag,'CB_to_J1_S'+str(x['s']),1,
                                 [ps(series(result,'T1_INPUT',0)[0]-arrivals[0])],
                                 [ps(x['j1'][0]-t)] if t is not None and len(x['j1'])==1 else None)
                else:
                    self.record_risk(tag,result,s['ideal_result']%2==x['final'],'B1_terminal_band')
            self.local.append(dict(**tag,n=len(inputs),initial=x['s'],ideal_B1=s['ideal_result']%2,
                                   observed_B1=x['final'],ordered_J1=x['j1'],model_J1=series(result,'T1_INPUT',0),
                                   flags=s['timing_risk']))
            self.pairs.extend(dict(**tag,**z) for z in result['collisions'])

    def full(self):
        for x in self.data['counts']:
            for mode in ('A','B'):
                tag=dict(suite='Mode_'+mode,case=x['case'],module=x['module'],source=x['source'])
                try:
                    cfg=configuration(self.data,x,mode)
                    res=simulate(cfg,self.p)
                    s=res['summary']
                    if s['status']==UNKNOWN:raise LookupError(s['reason'])
                except LookupError as err:
                    self.support(tag,'COUNT','all',str(err))
                    for basis in ('local_input','sequence'):
                        self.record_risk(tag,{'collisions':[]},None,basis)
                    continue
                self.log_params(res)
                pairs=res['collisions']
                self.pairs.extend(dict(**tag,**z) for z in pairs)
                obs=x['observed']
                local_ideal=x['initial']+x['expected']-x['expected_initial']
                assert s['untruncated']==local_ideal
                correct=obs==local_ideal
                self.record_risk(tag,res,correct,'local_input')
                self.record_risk(tag,res,obs==x['expected'],'sequence')
                extra=any(z['extra'] for z in x['columns'])
                split=('array_transfer' if extra else 'joint_backtest' if x['case'].startswith(('TS07','TS08'))
                       else 'carry_transfer')
                rec=dict(**tag,split=split,initial=x['initial'],reference_initial=x['expected_initial'],
                    plane=x['plane'],transaction=x['tx'],expected=x['expected'],ideal=s['ideal_result'],observed=obs,
                    overflow=s['overflow_count'],physical_prediction=s['physical_result_prediction'],
                    history_matches=obs==x['expected'],local_matches=correct,
                    last_j1=s['last_j1_ps'],ready=s['ready_ps'],latest=s['latest_ready_ps'],established=x['established'],
                    censored_bits=x['censored'],read_source=x['read'],read_pin=x['first_pin'],
                    predicted_read_margin=s['read_margin_ps'],worst_margin=s['read_worst_margin_ps'],
                    observed_margin=ps(x['first_pin']-x['established']),risk=s['timing_risk'],
                    nominal8=risk_label(pairs,'nominal',8),interval8=risk_label(pairs,'interval',8),
                    ready_difference=ps(s['ready_ps']-x['established']))
                self.counts.append(rec)
                if len(x['censored'])==cfg['width']:
                    self.support(tag,'ready_minus_band','all','LEFT_CENSORED')
                else:
                    self.compare(tag,'ready_minus_band','all',[s['ready_ps']],[x['established']])
                    self.compare(tag,'ready_minus_band_'+('matched' if correct else 'different'),'all',
                                 [s['ready_ps']],[x['established']])
                self.compare(tag,'READ_first_pin','all',[s['read_pin_ps']],[x['first_pin']])
                for b in range(cfg['width']):
                    self.compare(tag,'READ_pin_030',b,[s['read_pin_ps']],[x['read_pins'][b]])
                    data=series(res,'DATA_CB_ARRIVAL',b)
                    carries=series(res,'CARRY_CB_ARRIVAL',b)
                    actual_data=x['columns'][b]['times'] if b<4 else []
                    actual,integral=x['carry'][b-1] if b else ([],0)
                    if b<4 and mode=='B':
                        self.compare(tag,'data_peak',b,data,actual_data)
                    if b:
                        ambiguous=actual is not None and (integral is None or abs(integral-len(actual))>.2)
                        self.compare(tag,'carry_peak',b,carries,actual,'AREA_MISMATCH' if ambiguous else None)
                    obs_j=x['j1'].get(str(b))
                    self.compare(tag,'J1_phase',b,series(res,'T1_INPUT',b),obs_j)
                    bp=[q for q in pairs if q['bit']==b]
                    self.bits.append(dict(**tag,bit=b,cb_count=cfg['cb_counts'][b],load=cfg['loads'][b],
                        depth=cfg['carry_depths'][b-1] if b else 'N/A',data=data,CB_activity=actual_data,
                        carry=carries,reference_carry=actual,carry_area=integral,J1=series(res,'T1_INPUT',b),
                        reference_gap_ps=min((abs(ps(d-c)) for d in actual_data or [] for c in actual or []),default=None),
                        model_gap_ps=min((p['gap_ps'] for p in bp if p['class']=='cross'),default=None),
                        worst_gap_ps=min((p['gap_min_ps'] for p in bp if p['class']=='cross'),default=None),
                        actual_J1=obs_j,nominal8=risk_label(bp,'nominal',8),interval8=risk_label(bp,'interval',8)))
                if x['module']=='B' and x['source'] in (800,1880) and x['case'].startswith(('A5_LONG10','TS07')):
                    self.special.append(dict(rec,configuration=cfg,result=res))

    def save(self,out):
        out=Path(out)
        out.mkdir(parents=True,exist_ok=True)
        summary=[dict(suite=s,metric=k,**stats(g)) for (s,k),g in sorted(self.groups.items())]
        matrix=defaultdict(Counter)
        for r in self.risk:
            matrix[r['suite'],r['truth'],r['policy'],r['threshold']][r['label']]+=1
        risks=[dict(suite=s,truth=b,policy=t,threshold=th,**{z:v[z] for z in
               ('correct_no_flag','correct_flag','failure_flag','failure_no_flag','unknown')})
               for (s,b,t,th),v in sorted(matrix.items())]
        missed=[e for e in self.risk if e['label']=='failure_no_flag']
        for row in risks:
            if row['suite'].startswith('Mode'):
                assert sum(row[k] for k in ('correct_no_flag','correct_flag','failure_flag','failure_no_flag','unknown'))==240
        worst=[]
        for k in ('carry_peak','data_peak','ready_minus_band','J1_phase'):
            worst.extend(sorted((x for x in self.obs if x['metric']==k),key=lambda x:-abs(x['error_ps']))[:5])
        usage=[]
        for key,n in sorted(self.use.items()):
            spec=self.p['params'].get(key.replace('.proxy',''))
            if spec is None:
                spec=dict(source='Historical column activity',status='OBSERVED') if key=='CB_activity' else dict(
                    source=self.p['array']['source'],status='EXTRAPOLATED' if '+' in key else 'CALIBRATED')
            if key.startswith('lut.'):
                spec=dict(spec,value=self.p['array']['lut'][key[4:8]])
            usage.append(dict(parameter=key,windows=n,**spec))
        partitions=defaultdict(list)
        for obs in self.obs:
            if not obs['suite'].startswith('Mode_'):continue
            kind=('J1221_extra' if obs['case'].startswith(('TS02','TS04')) else
                  'joint_backtest' if obs['case'].startswith(('TS07','TS08')) else 'carry_transfer')
            partitions[obs['suite'],kind,obs['metric']].append(obs['error_ps'])
        splits=[dict(suite=m,split=g,metric=t,**stats(a)) for (m,g,t),a in sorted(partitions.items())]
        files=dict(TRANSFER_SUMMARY=splits,VALIDATION_SUMMARY=summary,VALIDATION_EVENTS=self.obs,COUNT_COMPARISON=self.counts,
                   COLLISION_COMPARISON=self.pairs,UNSUPPORTED_CASES=self.skip,PARAMETER_USAGE=usage,
                   RISK_MATRIX=risks,MISSES=missed,CT_COMPARISON=self.local,BIT_COMPARISON=self.bits,
                   LUT_COVERAGE=self.cover,WORST=worst)
        for name,rows in files.items():put(out/(name+'.csv'),rows)
        for name,obj in [('LUT',self.luts),('EXAMPLES',self.special),('PARAMETERS',self.p),
                         ('DATA_VERSION',dict(commit=self.p['dataset_commit'],hashes=self.data['hashes']))]:
            (out/(name+'.json')).write_text(json.dumps(obj,indent=2)+'\n')
        lines=['# Timing V0 · 历史验证','',
               '同一 COUNT 的两个模式共享实测初态。A 回放列端主峰，B 只用权重、行掩码和冻结表。'
               '两个模式均不以历史进位作为模型输入。保留错误状态，按窗口和拓扑分组，不声称独立盲测。','',
               '误差为预测减历史，单位 ps。ready_minus_band 为工程就绪估计相对实测末态带建立的偏差，'
               '全程未离带的窗口单列。其余分组按相同起止标记配对。','',
               '|组别|标记|数目|Bias|MAE|RMSE|P95 绝对值|最大绝对值|','|---|---|---:|---:|---:|---:|---:|---:|']
        for r in summary:
            lines.append('|'+'|'.join(str(round(v,4)) if isinstance(v,float) else str(v) for v in r.values())+'|')
        lines+=['','## 跨支路筛查','',
                '同支路未标定提示单独保留。表中用 local_input 对照实际初态加本次输入，sequence 对照完整理论序列。'
                '仅跨支路峰间隔严格小于门限才标记。CT 的标签只比较 B1 末态。','',
                '|组别|对照|策略|ps|一致未标|一致有标|差异有标|漏报|未知|','|---|---|---|---:|---:|---:|---:|---:|---:|']
        lines+=['|'+'|'.join(map(str,r.values()))+'|' for r in risks]
        lines+=['','## 关键核对','']
        for e in self.bits:
            if e['suite']=='Mode_A' and e['source']==800 and e['module']=='B' and e['bit']==1 and e['case'].startswith(('TS07','A5_LONG10')):
                lines.append(f"- {e['case']} 800 ps 的 B1 预测进位 {e['carry']}，观测 {e['reference_carry']}。"
                             f"名义最近间隔 {e['model_gap_ps']}，区间最近间隔 {e['worst_gap_ps']}，观测 {e['reference_gap_ps']} ps。")
        for row in self.counts:
            if row['case'].startswith('TS07') and row['source']==1880 and row['suite']=='Mode_A':
                lines.append(f"- TS07 的 1880 ps 窗口末次 J1 为 {row['last_j1']}，预计就绪 {row['ready']}，实测状态带建立 {row['established']} ps。")
        lines+=['','## 最差偏差与漏报','']
        for key in ('carry_peak','data_peak','J1_phase','ready_minus_band'):
            row=next((w for w in worst if w['metric']==key),None)
            if row:
                lines.append(f"- {key} 最大绝对偏差出现在 {row['suite']} 的 {row['case']}，"
                             f"Local {row['module']}，COUNT {row['source']} ps，位 {row['bit']}，"
                             f"预测减观测为 {row['error_ps']} ps。")
        for mode in ('Mode_A','Mode_B'):
            for basis in ('local_input','sequence'):
                for policy in ('nominal','interval'):
                    cases=[f"{m['case']} {m['module']} {m['source']}" for m in missed
                           if m['threshold']==8 and m['suite']==mode and m['policy']==policy and m['truth']==basis]
                    if cases:
                        lines.append(f"- {mode} {basis} {policy} 在 8 ps 下漏报 " + '、'.join(cases)+'。')
        lines+=['','## 数据边界','',
                'MODE A 的历史列时间属于输入。TS07 和 TS08 联合表为回代，其他相同输入族属于拓扑迁移。'
                'TS02 和 TS04 额外列延迟为显式外推。端点计数不一致或面积不符不计算单一峰误差。'
                '未探测和未配对原因见 UNSUPPORTED_CASES.csv。最差绝对偏差见 WORST.csv，逐例漏报见 MISSES.csv。'
                '所有风险均为待复核的筛查提示，不能取代电路验证。']
        (out/'VALIDATION_REPORT.md').write_text('\n'.join(lines)+'\n')


def validate(data,p,out,suite='all'):
    v=Validation(data,p)
    if suite in ('all','local'):v.ct()
    if suite in ('all','long9_long10'):
        v.array()
        v.full()
    v.save(out)
    return v
