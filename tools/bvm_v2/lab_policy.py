"""Shared local/remote, read-only BVM policy. No user-supplied filesystem paths."""
from datetime import datetime, timezone
import hashlib
import json
import re

ROOT = 'lab.bvm.runs'
SCOPE = 'bvm-published-r2'
SERIES_NAME = 'bvm4x4_t1_d2ff_v1'
A1_CASE = 'A1_T1_REDUCER_11B'
A1_SERIES = 't1_reducer_11b_v1'
A2_CASES = ('A2_DOT8_MAX1800','A2_DOT8_SEQ1107_990')
A3_CASES = ('A3_S1_SEQ1107_990_1107','A3_S2_SEQ1107_990_1107','A3_S2_SEQ1800_0_1440_0')
A4_CASES = ('A4_LONG9_S0_SEQ1026_990_1026',
      'A4_LONG9_S2_SEQ1026_990_1026',
      'A4_S3_SEQ1107_990_1107',
      'A4_MASK16_S2_SEQ218_268_526_455',
      'A4_LONG10_S2_SEQ1024_1200_0',
      'A4_ZERO_WEIGHT_S2_SEQ0_0')
A2_SERIES = 'a2_dot8_v1'
A5_CASES = ('A5_LONG9_COLLISION_PROBE','A5_LONG10_COLLISION_PROBE')
TS_CASES = ('TS01_LONG10_CARRY_DELAY4','TS02_LONG10_LOCAL_HIGH_FIRST',
      'TS03_LONG9_CARRY_DELAY4','TS04_LONG9_LOCAL_HIGH_FIRST',
      'TS05_LONG10_CARRY_DELAY2','TS06_LONG9_CARRY_DELAY2',
      'TS07_LONG10_CARRY_DELAY1','TS08_LONG9_CARRY_DELAY1')
CT_CASES = ('CT01_D1_S0', 'CT01_D1_S1', 'CT02_C1_S0', 'CT02_C1_S1', 'CT03_D2_S0_T20', 'CT03_D2_S1_T20', 'CT04_C2_S0_T20', 'CT04_C2_S1_T20', 'CT05_DC_S0_M20', 'CT05_DC_S0_Z00', 'CT05_DC_S0_P20', 'CT05_DC_S1_M20', 'CT05_DC_S1_Z00', 'CT05_DC_S1_P20')
CT_CASES += ('CT06_DC_S0_M08', 'CT06_DC_S0_M04', 'CT06_DC_S0_M02', 'CT06_DC_S0_M01', 'CT06_DC_S0_P01', 'CT06_DC_S0_P02', 'CT06_DC_S0_P04', 'CT06_DC_S0_P08', 'CT06_DC_S1_M08', 'CT06_DC_S1_M04', 'CT06_DC_S1_M02', 'CT06_DC_S1_M01', 'CT06_DC_S1_P01', 'CT06_DC_S1_P02', 'CT06_DC_S1_P04', 'CT06_DC_S1_P08')
CT_CASES += ('CT07_SHORT_S0_Z00', 'CT07_SHORT_S0_P02', 'CT07_SHORT_S0_P04', 'CT07_SHORT_S0_P08', 'CT07_SHORT_S1_Z00', 'CT07_SHORT_S1_P08', 'CT08_FINE_S0_M07', 'CT08_FINE_S0_M06', 'CT08_FINE_S0_M05', 'CT08_FINE_S0_M03', 'CT08_FINE_S0_P03', 'CT08_FINE_S0_P05', 'CT08_FINE_S0_P06', 'CT08_FINE_S0_P07', 'CT08_FINE_S1_M07', 'CT08_FINE_S1_M06', 'CT08_FINE_S1_M05', 'CT08_FINE_S1_M03', 'CT08_FINE_S1_P03', 'CT08_FINE_S1_P05', 'CT08_FINE_S1_P06', 'CT08_FINE_S1_P07')
CT_CASES += ('CT09_NOCB_JTL_D1_S0', 'CT09_NOCB_JTL_D1_S1', 'CT09_NOCB_JTL_C1_S0', 'CT09_NOCB_JTL_C1_S1', 'CT09_NOCB_JTL_DC_S0_Z00', 'CT09_NOCB_JTL_DC_S0_P04', 'CT09_NOCB_JTL_DC_S0_P06', 'CT09_NOCB_JTL_DC_S0_P20', 'CT09_NOCB_JTL_DC_S1_Z00', 'CT09_NOCB_JTL_DC_S1_P04', 'CT09_NOCB_JTL_DC_S1_P06', 'CT09_NOCB_JTL_DC_S1_P20', 'CT10_NOCB_DC_D1_S0', 'CT10_NOCB_DC_D1_S1', 'CT10_NOCB_DC_C1_S0', 'CT10_NOCB_DC_C1_S1', 'CT10_NOCB_DC_DC_S0_Z00', 'CT10_NOCB_DC_DC_S0_P04', 'CT10_NOCB_DC_DC_S0_P06', 'CT10_NOCB_DC_DC_S0_P20', 'CT10_NOCB_DC_DC_S1_Z00', 'CT10_NOCB_DC_DC_S1_P04', 'CT10_NOCB_DC_DC_S1_P06', 'CT10_NOCB_DC_DC_S1_P20', 'CT11_NOCB_SINGLE_JTL_D1_S0', 'CT11_NOCB_SINGLE_JTL_D1_S1', 'CT11_NOCB_SINGLE_JTL_D2_S0_T60', 'CT11_NOCB_SINGLE_JTL_D2_S1_T60', 'CT11_NOCB_SINGLE_JTL_D2_S0_T40', 'CT11_NOCB_SINGLE_JTL_D2_S1_T40', 'CT11_NOCB_SINGLE_JTL_D2_S0_T20', 'CT11_NOCB_SINGLE_JTL_D2_S1_T20', 'CT11_NOCB_SINGLE_JTL_D2_S0_T08', 'CT11_NOCB_SINGLE_JTL_D2_S1_T08', 'CT11_NOCB_SINGLE_JTL_D2_S0_T04', 'CT11_NOCB_SINGLE_JTL_D2_S1_T04')
CT_CASES += ('CT12_NOCB_SINGLE_PWL_JTL_D1_S0', 'CT12_NOCB_SINGLE_PWL_JTL_D1_S1', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T20', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T20', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T10', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T10', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T08', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T08', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T06', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T06', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T04', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T04')
CT_CASES += ('CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T3500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T3500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T3000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T3000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T2500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T2500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T2000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T2000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T1500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T1500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T1000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T1000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T0500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T0500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T0000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T0000FS', 'CT14_NOCB_SINGLE_PWL_JTL_D3_S0_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D3_S1_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D4_S0_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D4_S1_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D6_S0_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D6_S1_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D8_S0_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D8_S1_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D3_S0_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D3_S1_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D4_S0_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D4_S1_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D6_S0_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D6_S1_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D8_S0_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D8_S1_T04')
CT_CASES += ('CT15_DUAL_PWL_CB_D1_S0', 'CT15_DUAL_PWL_CB_D1_S1', 'CT15_DUAL_PWL_CB_C1_S0', 'CT15_DUAL_PWL_CB_C1_S1', 'CT15_DUAL_PWL_CB_D2_S0_T0000FS', 'CT15_DUAL_PWL_CB_D2_S0_T0500FS', 'CT15_DUAL_PWL_CB_D2_S0_T1000FS', 'CT15_DUAL_PWL_CB_D2_S0_T1500FS', 'CT15_DUAL_PWL_CB_D2_S0_T2000FS', 'CT15_DUAL_PWL_CB_D2_S0_T2500FS', 'CT15_DUAL_PWL_CB_D2_S0_T3000FS', 'CT15_DUAL_PWL_CB_D2_S0_T3500FS', 'CT15_DUAL_PWL_CB_D2_S0_T4000FS', 'CT15_DUAL_PWL_CB_D2_S0_T6000FS', 'CT15_DUAL_PWL_CB_D2_S0_T8000FS', 'CT15_DUAL_PWL_CB_D2_S0_T20000FS', 'CT15_DUAL_PWL_CB_D2_S1_T0000FS', 'CT15_DUAL_PWL_CB_D2_S1_T0500FS', 'CT15_DUAL_PWL_CB_D2_S1_T1000FS', 'CT15_DUAL_PWL_CB_D2_S1_T1500FS', 'CT15_DUAL_PWL_CB_D2_S1_T2000FS', 'CT15_DUAL_PWL_CB_D2_S1_T2500FS', 'CT15_DUAL_PWL_CB_D2_S1_T3000FS', 'CT15_DUAL_PWL_CB_D2_S1_T3500FS', 'CT15_DUAL_PWL_CB_D2_S1_T4000FS', 'CT15_DUAL_PWL_CB_D2_S1_T6000FS', 'CT15_DUAL_PWL_CB_D2_S1_T8000FS', 'CT15_DUAL_PWL_CB_D2_S1_T20000FS')
PINNED_CASES = {**dict.fromkeys(CT_CASES,'cb_t1_collision_v1'), A1_CASE:A1_SERIES, **dict.fromkeys(A2_CASES+A3_CASES+A4_CASES+A5_CASES+TS_CASES,A2_SERIES)}
LEGACY = 'M207_T200/20261222_161807_kUoj0h'
SEQUENCE = 'SEQ207_0_450_207_T200/20261222_194643_ulOzKZ'
RUN_KEY = r'[A-Za-z][A-Za-z0-9_]{0,79}/[0-9]{8}_[0-9]{6}_[a-zA-Z0-9]{6}'
DIGEST = r'[0-9a-f]{64}'

def parse_grant(data):
    if len(data)>24576:
        raise ValueError('oversize grant')
    g=json.loads(data.decode('utf-8-sig'))
    if (type(g) is not dict or set(g)!={'root','enabled','scope','series','pins','future_after_utc','exclude'}
        or g['enabled'] is not True or g['root']!=ROOT or g['scope']!=SCOPE or g['series']!=SERIES_NAME
        or type(g['pins']) is not dict or not {LEGACY,SEQUENCE}<=set(g['pins'])
        or not all(re.fullmatch(DIGEST,h) for h in g['pins'].values())
        or type(g['exclude']) is not list or not all(re.fullmatch(RUN_KEY,x) for x in g['exclude'])):
        raise ValueError('grant disabled or malformed')
    extra=set(g['pins'])-{LEGACY,SEQUENCE}
    cases={x.split('/')[0] for x in extra}
    if len(cases)!=len(extra) or not cases<=PINNED_CASES.keys() or any(not re.fullmatch(RUN_KEY,x) for x in extra):
        raise ValueError('only one exact pin per approved standalone case')
    if g['future_after_utc'] is not None:
        cutoff=datetime.fromisoformat(g['future_after_utc'])
        if cutoff.tzinfo!=timezone.utc or cutoff<datetime.fromisoformat('2026-12-22T11:57:32+00:00'):
            raise ValueError('invalid cutoff')
    return g

def policy_id(g):
    return hashlib.sha256(json.dumps(g,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def permits(g,item):
    exp=item['experiment']
    pinned_series=PINNED_CASES.get(item['case'])
    if (not re.fullmatch(RUN_KEY,exp) or exp!=item['case']+'/'+item['run_id'] or exp in g['exclude']
        or item['root']!=ROOT or item['source']!='remote_lab' or item['series']!=(pinned_series or SERIES_NAME)
        or item['mechanical']!='PASS' or not re.fullmatch(DIGEST,item['registration_sha256'])
        or not re.fullmatch(DIGEST,item['raw_sha256'])):
        return False
    if pinned_series:
        return (exp in g['pins'] and g['pins'][exp]==item['registration_sha256']
                and item['origin']=='server-local' and item['published'] is True
                and item['experiment_risk_level']=='NORMAL')
    if exp in g['pins']:
        return g['pins'][exp]==item['registration_sha256']
    cutoff=g['future_after_utc']
    return (cutoff is not None and item['origin']=='server-local' and item['published'] is True
            and item['experiment_risk_level']=='NORMAL'
            and datetime.fromisoformat(item['registered'])>datetime.fromisoformat(cutoff))
