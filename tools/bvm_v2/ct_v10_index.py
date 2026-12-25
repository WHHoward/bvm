"""Generate CT18 compact records and join CT15/16/17 by exact source conditions."""
import csv
import json
import sys
from pathlib import Path
from collections import Counter
from ct_v10 import CT18, TARGET, B1, C1, COMMON, ARMS, NA, INPUT, BASE, TREE, KEYS, record, need, sha
from ct_v10_measure import measure,ordered,U
from vault import CT_SERIES, STORE, fetch, identify
from ct_v5_index import save,seq

OLD='XLB_CB_SHIFT_B1'
BOUNDARY={
    'CT15':'D/C PWL, idle upstream B0 Shift chain + CB, original loads',
    'CT16':'D/C PWL only, no Shift at B1, original loads',
    'CT17':'D/C PWL only, CLK/SUM/Carry 12 ohm to ground',
    'CT18':'D/C/X PWL with three loaded CBs, CLK/SUM/Carry 12 ohm to ground'}


def difference(x,y):
    if NA in (x,y):return NA
    return round(y-x,6) if all(isinstance(t,(int,float)) for t in (x,y)) else U


def report(d):
    c=d['case']
    who=c[:4]
    now=who=='CT18'
    w=d['formal']
    a=d['theory']
    currents=w['current_uA']
    volts=w['voltage_mV']
    active=[a.get(k,[]) for k in KEYS]
    t=[q[0] if q else NA for q in active]
    def state(slot):return d['states'][slot]['band'] if now else d['state'][slot]['bands'][0]
    peaks=[]
    for side,times in zip('DCX',active):
        if not times:peaks.append(NA)
        elif now:peaks.append(d['branches'][side]['CB_peak_ps'])
        else:peaks.append((d['shape'][side]['main'] or {}).get('ps',U))
    row=dict(platform=who,case=c,run_id=d['run_id'],initial_expected=a['s'],
        D_source_ps=t[0],C_source_ps=t[1],X_source_ps=t[2],source_delta_CD_ps=difference(t[0],t[1]),
        D_peak_ps=peaks[0],C_peak_ps=peaks[1],X_peak_ps=peaks[2],
        delta_CD_ps=difference(peaks[0],peaks[1]),delta_XD_ps=difference(peaks[0],peaks[2]),
        delta_XC_ps=difference(peaks[1],peaks[2]),inputs_expected=sum(map(len,active)),
        initial_B1=state('initial'),expected_B1=a['count_B1'],final_B1=state('final'),
        tail_B1=state('tail'),expected_carry=a['carry_count'],
        common_phi0=volts[COMMON]['area_phi0'],carry_phi0=volts['LB_C_B1']['area_phi0'],
        third='PWL_X_ON' if t[2]!=NA else 'PWL_X_ZERO' if now else 'SHIFT_IDLE' if who=='CT15' else 'ABSENT',
        load=BOUNDARY[who],physical_review='PENDING')
    for name,k in [('J1',B1),('J11',C1)]:
        q=w['junctions'][k]
        fwd=ordered(q)
        rev=ordered(q,False)
        row.update({name+'_positive':len(fwd),name+'_positive_ps':seq(fwd),
            name+'_negative':len(rev),name+'_negative_ps':seq(rev),name+'_net_turns':q['turns']})
    for label,x in zip(('D','C','third'),(*ARMS[:2],ARMS[2] if now else OLD)):
        q=w['junctions'].get('BJ2|'+x)
        y=currents.get('L4|'+x)
        row.update({label+'_BJ2_reverse_ps':seq(ordered(q,False)) if q else NA,
            label+'_L4_max_uA':y['max'] if y else NA,label+'_L4_max_ps':y['max_ps'] if y else NA})
    row.update(raw_sha256=d['raw_sha256'],input_commit=d['input_commit'],
               bridge_path=c+'/'+d['run_id']+'/raw.csv')
    return row


def validate(d):
    c=d['case'];rid=d['run_id']
    rec,h=record(BASE,c,rid)
    ix=json.loads((TREE/'research/run-index'/c/(rid+'.json')).read_bytes())
    need(h==d['seal'] and rec['mechanical']==d['mechanical']=='PASS')
    need(d['input_commit']==rec['execution_head']==ix['git_input_commit'])
    need(d['raw_sha256']==rec['raw_sha256']==ix['raw']['sha256'])
    return rec


def historical():
    result={}
    for top in ['CT15','CT16','CT17']:
        ref=TREE/'research/run-index'/('CT_V8_CT15_20261224' if top=='CT15' else 'CT_V9_'+top+'_20261225')
        for f in sorted(ref.glob(top+'*.json')):
            d=json.loads(f.read_bytes())
            validate(d)
            row=report(d)
            key=(row['initial_expected'],row['D_source_ps'],row['C_source_ps'])
            result.setdefault(key,[]).append(row)
    return result


def detail(d,rec):
    row=report(d)
    c=d['case']
    balance=d['balance']
    times=d['timing']
    row.update(JJ=26,signals=148,raw_rows=rec['rows'],raw_columns=rec['columns'],
        raw_bytes=d['raw_bytes'],mechanical=d['mechanical'],stable_screen=d['stable_screen'],
        late_activity=seq(d['late']),tail_max_mV=d['tail_voltage_absmax_mV'],
        tail_max_ptp_uA=max(d['tail_ptp_uA'].values()),source_flags=seq(d['source_flags']),
        comparison_flags=seq(d['comparison_flags']),KCL_max_uA=balance['all_uA']['max_abs'],
        KCL_rms_uA=balance['all_uA']['rms'],KCL_formal_max_uA=balance['formal_uA']['max_abs'],
        KCL_formal_rms_uA=balance['formal_uA']['rms'],carry_12I_phi0=d['carry_12I_area'],
        terminal_max_error_V=balance['carry_V_minus_12I']['max_abs'],registration_sha256=d['seal'],
        plot_group=d['plot_group'],gallery_directory=f"{CT_SERIES}/{c}/results/{d['run_id']}/{d['plot_group']}/",**times)
    # Last observed markers are independent of agreement with the intended number of inputs.
    last,t_end=times['last_J1_ps'],times['L9_last_held_entry_ps']
    row['last_J1_L9_marker_ps']=max(last,t_end) if all(isinstance(q,(int,float)) for q in (last,t_end)) else U
    last,t_end=times['last_J11_ps'],times['carry_below_threshold_ps']
    row['last_J11_port_marker_ps']=max(last,t_end) if d['stable_screen'] and all(isinstance(q,(int,float)) for q in (last,t_end)) else NA if last==t_end==NA else U
    row['initial_L9_median_uA']=d['states']['initial']['L9_uA'][1]
    row['final_L9_median_uA']=d['states']['final']['L9_uA'][1]
    row['J1_intervals_ps']=seq(round(b-a,6) for a,b in zip(ordered(d['formal']['junctions'][B1]),ordered(d['formal']['junctions'][B1])[1:]))
    row['J11_intervals_ps']=seq(round(b-a,6) for a,b in zip(ordered(d['formal']['junctions'][C1]),ordered(d['formal']['junctions'][C1])[1:]))
    row['max_KCL_ps']=balance['all_uA']['worst_ps']
    row['T1_L1_max_uA']=d['formal']['current_uA']['L1|'+TARGET]['max']
    row['T1_L1_min_uA']=d['formal']['current_uA']['L1|'+TARGET]['min']
    for side,cb in zip("DCX",ARMS):
        arm=d['branches'][side]
        row[side+'_CB_phi0']=arm['CB_area']
        row[side+'_CB_candidates_ps']=seq(z['ps'] for z in arm['candidates'])
        row[side+'_L4_min_uA']=arm['L4_uA']['min']
        for j in (1,2):
            k=f'BJ{j}|{cb}'
            q=d['formal']['junctions'][k]
            label=side+'_BJ'+str(j)
            row[label+'_net_turns']=q['turns']
            row[label+'_forward_ps']=seq(ordered(q))
            row[label+'_reverse_crossings_ps']=seq(ordered(q,False))
    return row


def generate(out,read=measure,cases=CT18):
    out.mkdir(parents=True,exist_ok=False)
    old=historical()
    index=[];comparison=[];junctions=[];snapshots=[];markers=[]
    for c in cases:
        ix,=(TREE/'research/run-index'/c).glob('*.json')
        d=read(c,ix.stem)
        need(d['case']==c and d['run_id']==ix.stem and c in CT18)
        rec=validate(d)
        row=detail(d,rec)
        index.append(row)
        key=row['initial_expected'],row['D_source_ps'],row['C_source_ps']
        refs=old.get(key,[])
        group=report(d)
        group.update(compare_to=c,relation='TARGET')
        comparison.append(group)
        if refs:
            for ref in refs:
                comparison.append(dict(ref,compare_to=c,relation='SAME_DC_X_ADDED' if row['X_source_ps']!=NA else 'SAME_SOURCE'))
        elif row['source_delta_CD_ps']==4.25:
            for offset in (4.,6.):
                for ref in old[key[0],180,180+offset]:
                    comparison.append(dict(ref,compare_to=c,relation='NEIGHBOR_ONLY'))
        for slot in ('preset','formal'):
            w=d[slot]
            for k,q in w['junctions'].items():
                junctions.append(dict(case=c,window=slot,junction=k,baseline_rad=q['baseline_rad'],delta_rad=q['delta_rad'],
                    turns=q['turns'],signed_phi0=w['voltage_mV'][k]['area_phi0'],residual=q['residual'],
                    forward_ps=seq(ordered(q)),reverse_ps=seq(ordered(q,False))))
        for r in d['samples']:snapshots.append(dict(case=c,**{**r,'markers':seq(r['markers'])}))
        for side,b in d['branches'].items():
            markers.append(dict(case=c,side=side,source_ps=seq(b['source_ps']),source_phi0=b['source_area'],
                CB_input=b['CB_input'],CB_peak_ps=b['CB_peak_ps'],CB_phi0=b['CB_area'],
                candidate_ps=seq(t['ps'] for t in b['candidates']),driver_stages=json.dumps(b['driver_forward_ps'],separators=(',',':'))))
        with (out/(c+'.json')).open('x') as f:json.dump(d,f,separators=(',',':'),allow_nan=False)
    for name,r in [('INDEX',index),('COMPARISON',comparison),('JUNCTIONS',junctions),('CURRENTS',snapshots),('INPUTS',markers)]:
        save(out/(name+'.csv'),r)
    return index


if __name__=='__main__':
    generate(Path(sys.argv[1]))
