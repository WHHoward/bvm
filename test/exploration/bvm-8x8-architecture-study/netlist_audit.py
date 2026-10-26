#!/usr/bin/env python3
"""Read-only V9 SPICE inventory. Writes audit products only beside this script."""
from __future__ import annotations

import csv
import hashlib
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V9 = ROOT / 'test/exploration/sfq_clock_two_read_v1'
EXPECTED_HEAD = 'c9ad9c14adb46c8e57e6cd8136d1e0bc188a9506'
NET = '已由网表证实'


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def lines(path: Path):
    """Small, fail-closed parser for the frozen fixture, not a general SPICE parser."""
    pending = None
    for number, raw in enumerate(path.read_text().splitlines(), 1):
        text = raw.strip()
        if not text or text.startswith(('*', '$')):
            continue
        text = text.split('$', 1)[0].strip()
        if text.startswith('+'):
            if pending is None:
                raise ValueError(f'orphan continuation {path}:{number}')
            pending = (pending[0], pending[1] + ' ' + text[1:].strip())
        else:
            if pending:
                yield pending
            pending = (number, text)
    if pending:
        yield pending


def audit():
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    subprocess.check_call(['git','cat-file','-e',EXPECTED_HEAD+'^{commit}'], cwd=ROOT)
    template = V9 / 'template/deck_v9_shared_row_se_bl.cir'
    sm_path = V9 / 'template/source_manifest.json'
    sm = json.loads(sm_path.read_text())
    if sha(template) != sm['template_sha256']:
        raise ValueError('template hash mismatch')
    sources = [template]
    records = []
    for item in sm['source_closure']:
        path = V9 / 'template/sources_frozen' / item['file']
        if sha(path) != item['sha256']:
            raise ValueError(f'source closure mismatch: {path}')
        sources.append(path)
        records.append({'path': str(path.relative_to(ROOT)), 'sha256': sha(path),
                        'role': item['role'], 'evidence': NET})
    top = []
    defs = {}
    model_definitions = []
    for path in sources:
        current = None
        for number, text in lines(path):
            f = text.split()
            token = f[0].lower()
            if token == '.subckt':
                key = f[1].upper()
                if key in defs:
                    raise ValueError(f'duplicate subckt {key}')
                current = {'name': f[1], 'ports': f[2:], 'elements': [],
                           'source': str(path.relative_to(ROOT)), 'line': number}
                defs[key] = current
            elif token == '.ends':
                current = None
            elif token == '.model':
                model_definitions.append({'source': str(path.relative_to(ROOT)),
                                          'line': number, 'definition': text})
            elif not token.startswith('.'):
                entry = {'name': f[0], 'tokens': f, 'source': str(path.relative_to(ROOT)),
                         'line': number}
                if current is not None:
                    current['elements'].append(entry)
                elif path == template:
                    top.append(entry)
    includes = [text.split(None, 1)[1] for _, text in lines(template)
                if text.lower().startswith('.include ')]
    expected_includes = {f'sources_frozen/{x["file"]}' for x in sm['source_closure']} | {'stimulus.inc'}
    if set(includes) != expected_includes or len(includes) != len(expected_includes):
        raise ValueError('include closure differs from manifest')
    by_name = {e['name'].upper(): e for e in top}
    if len(by_name) != len(top):
        raise ValueError('duplicate top-level element')
    instances = [e for e in top if e['name'][0].upper() == 'X']
    counts = Counter()
    nested_counts = Counter()
    jj_total = 0
    inventory = []

    def expand(entry, stack=()):
        nonlocal jj_total
        f = entry['tokens']; module = f[-1].upper()
        if module not in defs or module in stack:
            raise ValueError(f'unknown/recursive module {module}')
        sub = defs[module]
        if len(f) != len(sub['ports']) + 2:
            raise ValueError(f'pin-count mismatch {entry}')
        nested_counts[module] += 1
        for child in sub['elements']:
            if child['name'][0].upper() == 'X':
                expand(child, stack + (module,))
            elif child['name'][0].upper() == 'B':
                jj_total += 1

    for entry in instances:
        f = entry['tokens']; module = f[-1].upper(); counts[module] += 1
        expand(entry)
        inventory.append({'instance': entry['name'], 'module': defs[module]['name'],
                          'ports': ' '.join(f[1:-1]), 'deck_line': entry['line'],
                          'source': defs[module]['source'], 'evidence': NET})
    cell_map = []
    for r in range(1, 5):
        for c in range(1, 5):
            cell = f'R{r}C{c}'; diagonal = r - 1 + 4 - c
            bvm = by_name[f'XBVM_{cell}']['tokens']
            qb = by_name[f'XBQ_{cell}']['tokens']
            if bvm != [f'XBVM_{cell}', f'WL_R{r}', f'BL_C{c}', f'SE_R{r}', f'SL_{cell}', 'BVM']:
                raise ValueError(f'cell wiring mismatch {cell}')
            if qb[1] != f'SL_{cell}' or not qb[2].startswith(f'MERGE_D{diagonal}_'):
                raise ValueError(f'QB diagonal mismatch {cell}')
            cell_map.append({'cell': cell, 'A_bit': r - 1, 'B_bit': 4 - c,
                             'diagonal': diagonal, 'BVM_pins': bvm[1:-1], 'QB_pins': qb[1:-1]})
    array_sjtl = Counter(); carry_sjtl = Counter()
    for entry in instances:
        name = entry['name']
        if match := re.fullmatch(r'XSJTL_D([0-6])_L\d+(?:_S\d+)?', name):
            array_sjtl[int(match[1])] += 1
        if match := re.fullmatch(r'XSJTL_CARRY_D([1-6])(?:_S\d+)?', name):
            carry_sjtl[int(match[1])] += 1
    output_connections = []
    for k in range(7):
        f = by_name[f'XT1_D{k}']['tokens']
        expected_c = f'C_D{k}' if k < 6 else 'DFF_IN'
        if f[1:5] != [f'T1_I_D{k}', f'CLK_D{k}', f'S_D{k}', expected_c]:
            raise ValueError('T1 pin map mismatch')
        if by_name[f'XJTL_S_D{k}_1']['tokens'][1:3] != [f'S_D{k}', f'S_D{k}_OUT_1'] or by_name[f'XJTL_S_D{k}_2']['tokens'][1:3] != [f'S_D{k}_OUT_1', f'S_D{k}_OUT']:
            raise ValueError('Sum output JTL chain mismatch')
        if by_name[f'R_S_D{k}']['tokens'][1:] != [f'S_D{k}_OUT', '0', '12']:
            raise ValueError('Sum load mismatch')
        if by_name[f'R_TRIG_CLK_D{k}']['tokens'][1:] != [f'CLK_RAW_D{k}', f'CLK_D{k}_IN1', '2']:
            raise ValueError('clock series resistor mismatch')
        if by_name[f'XDCSFQ_D{k}']['tokens'][1:3] != [f'CLK_D{k}_IN1', f'CLK_D{k}_IN2'] or by_name[f'XJTL_IN_D{k}']['tokens'][1:3] != [f'CLK_D{k}_IN2', f'CLK_D{k}']:
            raise ValueError('clock shaping chain mismatch')
        output_connections.append({'bit': k, 'node': f'S_D{k}_OUT', 'path': f'T1.S -> 2 x jtl2 -> 12 ohm', 'evidence': NET})
    if by_name['XDFF']['tokens'][1:4] != ['DFF_IN', 'CLK_DFF', 'DFF_O']:
        raise ValueError('DFF map mismatch')
    output_connections.append({'bit': 7, 'node': 'DFF_O', 'path': 'T1_D6.C -> THmitll_DFF -> 12 ohm', 'evidence': NET})
    if any(x['tokens'][-1].upper() == 'THMITLL_MERGE' for x in instances):
        raise ValueError('unexpected active MERGE')
    for k in range(1, 7):
        drivers = [e['name'] for e in instances if e['tokens'][-1].upper() == 'CB' and e['tokens'][-2] == f'T1_I_D{k}']
        if len(drivers) != 2 or f'XCB_CARRY_D{k}' not in drivers:
            raise ValueError(f'expected direct two-CB join at D{k}')
        if f'R_C_D{k-1}' in by_name:
            raise ValueError('unexpected intermediate carry terminator')
    reference = V9 / sm['topology_reference']['file']
    if sha(reference) != sm['topology_reference']['sha256']:
        raise ValueError('historical topology reference hash mismatch')
    def body(path):
        return [t for _, t in lines(path) if not t.lower().startswith(('.print ', '.tran '))]
    if body(reference) != body(template):
        raise ValueError('template differs electrically from registered V9 reference')
    definition_summary = {}
    for key, d in defs.items():
        jj = [e['name'] for e in d['elements'] if e['name'][0].upper() == 'B']
        definition_summary[key] = {'source': d['source'], 'ports': d['ports'],
                                   'jj_names': jj, 'jj_per_instance': len(jj),
                                   'active_instance_count': nested_counts[key], 'evidence': NET}
    evidence_indexes = {}
    for filename in ['FULL256_SE375_INDEX.csv', 'SE375_90PS_8CASE_INDEX.csv']:
        path = V9/'runs'/filename
        with path.open(newline='') as stream:
            entries = list(csv.DictReader(stream))
        evidence_indexes[filename] = {'rows': len(entries), 'sha256': sha(path),
                                     'scientific_states': dict(Counter(r['SCIENTIFIC_STATUS'] for r in entries)),
                                     'evidence': NET, 'meaning': 'index metadata only, no raw interpretation'}
    inputs = [V9/'README.md', V9/'USER_CASE.env', V9/'scripts/platform.py',
              ROOT/'scripts/bvm_stimulus.py', sm_path, reference, template] + sources[1:]
    inputs += [V9/'runs'/name for name in evidence_indexes]
    for path in inputs:
        rel = path.relative_to(ROOT).as_posix()
        committed = subprocess.check_output(['git','show',f'{EXPECTED_HEAD}:{rel}'], cwd=ROOT)
        if hashlib.sha256(committed).hexdigest() != sha(path):
            raise ValueError(f'live input differs from pinned commit: {rel}')
    report = {'schema': 'bvm-8x8-netlist-audit-v1', 'source_head': EXPECTED_HEAD,
              'working_head_at_audit': head,
              'github_master_sha_at_start': EXPECTED_HEAD, 'evidence': NET,
              'template': str(template.relative_to(ROOT)), 'sources': records,
              'definitions': definition_summary, 'top_level_counts': dict(sorted(counts.items())),
              'expanded_module_counts': dict(sorted(nested_counts.items())),
              'expanded_JJ_count': jj_total, 'active_top_instances': len(instances),
              'array_sjtl_per_diagonal': dict(sorted(array_sjtl.items())),
              'carry_sjtl_per_destination': dict(sorted(carry_sjtl.items())),
              'cells': cell_map, 'outputs': output_connections,
              'model_definitions': model_definitions, 'includes': includes,
              'existing_index_metadata': evidence_indexes,
              'reference_body_equivalent_ignoring_print_tran_comments': True,
              'input_hashes': {str(p.relative_to(ROOT)): sha(p) for p in inputs},
              'new_peripheral_device_counts': 'UNKNOWN: no physical implementation designed',
              'solver_invoked': False, 'raw_analysis_performed': False}
    (HERE/'netlist_audit.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    with (HERE/'instance_inventory.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(inventory[0])); writer.writeheader(); writer.writerows(inventory)
    with (HERE/'resource_comparison.csv').open('w', newline='') as f:
        writer = csv.writer(f); writer.writerow(['module', 'one_core', 'two_core_replicas', 'four_core_replicas', 'evidence', 'new_periphery'])
        for module, count in sorted(counts.items()):
            writer.writerow([module, count, count*2, count*4, '单核已由网表证实；复制规模为设计假设', 'UNKNOWN'])
        writer.writerow(['JJ_EXPANDED', jj_total, jj_total*2, jj_total*4, '单核已由网表证实；复制规模为设计假设', 'UNKNOWN'])
    print(json.dumps({'counts': dict(counts), 'JJ': jj_total, 'top_instances': len(instances), 'solver_invoked': False}, ensure_ascii=False))
    return report


if __name__ == '__main__':
    audit()
