"""Local operator only. The Bridge never imports or invokes this module.
R3, A1, A2, A3, A4, A5 and A6 use the same immutable run_full_state.sh.
"""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess as sp
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from vault import (BASE, STORE, SERIES, A1, A2, A3, A4, A5, A6, A6_STATES, TS, CT, DUAL, A1_STATES, series_for, CASE, GROUP, RUN, PAGE, directory, need, sha, encode,
                   fetch, identify, opened, store_new, pieces, Denied)
from registry import INPUTS, register, publish, verify, filemap, plot_files
from index_run import emit
import postprocess

def git(tree,*args):
    return sp.check_output(['git','--no-optional-locks','-C',tree,*args],text=True).strip()

def quiet_env(root):
    env=dict(PATH=str(root/'python/bin')+':/usr/bin:/bin',LC_ALL='C.UTF-8',TZ='Asia/Shanghai',
             PYTHONNOUSERSITE='1',PYTHONDONTWRITEBYTECODE='1',JOSIM=str(root/'josim'),
             PLOTTER=str(root/'active/scripts/josim-plot2.py'),HOME=str(Path.home()),
             MKL_THREADING_LAYER='SEQUENTIAL',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',
             OPENBLAS_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1',GIT_OPTIONAL_LOCKS='0')
    return env

def dr_drives(dual):
    sides = 'AB' if dual else 'A'
    return {f'I(I_{k}_{s}_{axis}{i})' for s in sides for i in range(4)
            for k, axis in [('WL','R'), ('BL','C'), ('SE','R')]}


def dr_preflight(case, m, header, spec):
    """Fixed six-bit readout experiment. Old R3 and A2 checks are unchanged."""
    from collections import Counter
    width, bank = m['reducer_bits'], m['bank']
    need(width in (0, 7, 11) and bank in ('D2', 'DFF'), 'DR_VARIANT')
    need(m['study']=='DR31' and m['dt_ps'] in (0.01, 0.005)
         and m['stop_ps'] <= (50000 if m['dt_ps']==0.01 else 9900), 'DR_GRID')
    deck = (case/'deck.cir').read_text().upper().splitlines()
    cells = [r.split() for r in deck if r.startswith('X')]
    counts = Counter(r[-1] for r in cells)
    sides = 'AB' if width else 'A'
    need(counts['BVM']==counts['BQ']==16*len(sides)
         and counts['T1']==6*len(sides)+width, 'DR_WIDTH')
    need(counts['THMITLL_DFF']==(6*len(sides) if bank=='DFF' else 0)
         and counts['D2FF_FIG11_PROTO']==(6*len(sides) if bank=='D2' else 0), 'DR_BANK')
    dt, stop = m['dt_ps'], m['stop_ps']
    need([r for r in deck if r.startswith('.TRAN')]==
         [f'.TRAN {dt}P {stop}P 0 {dt}P 0'], 'DR_TRAN')
    need([r.split()[1] for r in deck if r.startswith('.PRINT ')]==header[1:], 'DR_HEADER')
    drives = {'I('+r.split()[0]+')' for r in (case/'stimulus.inc').read_text().splitlines()
              if r.startswith('I_')}
    need(drives==dr_drives(width!=0) and drives<=set(header), 'DR_DRIVES')
    for side in sides:
        for i in range(6):
            tag = f'{side}_B{i}'
            need(f'I(L9|X{side}_T1_B{i})' in header and
                 f"I({'L3' if bank=='DFF' else 'L7'}|X{side}_BANK_B{i})" in header, 'DR_STATE')
            if width:
                need([r for r in cells if tag in r[1:-1]]==[
                    [f'X{side}_JTL_OUT_B{i}', f'{side}_Q_OUT_B{i}', tag, 'JTL2'],
                    [f'XCB_{tag}', tag, f'T1_I_B{i}', 'CB']], 'DR_LINK')
    out = {f'V(OUT_B{i})' for i in range(width or 6)}
    need(out<=set(header) and any(out<=set(g['signals']) for g in spec.values()), 'DR_OUTPUT')
    for i in range(width or 6):
        need(f'R_OUT_B{i} OUT_B{i} 0 12' in deck, 'DR_LOAD')
    for i in range(width):
        need(f'I(L9|XT1_B{i})' in header and f'V(REDUCE_READ_B{i})' in header, 'DR_RECEIVER')
    for g in spec.values():
        a,b = g['window_ps']
        need(0<=a<b<=stop and len(g['signals'])==len(set(g['signals']))>0
             and (b-a)*len(g['signals'])/dt<=3200000, 'DR_PAGE')
        if g.get('merge_exact_plateaus'):
            need(len(g['signals'])==10 and all(n.startswith('I(') for n in g['signals']), 'DR_FOCUS')


def preflight(root,c,head):
    need(re.fullmatch(CASE,c) and re.fullmatch('[0-9a-f]{40}',head),'BAD_SELECTOR')
    tree=root/'active'
    need(git(tree,'rev-parse','HEAD')==head and not git(tree,'status','--porcelain'),'REQUIRE_CLEAN_INPUT_HEAD')
    rel=series_for(c)+'/'+c
    case=tree/rel
    text=fetch(root,'active/'+rel+'/PREFLIGHT.md').decode()
    need('This experiment is governed by docs/EXPERIMENT_CONTRACT.md.' in text and
         re.findall('^delivery: (.+)$',text,re.M)==['server-local'] and
         re.findall('^authorized_case: (.+)$',text,re.M)==[c] and
         re.findall('^experiment_risk_level: (.+)$',text,re.M)==['NORMAL'],'NOT_SERVER_LOCAL_NORMAL')
    link=os.path.relpath(tree/SERIES/'run_full_state.sh',case)
    need((case/'run.sh').is_symlink() and os.readlink(case/'run.sh')==link,'RUNNER')
    manifest=json.loads((case/'CASE_MANIFEST.json').read_bytes())
    src=json.loads((case/'SOURCE_MANIFEST.json').read_bytes())
    need(manifest['case']==c and manifest['revision']==('A6' if c in A6 else 'CT' if c in CT else 'TS' if c in TS else 'A5' if c in A5 else 'A4' if c in A4 else 'A3' if c in A3 else 'A2' if c in A2 else 'A1' if c==A1 else 'R3') and manifest['dt_ps']>0 and manifest['stop_ps']>0)
    need(manifest['columns']==manifest['signals']+1)
    sources={'sources_work/'+f:v['sha256'] for f,v in src['sources'].items()}
    need(set(sources)=={'sources_work/'+x.name for x in (case/'sources_work').iterdir()})
    expected=manifest['input_sha256']|sources
    need(set(expected)==(set(INPUTS)-{'CASE_MANIFEST.json'})|set(sources))
    # The old runner uses mkdir -p. Check the stage's parent without following links.
    with directory(root, ['active',*pieces(rel)]) as case_fd:
        if 'results' in os.listdir(case_fd):
            with directory(root, ['active',*pieces(rel),'results']):
                pass
    hashes={}
    for n in [*INPUTS,*sources,'PREFLIGHT.md']:
        target=SERIES+'/run_full_state.sh' if n=='run.sh' else rel+'/'+n
        git(tree,'ls-files','--error-unmatch','--',target)
        h=identify(root,'active/'+target)['sha256']
        if n in expected:need(expected[n]==h,'INPUT_HASH_MISMATCH')
        if n!='PREFLIGHT.md':hashes[n]=h
    for name,path in [('runner','active/'+SERIES+'/run_full_state.sh'),
                      ('solver','solver/josim-cli'),('plotter','active/scripts/josim-plot2.py')]:
        need(identify(root,path)['sha256']==src[name+'_sha256'],'TOOL_HASH_MISMATCH')
    for line in fetch(root,'solver.sha256').decode().splitlines():
        h,f=line.split('  ',1)
        need(f.startswith('solver/') and identify(root,f)['sha256']==h,'LIBRARY_HASH_MISMATCH')
    need((root/'josim').is_file() and os.access(root/'josim',os.X_OK))
    groups=json.loads((case/'PLOT_GROUPS.json').read_bytes())
    pages=groups['default_pages']
    states=['res_t1_state.html','res_d2ff_state.html','res_result_state.html']
    if c==A1 or c in DUAL:
        states=[n+'.html' for n in A1_STATES]
    if c in A6:
        states=[n+'.html' for n in A6_STATES]
    if c in A5+CT:
        states=[]
    need((3 if c in CT else 4)<=len(pages)<=(30 if c in TS[4:] else 26 if c in TS[2:] else 24 if c in TS else 16) and len(set(pages))==len(pages) and set(states)<=set(pages))
    signals=list(csv.DictReader((case/'PROBE_MAP.csv').read_text().splitlines()))
    header=[s['signal'] for s in signals]
    need(header[0]=='time' and len(header)==manifest['columns']==len(set(header)))
    spec={x['filename']:x for x in groups['plot_groups']}
    ls31 = c.startswith('R3_LS31_')
    if ls31:
        from ls31 import check_case
        check_case(case,manifest,header,spec)
    dr = c.startswith('R3_DR31_')
    if dr:
        dr_preflight(case,manifest,header,spec)
    if c in CT:
        from ct_v1 import check_case
        check_case(case,manifest,header)
    if c==A1:
        from a1_reducer import check_case
        check_case(case,manifest,header,pages,spec)
    if c in A2:
        from a2_dot8 import check_case
        check_case(case,manifest,header,pages,spec)
    extra={}
    if c in A3+A4+A5+TS+A6:
        if c in A6:
            from a6_ii1440 import check_case
            need(re.findall('^diagnostic_authorization: (.+)$',text,re.M)==['SCIENTIFIC_REVIEW_AUTHORIZED'], 'A6_SCOPE')
            extra['experiment_sha256']=identify(root,'active/'+rel+'/experiment.yaml')['sha256']
        elif c in TS:
            from time_separation import check_case
        elif c in A5:
            from a5 import check_case
            need(re.findall('^diagnostic_authorization: (.+)$',text,re.M)==['SCIENTIFIC_REVIEW_AUTHORIZED'],'A5_SCOPE')
        elif c in A4:
            from a4 import check_case
            enabled=c in A4[:3]
            token='SCIENTIFIC_REVIEW_AUTHORIZED' if enabled else 'NOT_GRANTED'
            need(re.findall('^diagnostic_authorization: (.+)$',text,re.M)==[token], 'A4_SCOPE')
            extra['a4_diagnostics']=enabled
        else:
            from a3_pipeline import check_case
        for file in ('PREDICTION.json','experiment.yaml'):
            git(tree,'ls-files','--error-unmatch','--',rel+'/'+file)
            identify(root,'active/'+rel+'/'+file)
        extra['prediction_sha256']=check_case(case,manifest,header,pages,spec)
    for page in pages:
        need(re.fullmatch(PAGE,page) and page in spec and set(spec[page]['signals'])<=set(header))
        if page in states:
            need(spec[page].get('merge_exact_plateaus') and (dr or ls31 or spec[page]['window_ps']==[0,manifest['stop_ps']]))
        elif c in A6 and page in ('res_join_1.html','res_join_2.html'):
            # The precise state traces and windows are also pinned by check_case.
            need(len(spec[page]['signals'])==7 and not spec[page].get('merge_exact_plateaus'),'A6_JOIN')
        elif not dr and not ls31 and c!=A1 and c not in A5+TS+CT:
            need(all(f'V(OUT_B{i})' in spec[page]['signals'] for i in range(10)),'NON_OUTPUT_DEFAULT')
    return dict(case=c,execution_head=head,input_sha256=hashes,delivery='server-local',
        experiment_risk_level='NORMAL',execution_host='remote_lab',physical_review='PENDING',
        preflight_sha256=sha(text.encode()),driver_sha256=identify(root,'josim')['sha256'],
        tool_sha256={'build/josim-cli':src['solver_sha256'],'scripts/josim-plot2.py':src['plotter_sha256']},
        default_pages=pages,**extra)

def raw_qa(root,run,meta,*,plot_data=None,diagnostic_frame=None):
    import numpy as np
    def body(f):return fetch(root,run+'/'+f).decode()
    need(filemap(root,run)==meta['input_sha256'],'SNAPSHOT_MISMATCH')
    for n,h in meta['input_sha256'].items():
        need(identify(root,run+'/'+n)['sha256']==h,'INPUT_CHANGED')
    manifest=json.loads(body('CASE_MANIFEST.json'))
    probe=list(csv.DictReader(body('PROBE_MAP.csv').splitlines()))
    sig=list(csv.DictReader(body('probe_manifest.csv').splitlines()))
    names=[v['signal'] for v in probe]
    need(names==[v['signal'] for v in sig] and len(names)==len(set(names))==manifest['columns'])
    need(all(p['unit']==q['unit'] and int(q['column'])==i+1 and
             p['unit'] in ('s','V','A','rad') and (not p['signal'].startswith('P(') or p['unit']=='rad')
             for i,(p,q) in enumerate(zip(probe,sig))),'PROBE_UNITS')
    need(not re.search(r'(?im)\b(?:error|warn(?:ing)?|fatal|nan|inf)\b',body('josim.log')),'REVIEW_SOLVER_LOG')
    pwl={}
    ct=meta['case'] in CT
    reducer=meta['case']==A1 or ct
    for line in body('stimulus.inc').splitlines():
        if line.startswith('V_' if reducer else ('I_WL_','I_BL_','I_SE_')):
            key='V('+line.split()[1]+')' if reducer else 'I('+line.split()[0]+')'
            words=line.split('PWL(')[1].split(')')[0].split()
            times=[float(t.removesuffix('p')) for t in words[::2]]
            suffix,scale=('m',1e-3) if reducer else ('u',1e-6)
            amps=[float(v.removesuffix(suffix))*scale for v in words[1::2]]
            need(len(times)==len(amps) and np.all(np.diff(times)>0))
            pwl[key]=(times,amps)
    if ct:
        need(set(pwl)==set(manifest['sources_V']),'CT_DRIVES')
    elif meta['case'].startswith('R3_LS31_'):
        from ls31 import array_drives
        need(set(pwl)==array_drives(manifest['rows']), 'LS_RAW_DRIVES')
    elif meta['case'].startswith('R3_DR31_'):
        need(set(pwl)==dr_drives(manifest['reducer_bits']!=0),'DR_RAW_DRIVES')
    elif meta['case'] in DUAL:
        expected={f'I(I_{kind}_{x}_{axis}{i})' for x in 'AB' for i in range(4)
                  for kind,axis in [('WL','R'),('BL','C'),('SE','R')]}
        need(set(pwl)==expected,'A2_DRIVES')
    else:
        need(len(pwl)==(56 if reducer else 12),'UNSUPPORTED_DRIVES')
    pin=identify(root,run+'/raw.csv')
    plot_cols=postprocess.plan(root/run)[-1] if plot_data is not None else ['time']
    cols=names if diagnostic_frame is not None else list(dict.fromkeys([*plot_cols,*pwl]))
    # Finite-value validation still covers every probe before selecting columns.
    data=postprocess.read_checked(root,run,pin,names,cols)
    t=(data.time.to_numpy()*1e12).round(9)
    errs={k:float(np.max(np.abs(data[k].to_numpy()-np.interp(t,*arr))))
          for k,arr in pwl.items()}
    dt=manifest['dt_ps']
    need(t.size>1 and t[0]==0 and manifest['stop_ps']-2*dt-1e-8<=t[-1]<=manifest['stop_ps']+1e-8,'COVERAGE')
    steps=np.diff(t)
    need((steps>0).all() and np.max(abs(t/dt-np.rint(t/dt)))<=1e-5,'GRID')
    gaps=np.where(steps>dt+1e-8)[0]
    # JoSIM prints six digits after the decimal in scientific notation.
    tolerance=1e-9 if reducer else 1e-12  # V for A1, A for R3
    need(len(gaps)<=100 and max(errs.values())<=tolerance,'DRIVE_OR_GRID')
    actual=[[float(t[i]),float(t[i+1])] for i in gaps]
    need(actual==manifest.get('allowed_gaps_ps',[[0.17,0.19]] if dt==0.01 and len(gaps) else []),'UNREGISTERED_GAPS')
    events=list(csv.DictReader(body('EVENT_INDEX.csv').splitlines()))
    need(events and all(0<=float(e['start_ps'] if ct else e['source_start_ps'])<=float(e['checkpoint_start_ps'])<
         float(e['checkpoint_end_ps_exclusive'])<=manifest['stop_ps'] for e in events),'CHECKPOINTS')
    qa=dict(case=meta['case'],server_run=meta['server_run'],solver_exit=0,raw_sha256=pin['sha256'],
        bytes=pin['size'],rows=len(t),columns=len(names),nonfinite=0,monotonic=True,
        source_max_abs_error_A=errs,gaps_ps=actual,first_ps=t[0],last_ps=t[-1],
        event_windows=len(events),phase='raw rad, no unwrap/integration or event inference',
        interpretation='NOT_PERFORMED',physical_review='PENDING')
    if reducer:
        qa['source_max_abs_error_V']=qa.pop('source_max_abs_error_A')
        qa['source_tolerance_V']=tolerance
    if plot_data is not None:
        plot_data.append(data[plot_cols])
    if diagnostic_frame is not None:
        diagnostic_frame.append(data)
    return qa

def read_reference(root,run,meta):
    # One independent pandas scan of the original, not of the render projection.
    import pandas as pd
    spec=json.loads(fetch(root,run+'/PLOT_GROUPS.json'))
    groups={g['filename']:g for g in spec['plot_groups']}
    cols=list(dict.fromkeys(['time']+[s for n in meta['default_pages'] for s in groups[n]['signals']]))
    with opened(root,run+'/raw.csv') as (f,_):
        return pd.read_csv(f,usecols=cols,float_precision='round_trip')


def visual_qa(root,run,group,qa,meta,reference=None):
    import numpy as np
    import pandas as pd
    import base64
    prefix=run+'/'+group+'/'
    pages=plot_files(root,run,group)
    need(list(pages)==meta['default_pages'])
    groups=json.loads(fetch(root,prefix+'PLOT_GROUPS.json'))['plot_groups']
    events=list(csv.DictReader(fetch(root,run+'/EVENT_INDEX.csv').decode().splitlines()))
    states={}; hashes={}; ranges={}
    def decode(v):
        if isinstance(v,list):return np.array(v)
        need(v['dtype']=='f8')
        return np.frombuffer(base64.b64decode(v['bdata'],validate=True),dtype='<f8')
    frame=read_reference(root,run,meta) if reference is None else reference
    need(len(frame)==qa['rows'],'REFERENCE_ROWS')
    if groups[0].get("unwrap_rad"):
        frame=frame.copy()
        for k in frame:
            if k.startswith("P("):
                frame[k]=np.unwrap(frame[k].to_numpy())
        qa["phase"]="raw radians; native full-record per-JJ unwrap for plots"
    t=(frame.time*1e12).round(9)
    for g in groups:
        name=g['filename']
        start,end=g['window_ps']
        cols=['time',*g['signals']]
        source=frame.loc[(t>=start)&(t<end),cols]
        need(len(source)>0)
        if g.get('merge_exact_plateaus'):
            dest=name[:-5]+'.csv'
            derived=pd.read_csv(root/prefix/dest,float_precision='round_trip')
            need(list(derived)==cols)
            a=np.ascontiguousarray(source.to_numpy()).view(np.uint64)
            b=np.ascontiguousarray(derived.to_numpy()).view(np.uint64)
            edges=(a[1:,1:]!=a[:-1,1:]).any(axis=1)
            keep=np.r_[True,edges]|np.r_[edges,True]
            need(np.array_equal(a[keep],b),'STATE_ROUNDTRIP')
            source=derived
            states[dest]=dict(rows=len(source),sha256=identify(root,prefix+dest)['sha256'])
        data=fetch(root,prefix+name,96*1024*1024)
        hashes[name]=sha(data)
        s=data.decode()
        at=s.rindex('Plotly.newPlot(')+len('Plotly.newPlot(')
        decoder=json.JSONDecoder()
        payload=[]
        for _ in range(3):
            while s[at] in ' ,\t\r\n':at+=1
            obj,at=decoder.raw_decode(s,at)
            payload.append(obj)
        _,traces,layout=payload
        if "overlay" in g:
            from ct_v8 import check_overlay
            check_overlay(g,traces,layout)
            traces=traces[:-2]
        need([a['name'] for a in traces]==cols[1:],'PLOT_LABELS')
        selector=g.get('a3_markers','all') if meta['case'] in A3+A4+A5+TS+A6 else 'all'
        markers=[float(e['source_start_ps']) for e in events if e['source_start_ps'] and start<=float(e['source_start_ps'])<end
                 and (selector=='all' or selector==e['module'])]
        if meta['case'] in A3+A4+A5+TS+A6:
            markers=list(dict.fromkeys(markers))
        need([float(a['x0']) for a in layout.get('shapes',[])]==markers,'SOURCE_MARKERS')
        for trace in traces:
            k=trace['name']
            need(k.startswith(('I(','V(')) or ('a5_scale' in g and k.startswith('P(')))
            need(np.array_equal(decode(trace['x']),source.time.to_numpy()*1e12) and
                 np.array_equal(decode(trace['y']),source[k].to_numpy()*dict(I=1e6,V=1e3,P=1)[k[0]]),'PLOT_VALUES')
        if 'a5_scale' in g:
            for j,sig in enumerate(g['signals'],1):
                key=g['a5_scale']+'_'+sig[0]
                axis=layout['yaxis'+(str(j) if j>1 else '')]
                limits=g['axis_ranges'][sig[0]]
                need(limits==ranges.setdefault(key,limits) and axis['range']==limits,'A5_SCALE')
        if meta['case'] in TS+CT and 'initial_ps' in g:
            for j in range(1,len(traces)+1):
                axis=layout['xaxis'+(str(j) if j>1 else '')]
                need(axis['range']==g['initial_ps'] and not axis['autorange'],'TS_ZOOM')
        if g.get('y_group'):
            limits=g['y_range']
            need(limits==ranges.setdefault(g['y_group'],limits) and
                 all(layout['yaxis'+(str(i) if i>1 else '')]['range']==limits for i in range(1,len(traces)+1)),
                 'Y_RANGE')
    need(identify(root,run+'/raw.csv')['sha256']==qa['raw_sha256'],'RAW_CHANGED')
    qa.update(states=states,html_sha256=hashes,shared_y_ranges=ranges,plot_exit=0,mechanical='PASS')

def execute(root,c,head):
    # Explicit operator action. Only one attempt per committed case. The original
    # run.sh owns its input snapshot, include closure and unique result directory.
    os.umask(0o077)
    env=quiet_env(root)
    tree=root/'active'
    case=tree/series_for(c)/c
    plan=preflight(root,c,head)
    attempt=f'{STORE}/attempts/{c}/{head}'
    store_new(root,attempt+'/plan.json',encode(plan))
    # Inherit scheduler policy and affinity. Cap numerical library threads
    # separately from the child process used for the unchanged JoSIM binary.
    solver_env=env.copy()
    solver_env.pop('OMP_NUM_THREADS',None)
    res=sp.run(['bash','run.sh'],cwd=case,env=solver_env,stdout=sp.PIPE,stderr=sp.STDOUT)
    store_new(root,attempt+'/solver.log',res.stdout)
    need(res.returncode==0,'SOLVE_FAILED_RETAIN_EVIDENCE')
    loc=re.findall(rb'(?m)^CSV: (.+)/raw\.csv$',res.stdout)
    need(len(loc)==1,'RUN_NOT_FOUND')
    run_path=Path(os.fsdecode(loc[0]))
    rid=run_path.name
    need(re.fullmatch(RUN,rid) and run_path==case/'results'/rid,'INVALID_RUN')
    run=str(run_path.relative_to(root))
    audit=f'{STORE}/checks/{c}/{rid}'
    print('Retained run',c,rid,flush=True)
    pre=fetch(root,'active/'+series_for(c)+'/'+c+'/PREFLIGHT.md')
    need(sha(pre)==plan['preflight_sha256'] and git(tree,'rev-parse','HEAD')==head)
    store_new(root,audit+'/PREFLIGHT.md',pre)
    if c in A3+A4+A5+TS+A6:
        prediction=fetch(root,'active/'+series_for(c)+'/'+c+'/PREDICTION.json')
        need(sha(prediction)==plan['prediction_sha256'],'A3_PREDICTION_CHANGED')
        store_new(root,audit+'/PREDICTION.json',prediction)
    if c in A6:
        recipe=fetch(root,'active/'+series_for(c)+'/'+c+'/experiment.yaml')
        need(sha(recipe)==plan['experiment_sha256'],'A6_RECIPE_CHANGED')
        store_new(root,audit+'/experiment.yaml',recipe)
    solver_log=fetch(root,run+'/josim.log').decode()
    ver=re.search(r'(?m)^v[0-9.]+[a-zA-Z0-9.-]*',solver_log)
    need(ver,'MISSING_SOLVER_ID')
    plan.update(postprocessor_sha256=sha(Path(postprocess.__file__).read_bytes()),
                scheduler=dict(allowed_cpus=len(os.sched_getaffinity(0)),
                               nice=os.getpriority(os.PRIO_PROCESS,0),
                               worker_limit=postprocess.workers()),
                server_run=rid,solver=ver[0],python=sys.version.split()[0],
                checker_sha256=sha(Path(__file__).read_bytes()),command='josim -m -o raw.csv deck.cir')
    store_new(root,audit+'/metadata.json',encode(plan))
    plot_data=[]
    diagnostic_frame=[] if plan.get('a4_diagnostics') else None
    qa=raw_qa(root,run,plan,plot_data=plot_data,diagnostic_frame=diagnostic_frame)
    # Linux glibc 2.31 lacks the no-follow chmod flag. Use the already
    # verified descriptor, never reopen a path for permission changes.
    with opened(root,run+'/raw.csv') as (src,_):
        raw_fd=os.dup(src.fileno())
    try:
        os.fchmod(raw_fd,0o400)
    finally:
        os.close(raw_fd)
    if diagnostic_frame is not None:
        from a4_diagnostics import extract
        rows=list(csv.DictReader(fetch(root,run+'/EVENT_INDEX.csv').decode().splitlines()))
        evidence=extract(diagnostic_frame.pop(),json.loads(fetch(root,run+'/CASE_MANIFEST.json')),rows,qa,plan)
        for name,body in evidence.items():
            store_new(root,audit+'/a4/'+name,body)
        print('A4 read-only diagnostics retained; physical review pending.',flush=True)
    print('Raw checks passed; drawing default pages',flush=True)
    try:
        gpath,reference,log=postprocess.draw(run_path,env,plot_data.pop(),
                                             lambda:read_reference(root,run,plan))
    except Exception as exc:
        store_new(root,audit+'/run.log',res.stdout+b'\nPLOT_FAILED_KEEP_RAW: '+str(exc).encode())
        raise
    store_new(root,audit+'/run.log',res.stdout+log)
    need(gpath.parent==run_path and re.fullmatch(GROUP,gpath.name))
    group=gpath.name
    visual_qa(root,run,group,qa,plan,reference)
    del reference
    store_new(root,audit+'/qa.json',encode(qa))
    store_new(root,audit+'/RESULT_BRIEF.md',
              f'# {c} / {rid}\n\nMechanical QA PASS. Physical review PENDING. No follow-up authorized.\nRaw SHA-256 {qa["raw_sha256"]}\n'.encode())
    register(root,c,rid,group)
    verify(root,c,rid)
    emit(root,c,rid,True)
    publish(root,c,rid,group)
    print('STOP. AWAITING_SCIENTIFIC_REVIEW. bvm-view',c,rid,'--plots',group)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('action',choices=['check','run'])
    ap.add_argument('case')
    ap.add_argument('input_commit')
    args=ap.parse_args()
    if args.action=='run':
        execute(BASE,args.case,args.input_commit)
    else:
        preflight(BASE,args.case,args.input_commit)
        print('Preflight OK. No solve requested.')
