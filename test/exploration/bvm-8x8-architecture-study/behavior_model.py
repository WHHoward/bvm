#!/usr/bin/env python3
"""Exact unsigned digital contracts. No JoSIM, waveform, JJ, or SFQ model."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MATH = '已由数学模型验证'
ASSUME = '设计假设'


class Widths:
    def __init__(self):
        self.records = {}
        self.pair = (0, 0)

    def unsigned(self, name, value, width):
        if type(value) is not int or value < 0 or value >= (1 << width):
            raise OverflowError(f'{name}={value} does not fit unsigned {width} bits')
        rec = self.records.setdefault(name, {'declared_bits': width, 'maximum': -1,
                                             'witness': None, 'checks': 0})
        if rec['declared_bits'] != width:
            raise ValueError(f'inconsistent declared width for {name}')
        rec['checks'] += 1
        if value > rec['maximum']:
            rec['maximum'] = value
            rec['witness'] = self.pair
        return value


def ideal_core4(a, b):
    """V9 row R1=LSB, column C1=MSB; exact bit partial sums, no A*B oracle."""
    if type(a) is not int or type(b) is not int or not 0 <= a < 16 or not 0 <= b < 16:
        raise ValueError('core inputs must be unsigned four-bit integers')
    columns = [0] * 7
    for row in range(4):
        for col in range(4):
            columns[row + 3 - col] += ((a >> row) & 1) & ((b >> (3-col)) & 1)
    # Mathematical weighted addition; actual T1 behavior is not inferred here.
    return sum(count << bit for bit, count in enumerate(columns))


class Capture8:
    """Ideal clear/capture/close protocol; bit presence is not a measured SFQ count."""
    def __init__(self):
        self.bits = [0] * 8
        self.tag = None
        self.valid = False
        self.open = False

    def begin(self, tag):
        if self.open:
            raise ValueError('previous capture window has not closed')
        self.bits = [0] * 8
        self.tag = tag
        self.valid = False
        self.open = True

    def pulse_present(self, bit):
        if not self.open or not 0 <= bit < 8:
            raise ValueError('capture bit outside 0..7')
        self.bits[bit] = 1

    def close(self, tag):
        if not self.open or tag != self.tag:
            raise ValueError('transaction/slot tag mismatch')
        self.valid = True
        self.open = False
        return sum(v << i for i, v in enumerate(self.bits))


class Core4:
    def __init__(self):
        self.capture = Capture8()
        self.calls = 0

    def compute(self, a, b, tag):
        self.calls += 1
        self.capture.begin(tag)
        ideal_word = ideal_core4(a, b)
        for bit in range(8):
            if (ideal_word >> bit) & 1:
                self.capture.pulse_present(bit)
        return self.capture.close(tag)


class Architecture:
    def __init__(self, name, ncores):
        self.name = name
        self.cores = [Core4() for _ in range(ncores)]
        self.widths = Widths()
        self.tx = 0
        self.schedule = []

    def start(self, a, b):
        if type(a) is not int or type(b) is not int or not 0 <= a < 256 or not 0 <= b < 256:
            raise ValueError('operands must be unsigned eight-bit integers')
        self.tx += 1
        self.widths.pair = (a, b)
        self.schedule = []
        # Input latches: each entire transaction uses this immutable pair.
        self.latched_inputs = (a, b)
        self.u('A', a, 8); self.u('B', b, 8)
        return (self.u('A_L', a & 15, 4), self.u('A_H', a >> 4, 4),
                self.u('B_L', b & 15, 4), self.u('B_H', b >> 4, 4))

    def u(self, name, value, width):
        return self.widths.unsigned(name, value, width)

    def partial(self, core, slot, name, a, b):
        word = self.cores[core].compute(a, b, (self.tx, slot, name))
        self.schedule.append({'slot': slot, 'core': core, 'term': name,
                              'A4': a, 'B4': b, 'captured_word': word})
        return self.u(name, word, 8)


class ParallelFour(Architecture):
    def __init__(self):
        super().__init__('PARALLEL_4', 4)

    def execute(self, a, b):
        al, ah, bl, bh = self.start(a, b)
        p00 = self.partial(0, 0, 'P00', al, bl)
        p01 = self.partial(1, 0, 'P01', al, bh)
        p10 = self.partial(2, 0, 'P10', ah, bl)
        p11 = self.partial(3, 0, 'P11', ah, bh)
        row_low = self.u('ROW_LOW', p00 + (p01 << 4), 12)
        row_high = self.u('ROW_HIGH', p10 + (p11 << 4), 12)
        shifted_high = self.u('ROW_HIGH_SHIFT4', row_high << 4, 16)
        result = self.u('PRODUCT', row_low + shifted_high, 16)
        # Alternative cross-term reduction is also bounded/checked; these nodes
        # are verification instrumentation, not extra adders in the primary design.
        cross = self.u('CROSS', p01 + p10, 9)
        shifted = self.u('CROSS_SHIFT4', cross << 4, 13)
        low = self.u('LOW_SUM', p00 + shifted, 13)
        high = self.u('P11_SHIFT8', p11 << 8, 16)
        if result != low + high:
            raise AssertionError('row-tree and cross-term reductions disagree')
        return result


class DualTwo(Architecture):
    def __init__(self):
        super().__init__('REUSE_2', 2)

    def execute(self, a, b):
        al, ah, bl, bh = self.start(a, b)
        p00 = self.partial(0, 0, 'P00', al, bl)
        p01 = self.partial(1, 0, 'P01', al, bh)
        low = self.u('ROW_LOW', p00 + (p01 << 4), 12)
        p10 = self.partial(0, 1, 'P10', ah, bl)
        p11 = self.partial(1, 1, 'P11', ah, bh)
        high = self.u('ROW_HIGH', p10 + (p11 << 4), 12)
        high_shift = self.u('ROW_HIGH_SHIFT4', high << 4, 16)
        return self.u('PRODUCT', low + high_shift, 16)


class SerialOne(Architecture):
    def __init__(self):
        super().__init__('REUSE_1', 1)
        self.accumulator = 0

    def execute(self, a, b):
        al, ah, bl, bh = self.start(a, b)
        self.accumulator = 0
        p00 = self.partial(0, 0, 'P00', al, bl)
        self.accumulator = self.u('ACC_AFTER_P00', p00, 8)
        p01 = self.partial(0, 1, 'P01', al, bh)
        t01 = self.u('P01_SHIFT4', p01 << 4, 12)
        self.accumulator = self.u('ACC_AFTER_P01', self.accumulator + t01, 12)
        p10 = self.partial(0, 2, 'P10', ah, bl)
        t10 = self.u('P10_SHIFT4', p10 << 4, 12)
        self.accumulator = self.u('ACC_AFTER_P10', self.accumulator + t10, 13)
        p11 = self.partial(0, 3, 'P11', ah, bh)
        t11 = self.u('P11_SHIFT8', p11 << 8, 16)
        self.accumulator = self.u('ACC_AFTER_P11', self.accumulator + t11, 16)
        return self.u('PRODUCT', self.accumulator, 16)


def independent_bit_oracle8(a, b):
    """Separate eight-row shift/add oracle, using bitwise ripple addition."""
    total = 0
    for j in range(8):
        word = (a << j) if (b >> j) & 1 else 0
        carry = result = 0
        for bit in range(16):
            x, y = (total >> bit) & 1, (word >> bit) & 1
            result |= (x ^ y ^ carry) << bit
            carry = (x & y) | ((x ^ y) & carry)
        if carry:
            raise OverflowError('independent oracle overflow')
        total = result
    return total


def mutation_checks():
    # Each erroneous implementation must differ from the independent oracle.
    probes = {}
    a = b = 255
    p = [225] * 4
    probes['truncate_cross_to_8_bits'] = ((p[0] + (((p[1]+p[2]) & 255) << 4) + (p[3] << 8)) != a*b)
    probes['wrong_high_shift_7'] = (225 + (450 << 4) + (225 << 7) != a*b)
    wrong_column_word = sum((((1 >> row) & 1) & ((1 >> (3-col)) & 1)) << (row+col)
                            for row in range(4) for col in range(4))
    probes['reversed_column_mapping'] = wrong_column_word != 1*1
    cap = Capture8(); cap.begin('old'); cap.pulse_present(0); cap.close('old')
    stale_mutant = sum(v << i for i, v in enumerate(cap.bits))  # deliberately omit clear
    cap.begin('new_zero'); cleared = cap.close('new_zero')
    probes['stale_zero_capture'] = stale_mutant != cleared and cleared == 0
    try:
        Widths().unsigned('underwidth_cross', 450, 8)
    except OverflowError:
        probes['underwidth_cross_guard'] = True
    else:
        probes['underwidth_cross_guard'] = False
    try:
        Widths().unsigned('underwidth_product', 65025, 15)
    except OverflowError:
        probes['underwidth_product_guard'] = True
    else:
        probes['underwidth_product_guard'] = False
    if not all(probes.values()):
        raise AssertionError(probes)
    return probes


def verify():
    architectures = [ParallelFour(), DualTwo(), SerialOne()]
    digests = {a.name: hashlib.sha256() for a in architectures}
    for a in range(256):
        for b in range(256):
            expected = a * b  # independent language-level mathematical oracle
            if independent_bit_oracle8(a, b) != expected:
                raise AssertionError(('independent oracle', a, b))
            for arch in architectures:
                got = arch.execute(a, b)
                if got != expected:
                    raise AssertionError((arch.name, a, b, expected, got))
                digests[arch.name].update(f'{a},{b},{got}\n'.encode())
    # Reuse the same objects through nonzero -> zero and asymmetric transitions.
    stream = [(255, 255), (0, 0), (18, 52), (171, 205), (0, 255), (128, 1), (1, 128)]
    for arch in architectures:
        for a, b in stream:
            if arch.execute(a, b) != a*b:
                raise AssertionError(('state leakage', arch.name, a, b))
    traces = []
    for a, b in [(0, 0), (255, 255), (18, 52), (171, 205)]:
        for arch_class in [ParallelFour, DualTwo, SerialOne]:
            arch = arch_class(); result = arch.execute(a, b)
            traces.append({'architecture': arch.name, 'A': a, 'B': b,
                           'mathematical_product': result, 'schedule': arch.schedule})
    report = {
        'schema': 'bvm-8x8-ideal-behavior-verification-v1', 'evidence': MATH,
        'cases_per_architecture': 65536, 'architectural_evaluations': 196608,
        'physical_solve_count': 0, 'solver_invoked': False,
        'core_contract': {'evidence': ASSUME, 'description': 'ideal exact unsigned 4x4 word, perfect pulse-presence capture, explicit clear/valid/tag; no JJ or electrical state'},
        'oracle': 'independent Python A*B plus separate 8-row bitwise ripple-add oracle',
        'status': 'MATHEMATICAL_MODEL_PASS',
        'scientific_physical_status': 'NOT_VALIDATED',
        'architectures': {a.name: {'cases': 65536, 'mismatches': 0,
                                   'result_digest_sha256': digests[a.name].hexdigest(),
                                   'core_count': len(a.cores), 'slots_per_transaction': 4//len(a.cores),
                                   'core_calls_per_transaction': 4,
                                   'widths': a.widths.records} for a in architectures},
        'mutation_checks': mutation_checks(),
        'cross_transaction_stream': stream,
        'notes': ['No timing, analog current, SFQ event count, T1 truth table, reset dynamics, or load is modeled.',
                  'PARALLEL_4 primary reduction is two concurrent 12-bit row adds plus a 16-bit add; CROSS/LOW_SUM also verify an alternative three-stage reduction.',
                  'Integer guards reject overflow; computed results are not masked to fit their declared width.'],
    }
    (HERE/'model_results.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    (HERE/'example_traces.json').write_text(json.dumps({'evidence': MATH, 'traces': traces}, ensure_ascii=False, indent=2)+'\n')
    with (HERE/'intermediate_widths.csv').open('w', newline='') as f:
        w = csv.writer(f); w.writerow(['architecture', 'node', 'declared_bits', 'observed_maximum', 'minimum_bits_for_maximum', 'witness_A', 'witness_B', 'checks_including_stream', 'evidence'])
        for arch in architectures:
            for name, rec in arch.widths.records.items():
                w.writerow([arch.name, name, rec['declared_bits'], rec['maximum'], max(1,rec['maximum'].bit_length()), *rec['witness'], rec['checks'], MATH])
    print(json.dumps({'status': report['status'], 'architectures': 3, 'cases_each': 65536,
                      'physical_solve_count': 0, 'mutation_checks': report['mutation_checks']}, ensure_ascii=False))
    return report


if __name__ == '__main__':
    verify()
