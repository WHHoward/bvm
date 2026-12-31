"""Additional input validation for the fixed LS31 matrix. No solver entry."""
from collections import Counter
import re

from vault import need


def array_drives(rows):
    need(rows in (8, 16), 'LS_ROWS')
    return {f'I(I_{kind}_{s}_{axis}{i})' for s in 'ABCD'[:rows//4]
            for kind, axis in [('WL', 'R'), ('BL', 'C'), ('SE', 'R')] for i in range(4)}


def check_case(case, m, header, spec):
    match = re.fullmatch(r'R3_LS31_(B[12]|C[123])_(SAFE|NOM|TIGHT|POINTS|CHECK|FIX1|FIX2)', case.name)
    need(match and m['study']=='LS31' and m['mode']==match[1], 'LS_SCOPE')
    rows = 8 if match[1][0]=='B' else 16
    bits = 7 if rows==8 else 8
    need(m['rows']==rows and m['bits']==bits and m['dt_ps']==0.01
         and 0<m['stop_ps']<=50000, 'LS_GEOMETRY')
    deck = (case/'deck.cir').read_text().upper().splitlines()
    need([l for l in deck if l.startswith('.TRAN')]==
         [f".TRAN 0.01P {m['stop_ps']}P 0 0.01P 0"], 'LS_GRID')
    need([l.split()[1] for l in deck if l.startswith('.PRINT ')]==header[1:], 'LS_PROBES')
    lines = [l.split() for l in deck if l.startswith(('X','R'))]
    cells = {t[0]:t[1:] for t in lines}
    counts = Counter(t[-1] for t in lines if t[0].startswith('X'))
    need(len(cells)==len(lines) and counts['BVM']==counts['BQ']==rows*4
         and counts['T1']==counts['THMITLL_DFF']==bits and counts['DCSFQ2']==2*bits
         and set(counts)=={'BVM','BQ','T1','THMITLL_DFF','DCSFQ2','SJTL','JTL2','CB'},
         'LS_COUNTS')
    stim = (case/'stimulus.inc').read_text().upper().splitlines()
    drives = [f"I({l.split()[0]})" for l in stim if l.startswith('I')]
    need(len(drives)==len(set(drives)) and set(drives)==array_drives(rows)
         and set(drives)<=set(header), 'LS_DRIVES')
    for s in 'ABCD'[:rows//4]:
        for i in range(4):
            for j in range(4):
                k = f'R{i}C{j}'
                need(cells.get(f'X{s}_BVM_{k}')==
                     [f'{s}_WL_R{i}',f'{s}_BL_C{j}',f'{s}_SE_R{i}',f'{s}_SL_{k}','BVM']
                     and cells.get(f'X{s}_BQ_{k}')==
                     [f'{s}_SL_{k}',f'{s}_MERGE_{i}_C{j}','BQ'], 'LS_ARRAY')
    for i in range(bits):
        need(cells.get(f'XT1_B{i}')==[f'T1_I_B{i}',f'READ_B{i}',f'S_B{i}',f'C_B{i}',
             f'BIAS1_B{i}',f'BIAS2_B{i}',f'BIAS3_B{i}','T1']
             and cells.get(f'XBANK_B{i}')==[f'DATA_B{i}',f'CLK_B{i}',f'Q_OUT_B{i}','THMITLL_DFF']
             and cells.get(f'R_OUT_B{i}')==[f'OUT_B{i}','0','12'], 'LS_BANK')
        need({f'I(L9|XT1_B{i})',f'I(L3|XBANK_B{i})',f'V(OUT_B{i})',f'V(READ_B{i})',
              f'V(CLK_B{i})',f'V(T1_I_B{i})',f'V(C_B{i})'}<=set(header), 'LS_PINS')
    out = {f'V(OUT_B{i})' for i in range(bits)}
    need(any(out<=set(g['signals']) for g in spec.values()), 'LS_OUT')
    for g in spec.values():
        a,b = g['window_ps']
        need(0<=a<b<=m['stop_ps'] and len(g['signals'])==len(set(g['signals']))>0
             and (b-a)*len(g['signals'])/0.01<=3200000, 'LS_PAGE')
        if g.get('merge_exact_plateaus'):
            need(len(g['signals'])==10 and all(n.startswith('I(') for n in g['signals']), 'LS_FOCUS')
