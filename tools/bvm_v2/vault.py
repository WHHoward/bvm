"""Shared, descriptor-based file checks for private BVM evidence. Linux only."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import stat

BASE = Path(__file__).resolve().parents[3]
SERIES = 'test/exploration/bvm-sfq-cim/manual/bvm4x4_t1_d2ff_v1'
# The standalone reducer is an exact case, never a caller-supplied path.
A1 = 'A1_T1_REDUCER_11B'
A1_SERIES = 'test/exploration/bvm-sfq-cim/manual/t1_reducer_11b_v1'
A1_STATES = ('res_dff_a_state', 'res_dff_b_state', 'res_t1_state')

A2 = ('A2_DOT8_MAX1800','A2_DOT8_SEQ1107_990')
A3 = ('A3_S1_SEQ1107_990_1107','A3_S2_SEQ1107_990_1107','A3_S2_SEQ1800_0_1440_0')
A4 = ('A4_LONG9_S0_SEQ1026_990_1026',
      'A4_LONG9_S2_SEQ1026_990_1026',
      'A4_S3_SEQ1107_990_1107',
      'A4_MASK16_S2_SEQ218_268_526_455',
      'A4_LONG10_S2_SEQ1024_1200_0',
      'A4_ZERO_WEIGHT_S2_SEQ0_0')
A5 = ('A5_LONG9_COLLISION_PROBE','A5_LONG10_COLLISION_PROBE')
TS = ('TS01_LONG10_CARRY_DELAY4','TS02_LONG10_LOCAL_HIGH_FIRST',
      'TS03_LONG9_CARRY_DELAY4','TS04_LONG9_LOCAL_HIGH_FIRST',
      'TS05_LONG10_CARRY_DELAY2','TS06_LONG9_CARRY_DELAY2',
      'TS07_LONG10_CARRY_DELAY1','TS08_LONG9_CARRY_DELAY1')
CT = ('CT01_D1_S0', 'CT01_D1_S1', 'CT02_C1_S0', 'CT02_C1_S1', 'CT03_D2_S0_T20', 'CT03_D2_S1_T20', 'CT04_C2_S0_T20', 'CT04_C2_S1_T20', 'CT05_DC_S0_M20', 'CT05_DC_S0_Z00', 'CT05_DC_S0_P20', 'CT05_DC_S1_M20', 'CT05_DC_S1_Z00', 'CT05_DC_S1_P20')
CT_V1 = CT
CT06 = ('CT06_DC_S0_M08', 'CT06_DC_S0_M04', 'CT06_DC_S0_M02', 'CT06_DC_S0_M01', 'CT06_DC_S0_P01', 'CT06_DC_S0_P02', 'CT06_DC_S0_P04', 'CT06_DC_S0_P08', 'CT06_DC_S1_M08', 'CT06_DC_S1_M04', 'CT06_DC_S1_M02', 'CT06_DC_S1_M01', 'CT06_DC_S1_P01', 'CT06_DC_S1_P02', 'CT06_DC_S1_P04', 'CT06_DC_S1_P08')
CT07 = ('CT07_SHORT_S0_Z00', 'CT07_SHORT_S0_P02', 'CT07_SHORT_S0_P04', 'CT07_SHORT_S0_P08', 'CT07_SHORT_S1_Z00', 'CT07_SHORT_S1_P08')
CT08 = ('CT08_FINE_S0_M07', 'CT08_FINE_S0_M06', 'CT08_FINE_S0_M05', 'CT08_FINE_S0_M03', 'CT08_FINE_S0_P03', 'CT08_FINE_S0_P05', 'CT08_FINE_S0_P06', 'CT08_FINE_S0_P07', 'CT08_FINE_S1_M07', 'CT08_FINE_S1_M06', 'CT08_FINE_S1_M05', 'CT08_FINE_S1_M03', 'CT08_FINE_S1_P03', 'CT08_FINE_S1_P05', 'CT08_FINE_S1_P06', 'CT08_FINE_S1_P07')
CT_V5 = ('CT09_NOCB_JTL_D1_S0', 'CT09_NOCB_JTL_D1_S1', 'CT09_NOCB_JTL_C1_S0', 'CT09_NOCB_JTL_C1_S1', 'CT09_NOCB_JTL_DC_S0_Z00', 'CT09_NOCB_JTL_DC_S0_P04', 'CT09_NOCB_JTL_DC_S0_P06', 'CT09_NOCB_JTL_DC_S0_P20', 'CT09_NOCB_JTL_DC_S1_Z00', 'CT09_NOCB_JTL_DC_S1_P04', 'CT09_NOCB_JTL_DC_S1_P06', 'CT09_NOCB_JTL_DC_S1_P20', 'CT10_NOCB_DC_D1_S0', 'CT10_NOCB_DC_D1_S1', 'CT10_NOCB_DC_C1_S0', 'CT10_NOCB_DC_C1_S1', 'CT10_NOCB_DC_DC_S0_Z00', 'CT10_NOCB_DC_DC_S0_P04', 'CT10_NOCB_DC_DC_S0_P06', 'CT10_NOCB_DC_DC_S0_P20', 'CT10_NOCB_DC_DC_S1_Z00', 'CT10_NOCB_DC_DC_S1_P04', 'CT10_NOCB_DC_DC_S1_P06', 'CT10_NOCB_DC_DC_S1_P20', 'CT11_NOCB_SINGLE_JTL_D1_S0', 'CT11_NOCB_SINGLE_JTL_D1_S1', 'CT11_NOCB_SINGLE_JTL_D2_S0_T60', 'CT11_NOCB_SINGLE_JTL_D2_S1_T60', 'CT11_NOCB_SINGLE_JTL_D2_S0_T40', 'CT11_NOCB_SINGLE_JTL_D2_S1_T40', 'CT11_NOCB_SINGLE_JTL_D2_S0_T20', 'CT11_NOCB_SINGLE_JTL_D2_S1_T20', 'CT11_NOCB_SINGLE_JTL_D2_S0_T08', 'CT11_NOCB_SINGLE_JTL_D2_S1_T08', 'CT11_NOCB_SINGLE_JTL_D2_S0_T04', 'CT11_NOCB_SINGLE_JTL_D2_S1_T04')
CT_V6 = ('CT12_NOCB_SINGLE_PWL_JTL_D1_S0', 'CT12_NOCB_SINGLE_PWL_JTL_D1_S1', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T20', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T20', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T10', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T10', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T08', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T08', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T06', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T06', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S0_T04', 'CT12_NOCB_SINGLE_PWL_JTL_D2_S1_T04')
CT13 = ('CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T3500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T3500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T3000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T3000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T2500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T2500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T2000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T2000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T1500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T1500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T1000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T1000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T0500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T0500FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S0_T0000FS', 'CT13_NOCB_SINGLE_PWL_JTL_D2_S1_T0000FS')
CT14 = ('CT14_NOCB_SINGLE_PWL_JTL_D3_S0_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D3_S1_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D4_S0_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D4_S1_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D6_S0_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D6_S1_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D8_S0_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D8_S1_T06', 'CT14_NOCB_SINGLE_PWL_JTL_D3_S0_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D3_S1_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D4_S0_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D4_S1_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D6_S0_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D6_S1_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D8_S0_T04', 'CT14_NOCB_SINGLE_PWL_JTL_D8_S1_T04')
CT15 = ('CT15_DUAL_PWL_CB_D1_S0', 'CT15_DUAL_PWL_CB_D1_S1', 'CT15_DUAL_PWL_CB_C1_S0', 'CT15_DUAL_PWL_CB_C1_S1', 'CT15_DUAL_PWL_CB_D2_S0_T0000FS', 'CT15_DUAL_PWL_CB_D2_S0_T0500FS', 'CT15_DUAL_PWL_CB_D2_S0_T1000FS', 'CT15_DUAL_PWL_CB_D2_S0_T1500FS', 'CT15_DUAL_PWL_CB_D2_S0_T2000FS', 'CT15_DUAL_PWL_CB_D2_S0_T2500FS', 'CT15_DUAL_PWL_CB_D2_S0_T3000FS', 'CT15_DUAL_PWL_CB_D2_S0_T3500FS', 'CT15_DUAL_PWL_CB_D2_S0_T4000FS', 'CT15_DUAL_PWL_CB_D2_S0_T6000FS', 'CT15_DUAL_PWL_CB_D2_S0_T8000FS', 'CT15_DUAL_PWL_CB_D2_S0_T20000FS', 'CT15_DUAL_PWL_CB_D2_S1_T0000FS', 'CT15_DUAL_PWL_CB_D2_S1_T0500FS', 'CT15_DUAL_PWL_CB_D2_S1_T1000FS', 'CT15_DUAL_PWL_CB_D2_S1_T1500FS', 'CT15_DUAL_PWL_CB_D2_S1_T2000FS', 'CT15_DUAL_PWL_CB_D2_S1_T2500FS', 'CT15_DUAL_PWL_CB_D2_S1_T3000FS', 'CT15_DUAL_PWL_CB_D2_S1_T3500FS', 'CT15_DUAL_PWL_CB_D2_S1_T4000FS', 'CT15_DUAL_PWL_CB_D2_S1_T6000FS', 'CT15_DUAL_PWL_CB_D2_S1_T8000FS', 'CT15_DUAL_PWL_CB_D2_S1_T20000FS')
CT16 = ('CT16_DUAL_PWL_CB_NOSHIFT_D1_S0', 'CT16_DUAL_PWL_CB_NOSHIFT_D1_S1', 'CT16_DUAL_PWL_CB_NOSHIFT_C1_S0', 'CT16_DUAL_PWL_CB_NOSHIFT_C1_S1', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T0000FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T2000FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T2500FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T4000FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T6000FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S0_T20000FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T0000FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T2000FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T2500FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T4000FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T6000FS', 'CT16_DUAL_PWL_CB_NOSHIFT_D2_S1_T20000FS')
CT17 = ('CT17_DUAL_PWL_CB_MINIMAL_D1_S0', 'CT17_DUAL_PWL_CB_MINIMAL_D1_S1', 'CT17_DUAL_PWL_CB_MINIMAL_C1_S0', 'CT17_DUAL_PWL_CB_MINIMAL_C1_S1', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S0_T0000FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S0_T2000FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S0_T2500FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S0_T4000FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S0_T6000FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S0_T20000FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S1_T0000FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S1_T2000FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S1_T2500FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S1_T4000FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S1_T6000FS', 'CT17_DUAL_PWL_CB_MINIMAL_D2_S1_T20000FS')
CT18 = ('CT18_TRIPLE_PWL_CB_D1_S0', 'CT18_TRIPLE_PWL_CB_D1_S1', 'CT18_TRIPLE_PWL_CB_C1_S0', 'CT18_TRIPLE_PWL_CB_C1_S1', 'CT18_TRIPLE_PWL_CB_X1_S0', 'CT18_TRIPLE_PWL_CB_X1_S1', 'CT18_TRIPLE_PWL_CB_D2_S0_T0000FS', 'CT18_TRIPLE_PWL_CB_D2_S0_T2500FS', 'CT18_TRIPLE_PWL_CB_D2_S0_T4000FS', 'CT18_TRIPLE_PWL_CB_D2_S0_T4250FS', 'CT18_TRIPLE_PWL_CB_D2_S0_T6000FS', 'CT18_TRIPLE_PWL_CB_D2_S0_T20000FS', 'CT18_TRIPLE_PWL_CB_D2_S1_T0000FS', 'CT18_TRIPLE_PWL_CB_D2_S1_T2500FS', 'CT18_TRIPLE_PWL_CB_D2_S1_T4000FS', 'CT18_TRIPLE_PWL_CB_D2_S1_T4250FS', 'CT18_TRIPLE_PWL_CB_D2_S1_T6000FS', 'CT18_TRIPLE_PWL_CB_D2_S1_T20000FS', 'CT18_TRIPLE_PWL_CB_D3_S0_C0_X0FS', 'CT18_TRIPLE_PWL_CB_D3_S0_C0_X6000FS', 'CT18_TRIPLE_PWL_CB_D3_S0_C0_X20000FS', 'CT18_TRIPLE_PWL_CB_D3_S0_C4250_X8500FS', 'CT18_TRIPLE_PWL_CB_D3_S0_C6000_X12000FS', 'CT18_TRIPLE_PWL_CB_D3_S0_C20000_X40000FS', 'CT18_TRIPLE_PWL_CB_D3_S1_C0_X0FS', 'CT18_TRIPLE_PWL_CB_D3_S1_C0_X6000FS', 'CT18_TRIPLE_PWL_CB_D3_S1_C0_X20000FS', 'CT18_TRIPLE_PWL_CB_D3_S1_C4250_X8500FS', 'CT18_TRIPLE_PWL_CB_D3_S1_C6000_X12000FS', 'CT18_TRIPLE_PWL_CB_D3_S1_C20000_X40000FS')
CT += CT06 + CT07 + CT08 + CT_V5 + CT_V6 + CT13 + CT14 + CT15 + CT16 + CT17 + CT18
CT_SERIES = 'test/exploration/bvm-sfq-cim/manual/cb_t1_collision_v1'
A6 = ('A6_II1440_SYNC_1107_990_1107', 'A6_II1440_D50_1107_990_1107')
A6_STATES = A1_STATES + ('res_a_t1_state', 'res_a_d2ff_state', 'res_b_t1_state', 'res_b_d2ff_state')
DUAL = A2 + A3 + A4 + A5 + TS + A6
A2_SERIES = 'test/exploration/bvm-sfq-cim/manual/a2_dot8_v1'

def series_for(case):
    if case in CT:
        return CT_SERIES
    if case in DUAL:
        return A2_SERIES
    return A1_SERIES if case == A1 else SERIES

STORE = 'v2-store'
M207 = ('M207_T200', '20261222_161807_kUoj0h', 'plots_l0dm79b0')
CASE = r'[A-Za-z][A-Za-z0-9_]{0,79}'
RUN = r'[0-9]{8}_[0-9]{6}_[a-zA-Z0-9]{6}'
GROUP = r'plots_[A-Za-z0-9_-]{4,48}'
PAGE = r'res(?:_[A-Za-z0-9_]+)?\.html'
JS = 'plotly.min.js'
DF = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC
UID = os.getuid()

class Denied(Exception):
    pass

def need(ok, code='ACCESS_DENIED'):
    if not ok:
        raise Denied(code)

def valid(case, run, group=None):
    for value, rule in [(case, CASE), (run, RUN)] + ([(group, GROUP)] if group is not None else []):
        need(isinstance(value, str) and re.fullmatch(rule, value))

def pieces(s):
    need(type(s) is str and 0 < len(s) < 600)
    fields = s.split('/')
    need(len(fields) <= 24 and all(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.+-]{0,139}', f)
                                    and not f.endswith('.') for f in fields))
    return fields

def fingerprint(s):
    return hashlib.sha256(str((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)).encode()).hexdigest()[:24]

def encode(data):
    return json.dumps(data, ensure_ascii=False, separators=(',',':'), allow_nan=False).encode('utf-8')

def sha(data):
    return hashlib.sha256(data).hexdigest()

@contextmanager
def directory(root, names, create=False):
    # Never follow even a parent symlink. All paths below the private project must
    # be on the same device, owned by the invoking user and not group writable.
    need(root.is_absolute())
    fd = os.open('/', DF)
    try:
        for i,part in enumerate(root.parts[1:]):
            need(part not in ('.','..'))
            parent_dev = os.fstat(fd).st_dev
            nxt = os.open(part, DF, dir_fd=fd)
            os.close(fd)
            fd = nxt
            st = os.fstat(fd)
            # On this lab host /home is a separate, admin-managed mount (0755).
            # Permit transit here only. The next component must be our own home.
            traverse_home = (i==0 and part=='home' and st.st_dev!=parent_dev
                             and not st.st_mode & 0o022 and root.is_relative_to(Path.home()))
            need(st.st_uid in (0, UID) or traverse_home)
            if i==1 and root.parts[1]=='home':
                need(st.st_uid==UID and not st.st_mode & 0o022)
        base = os.fstat(fd)
        need(base.st_uid == UID and not base.st_mode & 0o022)
        for name in names:
            if create:
                try:
                    os.mkdir(name, 0o700, dir_fd=fd)
                except FileExistsError:
                    pass
            nxt = os.open(name, DF, dir_fd=fd)
            os.close(fd)
            fd = nxt
            st = os.fstat(fd)
            need(st.st_uid == UID and st.st_dev == base.st_dev and not st.st_mode & 0o022)
        yield fd
    finally:
        os.close(fd)

def regular(st, dev):
    need(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_uid == UID
         and st.st_dev == dev and not st.st_mode & 0o022)

@contextmanager
def opened(root, path, pin=None):
    *parents, leaf = pieces(path)
    with directory(root, parents) as d:
        dev = os.fstat(d).st_dev
        before = os.stat(leaf, dir_fd=d, follow_symlinks=False)
        regular(before, dev)
        fd = os.open(leaf, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_NOCTTY, dir_fd=d)
        with os.fdopen(fd, 'rb') as f:
            st = os.fstat(fd)
            regular(st, dev)
            v = fingerprint(st)
            need(v == fingerprint(before), 'FILE_CHANGED')
            if pin is not None:
                need(v == pin['version'] and st.st_size == pin['size'], 'FILE_CHANGED')
            yield f, st
            need(v == fingerprint(os.fstat(fd)) and
                 v == fingerprint(os.stat(leaf, dir_fd=d, follow_symlinks=False)), 'FILE_CHANGED')

def fetch(root, path, cap=1048576, pin=None):
    with opened(root, path, pin) as (f, st):
        need(st.st_size <= cap, 'SIZE_LIMIT')
        data = f.read(cap+1)
        need(len(data) == st.st_size, 'FILE_CHANGED')
        if pin is not None:
            need(sha(data) == pin['sha256'], 'FILE_CHANGED')
        return data

def digest(f):
    h=hashlib.sha256()
    for chunk in iter(lambda:f.read(1048576),b''):
        h.update(chunk)
    return h.hexdigest()

def identify(root, path):
    with opened(root, path) as (f, st):
        return dict(path=path, size=st.st_size, version=fingerprint(st),
                    sha256=digest(f))

def store_new(root, path, data):
    """Owner-only append. A partial write is never visible at the final name."""
    import secrets
    *dirs, leaf = pieces(path)
    need(dirs and dirs[0] == STORE)
    with directory(root, dirs, create=True) as d:
        tmp = '.tmp-' + secrets.token_hex(12)
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=d)
        try:
            with os.fdopen(fd, 'wb') as f:
                f.write(data)
                f.flush()
                os.fchmod(fd, 0o400)
                os.fsync(fd)
            os.link(tmp, leaf, src_dir_fd=d, dst_dir_fd=d, follow_symlinks=False)
        finally:
            os.unlink(tmp, dir_fd=d)
        os.fsync(d)
    need(fetch(root, path, len(data)) == data, 'READBACK_FAILED')

def record_path(case, rid):
    valid(case,rid)
    return f'{STORE}/registry/{case}/{rid}.json'

def record(root, case, rid, digest=None):
    body = fetch(root, record_path(case,rid))
    if digest is not None:
        need(sha(body) == digest, 'REGISTRATION_CHANGED')
    obj = json.loads(body)
    need(obj['case']==case and obj['run_id']==rid and obj['schema']==2)
    return obj, sha(body)
