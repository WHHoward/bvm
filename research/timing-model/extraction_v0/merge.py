"""Merge compact per-run observations into normalized and detailed CSV tables."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from extract import *
from collections import Counter,defaultdict
import itertools
from contextlib import ExitStack

CORE="""case run_id input_commit raw_sha256 topology_id cell_revision module transaction operation bit row column event_id event_type source_event_id source_signal target_signal source_marker_type target_marker_type source_time_ps target_time_ps delay_ps initial_state final_state input_branch route_depth previous_event_gap_ps signed_area_phi0 expected_count observed_count matching_status evidence_level measurement_note bridge_path table trigger_ps plane""".split()
def reconcile_dc(rows):
    # Measured convention: B02 positive, B01 negative, B03 positive.
    phases={(e['operation'],e['target_signal']):e for e in rows if e['table']=='JUNCTION_ACTIVITY'}
    for e in rows:
        if e['table']!='DCSFQ_EVENTS':continue
        side=e['input_branch']
        def stage(k):return phases.get((e['operation'],'P('+k+')'))
        a,b,c=[stage(f'B0{i}|XCT_DC_{side}') for i in range(1,4)]
        j=stage('B01|XCT_JTL_'+side)
        z=a['negative_ps'];p=b['positive_ps'];q=c['positive_ps']
        n=len(q)
        e['B01_reverse_ps']=z
        e['measurement_note']='B02+ B01- B03+ and driver output. A mismatched source sequence stays unpaired.'
        coherent=(not a['positive_ps'] and abs(a['net_turns']+n)<=.20 and
                 flag(a['residual_turns']) and abs(a['residual_turns'])<=.03 and
                 b['consistent'] and c['consistent'] and len(p)==len(z)==n and
                 all(i<k<h for i,k,h in zip(p,z,q)) and flag(e.get('signed_area_phi0')))
        if e['event_type']=='TRIGGER_B03':
            out=e['driver_activity']
            # Shared unbuffered outputs cannot identify the branch from voltage alone.
            if not coherent or abs(e['signed_area_phi0']-n)>.20 or not j or not j['consistent'] or len(j['positive_ps'])!=n:
                e['observed_count']=U
                continue
            if not all(x<y for x,y in zip(q,j['positive_ps'])):continue
            e['observed_count']=n
            if n==len(e['source_candidates'])==1 and e['source_candidates'][0]<p[0]:
                e['target_time_ps']=q[0]
                e['delay_ps']=delta(e['source_time_ps'],q[0])
                e['matching_status']=e['evidence_level']=OK
        elif e['event_type']=='B03_PORT':
            if not a['positive_ps'] and len(z)==len(p)==n==1 and p[0]<z[0]<q[0] and b['consistent'] and c['consistent'] and j and j['consistent'] and len(j['positive_ps'])==1 and flag(e['delay_ps']):
                e['measurement_note']='B03 to unique output voltage peak. Node marker only.'

def boundaries(events):
    # A4+ emits Local and Result views of the same DONE. Use the Result boundary before SAMPLE.
    last={}
    reducer={}
    states={}
    for e in events:
        key=e['module'],e['trigger_ps'],e['bit'],e['table'],e['target_signal']
        if e['operation']=='DONE':last[key]=e['event_id']
        if e['module']=='Reducer':
            if e['table']=='VOLTAGE_ACTIVITY':reducer[e['trigger_ps'],e['target_signal']]=e
            if e['table']=='T1_STATE_TRANSITIONS':states[e['trigger_ps'],e['target_signal']]=e
    for e in events:
        key=e['module'],e['trigger_ps'],e['bit'],e['table'],e['target_signal']
        if e['operation']=='DONE' and last[key]!=e['event_id']:continue
        t=e['trigger_ps']
        if e['operation']=='SAMPLE' and e['table']=='VOLTAGE_ACTIVITY' and (t,e['target_signal']) in reducer:continue
        if e['table']=='RESULT_SAMPLE_EVENTS' and e['target_storage']!=NA:
            # Use the matching ACCEPT window for *destination* only. The source holds until its next own operation.
            st=states[t,e['target_storage']]
            v=reducer[t,voltage(e['downstream'])]
            z=reducer[t,voltage(e['pre_CB'])]
            e.update(received_ps=v['peaks'],received_phi0=v['signed_area_phi0'],pre_CB_activity=z['peaks'],
                     pin_to_pre_CB_ps=delta(e['source_time_ps'],scalar(z['peaks'])),
                     pin_to_destination_ps=delta(e['source_time_ps'],scalar(v['peaks'])),
                     destination_state={k:st[k] for k in e['destination_state']},
                     target_settled_ps=st['settled_ps'],receiver_end_ps=v['end_ps'])
            assert v['end_ps']==st['window_end_ps']
        if e['table']=='CONTROL_DISTRIBUTION_EVENTS' and isinstance(e.get('pin_peaks'),list) and e['pin_peaks']:
            e['first_region_peak_ps']=e['pin_peaks'][0]
            e['first_peak_from_trigger_ps']=delta(t,e['pin_peaks'][0])
        if e['table'] in ('D2FF_SHIFT_EVENTS','D2FF_DONE_EVENTS','RESULT_SAMPLE_EVENTS'):
            for name,k in [('pin','control_pin_ps'),('output','output_ps'),('interface','pre_CB_activity'),('destination','received_ps')]:
                z=e[k]
                e[name+'_first_peak_ps']=z[0] if isinstance(z,list) and z else NP if z==NP else U
                e[name+'_first_peak_from_trigger_ps']=delta(t,e[name+'_first_peak_ps'])
        yield e

def augment(d):
    d['events']=list(boundaries(d['events']))
    reconcile_dc(d['events'])
    meta=d['meta']
    c=meta['case']
    old=meta['diagnostics']
    diag=json.loads((ROOT/old).read_bytes()) if old!=NA else {}
    active=diag.get('shape',{})
    if not active and diag.get('overlap'):
        active=diag.get('input_shape',{})
    # Keep inherited definitions for BVM reference bands, including invalid/ambiguous windows.
    center=json.loads((ROOT/'tools/bvm_v2/a4_rules.json').read_bytes())['state_centers_uA']['BVM']
    def decode(sample):
        if not isinstance(sample,list):return NP
        return next((i for i,b in enumerate(center) if max(abs(z-b) for z in sample)<=(center[1]-center[0])/3),U)
    for e in d['events']:
        if e['table']=='BVM_QB_EVENTS':
            e['initial_state']=decode(e['BVM_before_uA'])
            e['final_state']=decode(e['BVM_end_uA'])
            e['measurement_note']='L_M2 settled comparison, common voltage has no row identity'
        if e['table']=='T1_COLLISION_EVENTS' and e['operation']=='COUNT' and e['bit']==1 and active:
            def primary(side):
                return (active.get(side,{}).get('main') or {}).get('ps',U)
            e['D_main_ps']=primary('D')
            e['C_main_ps']=primary('C')
            e['main_delta_CB_ps']=delta(primary('D'),primary('C'))
            e['source_delta_ps']=diag.get('theory',{}).get('delta_source_ps',NA)
        if e['table']=='CARRY_GENERATION_EVENTS' and e['event_type']=='J1_J11' and e['matching_status']==OK:
            e['ordinal_pre_state']=1
        if e['table']=='T1_STATE_TRANSITIONS' and 'band_trace' in e:
            e['all_target_entries_ps']=[t for t,l,h in e['band_trace'] if flag(h) and h==e['expected_state']]
        if e['table']=='CARRY_GENERATION_EVENTS' and e['event_type']=='J1_J11':
            e['measurement_note']='trigger from measured parity, requires downstream and terminal consistency'
    return d

def get(a):
    with gzip.open(piece(a),'rt') as f:return augment(json.load(f))
def flat(x):
    if isinstance(x,(dict,list)):return serial(x)
    return U if x is None else x
def write(p,rows):
    with p.open('x',newline='') as f:
        w=csv.DictWriter(f,list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows({k:flat(v) for k,v in z.items()} for z in rows)

def expand(events):
    # Index every interval separately. Keep candidates for unmatched rows in their own table.
    for r in events:
        yield r
        if r['table']!='VOLTAGE_ACTIVITY':continue
        for i,(a,b,t,v,f) in enumerate(r['segments']):
            yield dict(r,table='VOLTAGE_SEGMENTS',event_id=r['event_id']+'.'+str(i+1),
                       source_signal=r['target_signal'],source_time_ps=a,target_time_ps=t,
                       source_marker_type='V_START',delay_ps=delta(a,t),start_ps=a,end_ps=b,
                       signed_area_phi0=f,peak_mV=v,previous_event_gap_ps=delta(r['peaks'][i-1],t) if i else NA,
                       event_type='THRESHOLD_TO_PEAK',source_event_id=r['event_id'],segments=NA,extrema=NA,
                       peaks=NA,activity_gaps_ps=NA,positive_phi0=NA,negative_phi0=NA)

def tallies():
    return dict(records=0,usable=0,confirmed=0,voltage_only=0,ambiguous=0,not_probed=0,
                measured_delays=0,confirmed_delays=0,cases=set(),topologies=set(),states=set())
def note(q,e):
    q['cases'].add(e['case'])
    q['topologies'].add(e['topology_id'])
    q['states'].add(str(e.get('initial_state',NA)))
    q['records']+=1
    st=e['matching_status']
    delay=flag(e.get('delay_ps'))
    if delay:q['measured_delays']+=1
    actual=(delay or flag(e.get('target_time_ps')) or flag(e.get('final_state')) or
            flag(e.get('signed_area_phi0')) or st=='STRUCTURAL' or
            any(isinstance(e.get(k),list) and len(e[k]) for k in ('J1_ps','crossings','ordered_candidates','segments','QB_phase_ps')))
    q['usable']+=int(actual)
    if st==OK:q['confirmed']+=1;q['confirmed_delays']+=int(delay)
    if st==AMB:q['ambiguous']+=1
    if st==VO:q['voltage_only']+=1
    if st==NP:q['not_probed']+=1

def audit(rows,meta,qa,history,focus):
    c=meta['case']
    assert meta['raw_pre_post_match'] and meta['gaps'] in (0,1)
    ids=set()
    for e in rows:
        assert e['event_id'] not in ids
        ids.add(e['event_id'])
        if flag(e['delay_ps']):
            assert abs(e['delay_ps']-(e['target_time_ps']-e['source_time_ps']))<1e-5
            assert e['delay_ps']>=0,(e['event_id'],e['delay_ps'])
            qa['delay_arithmetic']+=1
        if e['table']=='VOLTAGE_ACTIVITY':
            assert abs(e['positive_phi0']+e['negative_phi0']-e['signed_area_phi0'])<1e-6
            assert all(l<=t<=h and v>=.299999 for l,h,t,v,_ in e['segments'])
            qa['signed_balance']+=1
        if e['table']=='JUNCTION_ACTIVITY':
            assert abs(e['delta_rad']/(2*np.pi)-e['net_turns'])<1e-9
            if flag(e['residual_turns']):
                assert abs(e['net_turns']-e['signed_area_phi0']-e['residual_turns'])<1e-8
                qa['phase_integral_arithmetic']+=1
            if (c,e['target_signal'][2:-1]) in history and e['operation']=='COUNT':
                assert history[c,e['target_signal'][2:-1]]==pack(e['positive_ps']),(c,e['target_signal'][2:-1])
                qa['CT14_stage_rows_agree']+=1
        if e['table']=='COUNT_WINDOWS':
            if e['comparison']!='MATCH':assert not flag(e['delay_ps'])
            if c.startswith(('TS','A5')):
                focus.append({k:(e[k] if k in e else meta[k]) for k in ('case','run_id','module','transaction','plane','trigger_ps','expected_state','final_state',
                    'comparison','source_boundary_state','actual_held_ps','expected_held_ps','first_pin_ps','margin_to_first_pin_ps')})
        if c.startswith('CT14') and e['operation']=='COUNT' and e['matching_status']==OK:
            qa['CT14_B'+str(e['bit'])+'_'+e['event_type']]+=1
    if c.startswith(('TS','A5')):
        for mod in 'AB':
            depths=[e['route_depth'] for e in rows if e['table']=='T1_TOPOLOGY' and e['module']==mod and e['bit']<9]
            exp={'TS01':[9,9,11],'TS03':[9,9,11],'TS05':[7,7,9],'TS06':[7,7,9],'TS07':[6,6,8],'TS08':[6,6,8]}
            assert depths==exp.get(c[:4],[5,5,7])+[1]*6,(c,depths)
            qa['route_vectors']+=1

def merge(dest,aa):
    dest.mkdir(parents=True,exist_ok=False)
    schemas=defaultdict(set)
    meta=[]
    geometry={}
    probes={}
    qa=Counter()
    history={}
    focus=[]
    links=[]
    ct_windows=[]
    for row in csv.DictReader(next(INDEX.glob('CT_V7_CT14*/STAGES.csv')).open()):
        history[row['case'],row['junction']]=row['forward_ps']
    for a in aa:
        d=get(a)
        m=d['meta']
        meta.append(m)
        geo=d['geometry']
        probe=geo.pop('probes')
        pid=hashlib.sha256(serial(probe).encode()).hexdigest()[:16]
        m['probe_set']=pid
        probes[pid]=probe
        geometry[m['topology_id']]=geo
        qa.update(d['checks'])
        audit(d['events'],m,qa,history,focus)
        if m['case'].startswith("CT"):
            count=[e for e in d['events'] if e['operation']=='COUNT' and e['bit']==1]
            window=next(e for e in count if e['event_type']=='CT_L9')
            j1=next(e for e in count if e['event_type']=='J1_J11')
            collision=next((e for e in count if e['table']=='T1_COLLISION_EVENTS'),{})
            ct_windows.append(dict(case=m['case'],run_id=m['run_id'],input_sequence=m['input_sequence'],
                initial_B1=window['initial_state'],final_B1=window['final_state'],expected_B1=window['expected_state'],
                J1_ps=j1['j1_candidates'],J11_ps=j1['j11_candidates'],carry_area=j1['signed_area_phi0'],
                delta_main_CB_ps=collision.get('main_delta_CB_ps',NA),ordered_peaks=collision.get('ordered_candidates',NA)))
            for e in count:
                if e['matching_status']==OK and flag(e['delay_ps']) and e['event_type'] in ('SOURCE_J1','J1_J11','J11_NEXT_J1','TRIGGER_B03','INPUT_NEXT'):
                    links.append({k:e[k] for k in ('event_id','event_type','source_signal','target_signal','source_marker_type','target_marker_type','source_time_ps','target_time_ps','delay_ps','matching_status')})
                if e['event_type']=='J1_J11' and e['matching_status']==OK and e['source_time_ps'] not in e['j1_candidates']:raise ValueError('carry source')
        if m['case'].startswith('TS07'):
            assert m['run_id']=='20261224_162750_x4J2CW' and m['input_commit']=='4e93c81f699a8b48e7bd71ed934ef32e9df88a45'
        for e in expand(d['events']):schemas[e['table']].update(e.keys())
    groups=Counter(m['input_group'] for m in meta)
    versions=Counter((m['input_group'],m['topology_id']) for m in meta)
    for m in meta:
        m['same_input_runs']=groups[m['input_group']]
        m['same_input_topology_runs']=versions[m['input_group'],m['topology_id']]
        m['relationship']='MATCHED_INPUT' if m['same_input_runs']>1 else 'SINGLE_OBSERVATION'
    write(dest/'DATASET_MANIFEST.csv',meta)
    if links:write(dest/'CT_SELECTED_LINKS.csv',links)
    if ct_windows:write(dest/'CT_WINDOWS.csv',ct_windows)
    if focus:write(dest/'LONG_WINDOWS.csv',focus)
    with (dest/'TOPOLOGY_MAP.json').open('x') as f:json.dump(dict(topologies=geometry,probe_sets=probes),f,indent=1)
    ranges=[]
    stats=defaultdict(tallies)
    kinds=defaultdict(tallies)
    starts=Counter()
    with ExitStack() as stack:
        sheets={}
        for key in ['TIMING_EVENTS',*sorted(schemas)]:
            cols=CORE if key=='TIMING_EVENTS' else ['case','run_id','topology_id']+sorted(schemas[key]-{'case','run_id','topology_id'})
            fd=stack.enter_context((dest/(key+'.csv')).open('x',newline=''))
            sheets[key]=(csv.writer(fd,lineterminator='\n'),cols)
            sheets[key][0].writerow(cols)
        for a in aa:
            d=get(a)
            before=starts.copy()
            for z in expand(d['events']):
                e={**d['common'],**z}
                k=e['table']
                note(stats[k],e)
                note(kinds[k,e['event_type']],e)
                for table in (k,'TIMING_EVENTS'):
                    writer,cols=sheets[table]
                    writer.writerow([flat(e.get(name,NA)) for name in cols])
                    starts[table]+=1
            for k,v in (starts-before).items():
                ranges.append(dict(case=a['case'],file=k+'.csv',start_line=before[k]+2,end_line=starts[k]+1,records=v))
    write(dest/'CASE_RANGES.csv',ranges)
    def view(k,q):
        return dict(table=k,experiments=len(q['cases']),topology_count=len(q['topologies']),
                    **{z:v for z,v in q.items() if not isinstance(v,set)},
                    topology_ids=pack(sorted(q['topologies'])),initial_states=pack(sorted(q['states'])))
    write(dest/'COVERAGE.csv',[view(k,stats[k]) for k in sorted(stats)])
    write(dest/'BY_PARAMETER.csv',[dict(view(k,q),parameter=t) for (k,t),q in sorted(kinds.items())])
    report=dict(registered_runs=len(aa),raw_bytes=sum(a['files']['raw.csv']['size'] for a in aa),
                sha_before_after=len(aa),known_gap_runs=sum(m['gaps'] for m in meta),unique_topologies=len(geometry),
                rows=starts,checks=qa,execution='HISTORICAL_READ_ONLY',review='PENDING',physical_acceptance='NOT_PERFORMED')
    (dest/'EXTRACTION_QA.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
if __name__=='__main__':merge(Path(sys.argv[1]),list(records()))
