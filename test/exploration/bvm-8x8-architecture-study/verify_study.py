#!/usr/bin/env python3
"""Run only Python/netlist checks; write verification metadata in the new study."""
import hashlib
import json
import platform
import subprocess
import unittest
from pathlib import Path

import behavior_model
import netlist_audit
import test_models

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def main():
    audit = netlist_audit.audit()
    before = audit['input_hashes']
    models = behavior_model.verify()
    tests = unittest.defaultTestLoader.loadTestsFromModule(test_models)
    result = unittest.TextTestRunner(verbosity=2).run(tests)
    if not result.wasSuccessful():
        raise AssertionError('protocol tests failed')
    after = {name: netlist_audit.sha(ROOT/name) for name in before}
    if before != after:
        raise AssertionError('existing source/input files changed during study')
    # Existing tracked files must remain untouched; study is the only permitted addition.
    changed = subprocess.check_output(['git','diff','--name-only', netlist_audit.EXPECTED_HEAD], cwd=ROOT, text=True).splitlines()
    prefix = HERE.relative_to(ROOT).as_posix()+'/'
    if any(not path.startswith(prefix) for path in changed):
        raise AssertionError(f'existing tracked file modified: {changed}')
    outputs = sorted(p for p in HERE.iterdir() if p.is_file() and p.name!='verification.json')
    report = {'schema':'bvm-8x8-study-verification-v1', 'source_head':audit['source_head'],
              'evidence':'已由数学模型验证', 'netlist_evidence':'已由网表证实',
              'python':platform.python_version(), 'command':'python3 -B verify_study.py',
              'physical_solve_count':0, 'solver_invoked':False,
              'model_status':models['status'], 'cases_per_architecture':65536,
              'architecture_count':3, 'unit_tests':result.testsRun,
              'netlist_source_hashes_unchanged':before==after,
              'existing_tracked_files_modified':[],
              'review_ceiling':'arithmetic and static inventory only; physical validation pending',
              'artifacts_sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in outputs}}
    (HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print('STUDY_VERIFIED: 3 x 65536 arithmetic cases; existing inputs unchanged; JoSIM calls = 0')


if __name__=='__main__':
    main()
