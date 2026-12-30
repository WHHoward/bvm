"""Exactly two II=1440 ps A2 schedules. This module prepares and checks inputs only."""
import argparse
import csv
import json
import os
import subprocess as sp
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import a4
from vault import BASE, SERIES, A2_SERIES, A6, A6_STATES, need, sha

TREE = BASE/'active'
# Only the source times change. Retain the independently frozen A2 circuit and A4 arithmetic.
A2_INPUT = '3667d58861d84ad6247e3be4d7bfb70690f5e06d'
A2_HASH = '965b702f211e30691667f3b764ac0819b35d17e72118ddad9a04aec4f91dcdfc'
A4_INPUT = 'c8144aadebdcdfdd1e3f00d606876f48d78c6092'
A4_CASE = 'A4_S3_SEQ1107_990_1107'
DELAYS = {'A6_II1440_SYNC_1107_990_1107': 0, 'A6_II1440_D50_1107_990_1107': 50}
need(tuple(DELAYS) == A6, 'A6_LIST')
AUTH = 'SCIENTIFIC_REVIEW_AUTHORIZED'
STARTS = [400, 1840, 3280]
JOINS = [[1650, 2440], [3090, 3880]]
TOOLS = ('v2', 'workflow.py', 'vault.py', 'registry.py', 'postprocess.py', 'index_run.py',
         'a2_dot8.py', 'a3_pipeline.py', 'a4.py', 'a4_cases.json', 'a4_reference.json', 'a4_rules.json',
         'a4_diagnostics.py', 'a6_ii1440.py')


def git(*args):
    return sp.check_output(['git','--no-optional-locks','-C',str(TREE),'-c','protocol.allow=never',*args])


def prediction(name):
    need(name in DELAYS, 'A6_CASE')
    shift = DELAYS[name]
    pred, rows = a4.predict(a4.CASES[A4_CASE])
    base = git('show', A4_INPUT+':'+A2_SERIES+'/'+A4_CASE+'/PREDICTION.json')
    need(pred == json.loads(base), 'A6_FROZEN_ARITHMETIC')
    stop = 5920 + shift
    pred.update(case=name, strategy='A6_SYNC' if not shift else 'A6_D50',
                interval_ps=1440, skew_ps=0, sample_offset_ps=shift, stop_ps=stop,
                evidence='Theoretical windows only. Separate compute chain and single result slot per Local.',
                producer='A6 independent source schedule applied to the frozen A4 S3 operand predictions')
    for start, w in zip(STARTS, pred['transactions']):
        sa = start + 1440 + shift
        w.update(start_A_ps=start, start_B_ps=start, sample_A_ps=sa, sample_B_ps=sa+400,
                 read_ps=sa+800, release_ps=sa+1200, nominal_peak_fs=(sa+800)*1000+27540)
        for side, sample in zip('AB', (sa, sa+400)):
            w['local'][side].update(chain_ps=[start,start+1440],
                                    result_reservation_ps=[start+1350,sample+90])
    # Shift every slot as a whole. A DONE writes its own Result, a SAMPLE also launches ACCEPT.
    for row in rows:
        dt = -90*(row['transaction']-1)
        if row['module']=='Reducer' or row['action'] in ('SAMPLE_A','SAMPLE_B'):
            dt += shift
        row.update(case=name, simulation_stop_ps=stop, hold_check_start_ps='', hold_check_end_ps_exclusive='')
        for k in ('source_start_ps','end_ps_exclusive','checkpoint_start_ps','checkpoint_end_ps_exclusive'):
            row[k] += dt
    rows.sort(key=lambda e:(e['source_start_ps'],e['module']))
    grouped = defaultdict(list)
    for idx, row in enumerate(rows, 1):
        row['event'] = idx
        grouped[row['module']].append(row)
    need(len(rows)==93 and len(grouped)==5, 'A6_RESOURCES')
    for group in grouped.values():
        for i, row in enumerate(group):
            nxt = group[i+1]['source_start_ps'] if i+1 < len(group) else stop
            end = row['end_ps_exclusive']
            need(row['source_start_ps']<row['checkpoint_start_ps']<end<=nxt, 'A6_OVERLAP')
            row['next_related_ps'] = nxt
            if end<nxt:
                row.update(hold_check_start_ps=end-40, hold_check_end_ps_exclusive=nxt-10)
    return pred, rows


def plots(pred):
    groups, probe = a4.plotting(pred)
    lookup = {g['filename']:g for g in groups['plot_groups']}
    selection = []
    for stem in A6_STATES:
        g = lookup[stem+'.html']
        if stem not in ('res_dff_a_state','res_dff_b_state','res_t1_state'):
            side = stem[4].upper()
            g['a3_markers'] = 'Local'+side
        g.update(merge_exact_plateaus=True, window_ps=[0,pred['stop_ps']])
        selection.append(g)
    for page in a4.OUTPUTS[:3]:
        # No fictitious ordering when SAMPLE and COUNT occur at the same source time.
        selection.append(dict(lookup[page], a3_markers='Reducer'))
    focus = [f'I({coil}|XL{s}_{cell}_B2)' for s in 'AB' for coil,cell in
             [('L9','T1'),('L7','D2'),('L3','RESULT')]]+['I(L9|XT1_B2)']
    for i, window in enumerate(JOINS,1):
        selection.append(dict(filename=f'res_join_{i}.html', title=f'TX{i} to TX{i+1} | bit 2 | Reducer markers',
                              window_ps=window, signals=focus, y_group='handoff', merge_exact_plateaus=False,
                              a3_markers='Reducer'))
    probes = list(csv.DictReader(probe.decode().splitlines()))
    for r in probes:
        pages = '|'.join(g['filename'] for g in selection if r['signal'] in g['signals'])
        r.update(default_page=pages, analysis_page=pages, generated_by_default=str(bool(pages)).lower())
    return dict(default_pages=[g['filename'] for g in selection],plot_groups=selection),a4.csv_bytes(probes)


def generate(name, base):
    pred, rows = prediction(name)
    stop, shift = pred['stop_ps'],pred['sample_offset_ps']
    stim, writes, times = a4.drives(pred,rows)
    raw = a4.original('deck.cir')
    tran = b'.tran 0.01p 6100p 0 0.01p 0'
    need(raw.count(tran)==1 and sha(raw.replace(tran,b'.tran 0.01p 5680p 0 0.01p 0'))==A2_HASH, 'A6_A2_TOPOLOGY')
    deck = raw.replace(tran,f'.tran 0.01p {stop}p 0 0.01p 0'.encode())
    group, probes = plots(pred)
    files = {'deck.cir':deck, 'stimulus.inc':stim, 'WRITE_INDEX.csv':writes, 'EVENT_INDEX.csv':a4.csv_bytes(rows),
             'PROBE_MAP.csv':probes, 'PREDICTION.json':a4.pretty(pred), 'PLOT_GROUPS.json':a4.pretty(group)}
    parts = a4.closure()
    control = {s:[w[k] for w in pred['transactions']] for s,k in
               [('V_SAMPLE_A','sample_A_ps'),('V_SAMPLE_B','sample_B_ps'),('V_REDUCE_READ','read_ps')]}
    need(all(times[k]==ts for k,ts in control.items()), 'A6_CONTROL')
    samples = [1440+shift,1840+shift,2240+shift]
    rules = json.loads((HERE/'a4_rules.json').read_bytes())
    rules.update(scope='A6-v1, only '+name+', diagnostics after registration. No new solve or acceptance.',
                 authorization=AUTH, authorized_cases=list(A6), join_windows_ps=JOINS,
                 raw_read_only=True, circuit_change=False, parameter_change=False, timing_change=False,
                 arithmetic='a4_rules.json band centers and port thresholds without adjustment',
                 paired='Same absolute ps, independent native grids. No shift or interpolation. Only common sampled times compared.',
                 handoff='Track all 10 Result bits through hold and post-SAMPLE, separately from new COUNT/READ/SHIFT. '
                         'Check every stable window, all output bits, both transitions and the last release. '
                         'Misses, ambiguous plateaus and activity-only flags remain distinct.')
    question = 'Does each Local keep the old Result word separate from the new arithmetic at II 1440 ps?'
    pre = f"""This experiment is governed by docs/EXPERIMENT_CONTRACT.md.

experiment_risk_level: NORMAL
delivery: server-local
authorized_case: {name}
base_head: {base}
physical_review: PENDING
diagnostic_authorization: {AUTH}

{question}
One continuous transient here. Across the two named A6 cases only one solve
per case. Independent QB. No other condition, tuning or replay. Parent A2
{A2_INPUT}, A4 S3 operands {A4_INPUT}.
Same two 747 JJ 4x4 C2 Locals, separate per-bit BQ, J1221, Carry557111111,
ten T1, D2FF and Result DFF per Local. Direct jtl2 into 286 JJ 11-bit
reducer, Carry5571111111. No extra loads or buffers. 1780 JJ. B10 carry only.
Same 12 ohm outputs, controls, polarities, parameters, 10 sources and
324 ordered probes with exact endpoints, directions and units in PROBE_MAP.csv.
No JJ phase or individual QB inference. Frozen .tran 0.01p {stop}p 0 0.01p 0.

One initial CLEAR at 15 ps and writes at 65/115/165/215 ps, C0 LSB.
WL/BL from 0 to node -400/+400 uA 1/9/1 ps. SE 480 uA per selected row
1/5/1 ps. 1.8 mV T1 rails held after 10 ps. No reprogram, reset or bias change.
W = {pred['weights']}. X = {pred['inputs']}.
Theory only (A,B,sum) = {pred['expected']}. Preserve zeros and all clocks.
Both COUNT P3 at 400,1840,3280 ps. Plane 360 ps, READ +180, SHIFT or DONE
+270. A SAMPLE, B SAMPLE, REDUCE_READ at +{samples[0]}/+{samples[1]}/+{samples[2]} ps.
Only those three source trains shift by {shift} ps from the simultaneous case.
Final guard 400 ps. READ/SAMPLE 1.2 mV 1/2/1 ps, 2 ohm, dcsfq2, jtl2.
SHIFT/DONE 1.033916924 mV 1/1/1 ps via jtl2. See stimulus.inc for all edges.

Signed directions and native seconds only. EVENT_INDEX.csv covers 93 owner
slots, independent compute, Result, reducer, including coincident triggers.
Checks [end-40,end-10) ps and hold [end-10,next_related-10), initialization
[350,390) ps, both handoffs {JOINS}, OUT [REDUCE_READ-60,+60) ps.
Use the A3 anchors and A4 thresholds in CASE_MANIFEST.json diagnostics,
every sample against its state center +/- one third of the separation.
Check stable and held words, controls, carries, quiet branches, 32 weight
states and terminal responses. Native signed voltage trapezoids within
0.10 Phi0 of prediction and segment flags are diagnostics only, not counts.
No physical interpretation from missing or ambiguous probes. Read-only
comparison after registration only. No SFQ gate, margin, cause, timestep
convergence, hardware acceptance or follow-up. All remain UNKNOWN.

Use the unchanged V2 runner, results/<ID>/raw.csv, josim.log and snapshot.
No overwrite. Zero exit, no warning, 325 columns, exact units and labels,
finite ordered native grid from 0 to within two steps of stop, tolerance
1e-8 ps, residual <=1e-5 steps, only [0.17,0.19] ps gap. All 24 current
PWLs within 1e-12 A. Check source and raw SHA before and after. Full
stacked dark state plots with only lossless joint plateau compression,
17-digit roundtrip and 5% shared axis pads. Three outputs and two focused
bit-2 windows use native samples. Side-by-side pair at identical absolute
times. No interpolation or resampling. No rerun on plotting failure.
Server-local registration, publication and index. Physical review PENDING.
"""
    files['PREFLIGHT.md'] = pre.encode()
    files['experiment.yaml'] = a4.pretty(dict(experiment_id=name,experiment_risk_level='NORMAL',
        delivery='server-local', source_class='exploratory', question=question,
        run_set=[dict(condition=name,transient_count=1, continuous=True)], pair=list(A6),
        source='SOURCE_MANIFEST.json', changed=['II','sample/read offset','stop'],
        frozen=['A2 topology','weights','A4 S3 vectors','devices','loads','bias','pulse shapes','time step','324 probes'],
        timing_ps=dict(first=400,interval=1440,offset=shift,step=0.01,start=0,stop=stop),
        windows=['EVENT_INDEX.csv','PLOT_GROUPS.json'],probes=['PROBE_MAP.csv'],
        expected_qa=['frozen closure','polarity','labels','grid','PWL','finite','plateau roundtrip','hashes','registration'],
        scientific_review_authorization=AUTH,authority_boundary='raw plus preregistered screens under fixed load only',
        visual_authority=dict(renderer='scripts/josim-plot2.py',layout='stacked',color='dark',phase='2pi',paired_ps=JOINS),
        interpretation_ceiling='Bounded state and terminal diagnostics, no transmission or physical clearance',
        prohibited_followups=['rerun','sweep','circuit change','acceptance'],
        human_gate=dict(state='AWAITING_SCIENTIFIC_REVIEW',next_step_authorized=False)))
    parent = dict(case=A4_CASE,run_id='20261224_103218_kZNk83',actual_inputs_commit=A4_INPUT)
    rawsrc = {p.split('/')[1]:dict(origin=str(a4.SOURCE/p),sha256=sha(b)) for p,b in parts.items()}
    shared = TREE/SERIES/'run_full_state.sh'
    src = dict(case=name,base=base,parents=[parent],design_revision='A6',baseline_commit=A2_INPUT,
               cell_parent=a4.PARENT,circuit_revision='A2',sources=rawsrc,
               runner_sha256=sha(shared.read_bytes()),driver_sha256=sha((BASE/'josim').read_bytes()),
               runtime_manifest_sha256=sha((BASE/'solver.sha256').read_bytes()),
               solver_sha256=sha((BASE/'solver/josim-cli').read_bytes()),
               plotter_sha256=sha((TREE/'scripts/josim-plot2.py').read_bytes()),
               workflow_sha256={f:sha((HERE/f).read_bytes()) for f in TOOLS},
               helpers={f:sha((TREE/'scripts/bvmtools'/f).read_bytes()) for f in ('sfq.py','waveform.py')},
               preregistration_sha256={f:sha(files[f]) for f in ('PREFLIGHT.md','PREDICTION.json','experiment.yaml')})
    files['SOURCE_MANIFEST.json'] = a4.pretty(src)
    pins = {n:sha(b) for n,b in files.items() if n not in src['preregistration_sha256']}
    pins['run.sh'] = src['runner_sha256']
    ref = json.loads(git('show',A4_INPUT+':'+A2_SERIES+'/'+A4_CASE+'/CASE_MANIFEST.json'))
    ref.update(case=name,revision='A6',base=base,parents=[parent],prediction=pred,stop_ps=stop,
               source_ps={mod:[r['source_start_ps'] for r in rows if r['module']==mod]
                          for mod in ('LocalA','LocalB','ResultA','ResultB','Reducer')},
               timing_ps=dict(period=1440,first_count=400,B_skew=0,plane=360,count_to_read=180,ctrl=90,
                              sample_shift=shift,sample_a_to_b=400,sample_b_to_reduce_read=400,reduce_read_guard=400),
               default_pages=group['default_pages'],pwl_rising_ps=times,
               nominal_peak_ps=[w['nominal_peak_fs']/1000 for w in pred['transactions']],
               diagnostics=rules,input_sha256=pins)
    files['CASE_MANIFEST.json'] = a4.pretty(ref)
    return {**files,**parts}


def check_case(case, m, header, pages, spec):
    name=case.name
    base=git('rev-parse','HEAD^').decode().strip()
    expected=generate(name,base)
    for k,b in expected.items():
        need((case/k).read_bytes()==b,'A6_CONTENT_'+k)
    need(m==json.loads(expected['CASE_MANIFEST.json']) and m['counts']==a4.CELLS and m['JJ']==1780,
         'A6_MANIFEST')
    probes=[v.split()[1] for v in expected['deck.cir'].decode().splitlines() if v.startswith('.print ')]
    need(header==['time']+probes and len(header)==len(set(header))==325,'A6_PROBES')
    need(pages==m['default_pages'] and len(pages)==len(spec)==12,'A6_PAGES')
    for page in pages:
        need(set(spec[page]['signals'])<=set(probes), 'A6_PLOT')
    return sha(expected['PREDICTION.json'])


def check_review(m, rows, qa, meta):
    """Require an exact A6 registration and authorization before the separate read-only review."""
    from vault import record, valid
    c,rid=meta['case'],meta['server_run']
    valid(c,rid)
    need(c in A6 and m['case']==c and m['diagnostics']['authorization']==AUTH, 'A6_REVIEW_SCOPE')
    item,_=record(BASE,c,rid)
    pins=item['files']
    need(item['mechanical']=='PASS' and item['execution_head']==meta['execution_head'] and
         item['raw_sha256']==qa['raw_sha256'] and qa['server_run']==rid and qa['case']==c and
         sha(a4.pretty(m))==pins['CASE_MANIFEST.json']['sha256'] and
         sha(a4.csv_bytes(rows))==pins['EVENT_INDEX.csv']['sha256'], 'A6_REVIEW_IDENTITY')


def prepare(name):
    need(name in DELAYS and not git('status','--porcelain'),'A6_REQUIRES_CLEAN_BASE')
    base=git('rev-parse','HEAD').decode().strip()
    case=TREE/A2_SERIES/name
    need(not case.exists() and not case.is_symlink(),'A6_EXISTS')
    inputs=generate(name,base)
    os.umask(0o077)
    case.mkdir(mode=0o700)
    (case/'sources_work').mkdir()
    (case/'run.sh').symlink_to(os.path.relpath(TREE/SERIES/'run_full_state.sh',case))
    for n in ['PREFLIGHT.md','experiment.yaml',*(k for k in inputs if k not in ('PREFLIGHT.md','experiment.yaml'))]:
        with (case/n).open('xb') as out:
            out.write(inputs[n])
    print(name, 'source offset ps', DELAYS[name], 'base', base, 'prediction', sha(inputs['PREDICTION.json']))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case',choices=A6)
    prepare(parser.parse_args().case)
