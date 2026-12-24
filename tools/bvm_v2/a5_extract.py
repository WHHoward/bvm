"""A5 read-only evidence. Run with the V2 Python from the active tree."""
import csv
import hashlib
import io
import json
import math
from pathlib import Path
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'tools/bvm_v2'), str(ROOT/'scripts')]
from a5 import A5, BASE, PARENTS, RUNS, WINDOWS, info, record, opened, need
from bvmtools.phase import continuous_unwrap
from bvmtools.sfq import PHI0
from bvmtools.waveform import trapezoid_integral

RULE = json.loads((ROOT/'tools/bvm_v2/a4_rules.json').read_bytes())
need(PHI0 == RULE['phi0_Wb'])
OLD_GROUP = ('plots_vjs_4qnu', 'plots_nm4hvn3s')
NEW_RUNS = ('20261224_115440_45kl7O', '20261224_120138_cRtEQd')


def project(i, prior, replay, names):
    """Check byte projection on all rows, retain only the five selected regions."""
    a, b = prior['files']['raw.csv'], replay['files']['raw.csv']
    buffers = [io.BytesIO() for _ in WINDOWS[i]]
    hashes = [hashlib.sha256(), hashlib.sha256()]
    first_diff = None
    with opened(BASE, a['path'], a) as (old, _), opened(BASE, b['path'], b) as (new, _):
        for j, f in enumerate((old, new)):
            line = f.readline()
            hashes[j].update(line)
            header = next(csv.reader([line.decode()]))
            if not j:
                original = header
        need(len(original) == 325 and original == header[:325] and len(header) == 345)
        columns = [header.index(k) for k in names]
        slot = 0
        for n, left in enumerate(old, 1):
            right = new.readline()
            hashes[0].update(left)
            hashes[1].update(right)
            if first_diff is None and not right.startswith(left.rstrip(b'\r\n') + b','):
                first_diff = n
            if slot < len(buffers):
                ps = round(float(right.partition(b',')[0])*1e12, 8)
                start = WINDOWS[i][slot][2]
                if ps >= start + 190:
                    slot += 1
                elif ps >= start:
                    buffers[slot].write(right)
        need(not new.read(1) and n == prior['rows'] == replay['rows'])
    need([d.hexdigest() for d in hashes] == [a['sha256'], b['sha256']])
    frames = []
    for f in buffers:
        f.seek(0)
        x = np.loadtxt(f, delimiter=',', usecols=columns)
        need(len(x) == 19000 and np.isfinite(x).all())
        frames.append(dict(zip(names, x.T)))
    return frames, first_diff


def state(frame, names, mask):
    low, high = RULE['state_centers_uA']['T1']
    radius = (high-low)/3
    word = 0
    for bit, k in enumerate(names):
        ua = frame[k][mask]*1e6
        if np.max(abs(ua-high)) <= radius:
            word |= 1 << bit
        elif np.max(abs(ua-low)) > radius:
            return None
    return word


def spans(y, t, level):
    # Native samples only. Threshold landmarks are not flux counts.
    out = []
    edges = np.diff(np.r_[False, y >= level, False].astype(int))
    for a, b in zip(np.flatnonzero(edges == 1), np.flatnonzero(edges == -1)):
        peak = a + np.argmax(y[a:b])
        out.append([float(t[a]), float(t[peak]), float(t[b-1]), float(y[peak])])
    return out


def describe(frame, sel, groups, references):
    t = frame['time'][sel]
    ps = (t*1e12).round(8)
    area = lambda x: float(trapezoid_integral(x, t)/PHI0)
    signals = {}
    for k, values in frame.items():
        if k[0] not in 'VI':
            continue
        y = values[sel]
        row = dict(min_SI=float(y.min()), min_ps=float(ps[y.argmin()]),
                   max_SI=float(y.max()), max_ps=float(ps[y.argmax()]))
        if k.startswith('V('):
            row.update(net_phi0=area(y), pos_phi0=area(y.clip(min=0)), neg_phi0=area(y.clip(max=0)))
            if k in references:
                level = RULE['thresholds_mV'][references[k]] * 1e-3
                row.update(screen_V=level, positive=spans(y, ps, level), negative=spans(-y, ps, level))
        signals[k] = row
    pairs = {}
    for p, v in zip(groups['phase'], groups['junction']):
        need(p[1:] == v[1:])
        raw = frame[p][sel]
        phi = np.asarray(continuous_unwrap(raw))
        step = np.diff(phi)/math.tau
        turns = float((phi[-1]-phi[0])/math.tau)
        net = signals[v]['net_phi0']
        # A marker every half-integer relative turn, either direction.
        # Re-crossings are retained, with no dead time or event inference.
        band = np.floor((phi-phi[0])/math.tau + .5).astype(int)
        edges = np.flatnonzero(np.diff(band)) + 1
        pairs[p] = dict(voltage=v, raw_rad=[float(raw[0]), float(raw[-1])],
                        max_abs_raw_step_rad=float(abs(np.diff(raw)).max()),
                        net_turns=turns, positive_travel=float(step.clip(min=0).sum()),
                        negative_travel=float(step.clip(max=0).sum()),
                        net_phi0=net, turns_minus_phi0=turns-net,
                        crossings_ps_band=[[float(ps[j]), int(band[j])] for j in edges])
    return dict(samples=len(ps), first_ps=float(ps[0]), last_ps=float(ps[-1]),
                signals=signals, junctions=pairs)


def extract(i, rid):
    need(rid == NEW_RUNS[i])
    old, _ = record(BASE, PARENTS[i], RUNS[i])
    new, _ = record(BASE, A5[i], rid)
    need(old['mechanical'] == new['mechanical'] == 'PASS')
    ports, pins, groups = info(i)
    side, bit = ('A', 2) if i == 0 else ('B', 1)
    bank = [f'I(L9|XL{side}_T1_B{k})' for k in range(10)]
    names = list(dict.fromkeys(['time', *ports, *pins, *bank]))
    frames, diff = project(i, old, new, names)
    event = new['files']['EVENT_INDEX.csv']
    with opened(BASE, event['path'], event) as (f, _):
        data = f.read()
        need(hashlib.sha256(data).hexdigest() == event['sha256'])
        rows = list(csv.DictReader(data.decode().splitlines()))
    result = dict(case=A5[i], run_id=rid, input_commit=new['execution_head'],
                  raw_sha256=new['raw_sha256'], group=new['group'],
                  parent_case=PARENTS[i], parent_run=RUNS[i], parent_group=OLD_GROUP[i],
                  parent_input=old['execution_head'], parent_raw_sha256=old['raw_sha256'],
                  rows=new['rows'], first_projection_difference_1based=diff,
                  original_324_byte_equal=diff is None, physical_review='PENDING', windows=[])
    ref = {k:'L_carry' for k in [*groups['chain'][:-1], ports[4]]}
    ref.update({ports[0]:'column', ports[2]:'L_input'})
    for frame, (tx, plane, lo, hi) in zip(frames, WINDOWS[i]):
        start = lo + 10
        e, = [r for r in rows if r['module'] == 'Local'+side and
              int(r['transaction']) == tx and r['action'] == f'COUNT_P{plane}']
        need(float(e['source_start_ps']) == start and float(e['end_ps_exclusive']) == start+180)
        t = (frame['time']*1e12).round(8)
        need(t[0] == lo and t[-1] == start + 179.99)
        view = describe(frame, t < hi, groups, ref)
        full = describe(frame, t >= start, groups, ref)
        theory = [int(e[k].split(';')[j]) for k, j in
                  [('direct_LSB',bit), ('carry_out_LSB',bit-1), ('arrivals_LSB',bit)]]
        readback = [full['signals'][k]['net_phi0'] for k in ports[:3]]
        flag = [abs(a-b)>RULE['area_tolerance_phi0'] for a, b in zip(theory, readback)]
        stable = state(frame, bank, (t >= start+140) & (t < start+170))
        result['windows'].append(dict(tx=tx, plane=plane, count_ps=start,
            theoretical_before=int(e['initial_T1']), theoretical_after=int(e['expected_T1']),
            checkpoint_word=stable, ports=ports[:3], theory=theory, net_phi0=readback,
            outside_area_band=flag, display=view, full=full))
        print(start, 'expected', theory, 'net', np.round(readback, 6),
              'state', stable, '/', e['expected_T1'], 'JJ (turns, area)',
              [(round(r['net_turns'], 5),round(r['net_phi0'], 5)) for r in full['junctions'].values()])
    print('First differing original row', diff)
    return result


if __name__ == '__main__':
    case, run_id, target = sys.argv[1:]
    obj = extract(A5.index(case), run_id)
    with Path(target).open('x', encoding='utf8') as out:
        json.dump(obj, out, indent=2, allow_nan=False)
        out.write('\n')
