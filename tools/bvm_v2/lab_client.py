"""Windows stdio adapter for owner-approved BVM publications. No request fields become SSH arguments."""
import json
import os
from pathlib import Path
import re
import subprocess

import lab_policy as policy
ROOT=policy.ROOT
EXP='M207_T200/20261222_161807_kUoj0h'
OPS=('list_experiments','get_experiment_files','get_experiment_config','get_experiment_result',
     'get_experiment_logs','get_waveform_info','read_waveform')
GRANT=Path(__file__).with_name('lab_grant.json')
ERRORS={'ROOT_DISABLED','REGISTRATION_CHANGED','EVIDENCE_UNAVAILABLE','FILE_CHANGED','ACCESS_DENIED',
        'RUN_NOT_AUTHORIZED','FILE_NOT_AUTHORIZED','OUT_OF_RANGE','HEADER_MISMATCH','INVALID_SIGNALS',
        'SIGNAL_NOT_FOUND','AMBIGUOUS_SIGNAL','DUPLICATE_SIGNAL','RAW_ONLY','INVALID_NUMBER','INVALID_ARGUMENT',
        'INVALID_RANGE','INVALID_CURSOR','STALE_VERSION','SIZE_LIMIT','INVALID_CSV'}
# Must be independent of tool input, aliases other than wenhao and the user's shell.
COMMAND='cd projects/bvm-8380c30b && exec ./python/bin/python3 -I -B v2-store/bridge/reader.py'
def active():
    try:
        return policy.parse_grant(GRANT.read_bytes())
    except (OSError,ValueError,TypeError,KeyError,AttributeError):
        return None

def roots():
    g=active()
    if not g:return []
    pinned=sorted({policy.PINNED_CASES[x.split('/')[0]] for x in g['pins'] if x.split('/')[0] in policy.PINNED_CASES})
    return [dict(root=ROOT,source='remote_lab',operations=list(OPS),scope=g['scope'],series=g['series'],pinned_only_series=pinned,
        purpose='Use list_experiments for approved runs, then get_experiment_files for exact paths. Native seconds, raw mode, filtered logs. No WSL fallback.')]

def error(kind):
    return dict(error=kind,source='remote_lab',root=ROOT,fallback=False)

def invoke(name,a):
    pin=active()
    if not pin:return error('ROOT_DISABLED')
    if name not in OPS or a.get('root')!=ROOT:return error('ACCESS_DENIED')
    data=json.dumps([name,a,policy.policy_id(pin)],ensure_ascii=False,allow_nan=False).encode()
    if len(data)>16384:return error('SIZE_LIMIT')
    args=[str(Path(os.environ['SYSTEMROOT'])/'System32/OpenSSH/ssh.exe'),'-T',
        '-oBatchMode=yes','-oStrictHostKeyChecking=yes','-oUpdateHostKeys=no','-oClearAllForwardings=yes',
        '-oForwardAgent=no','-oForwardX11=no','-oPermitLocalCommand=no','-oControlMaster=no','-oControlPath=none',
        '-oProxyCommand=none','-oConnectTimeout=5','-oConnectionAttempts=1','wenhao',COMMAND]
    try:
        p=subprocess.run(args,input=data,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,
                         timeout=15,creationflags=subprocess.CREATE_NO_WINDOW,check=True)
    except subprocess.TimeoutExpired:
        return error('REMOTE_TIMEOUT')
    except (OSError,subprocess.CalledProcessError):
        return error('REMOTE_UNAVAILABLE')
    if len(p.stdout)>22000:return error('SIZE_LIMIT')
    try:
        body=json.loads(p.stdout)
        if 'error' in body:
            return error(body['error'] if body['error'] in ERRORS else 'REMOTE_INVALID')
        if body['source']!='remote_lab' or body['root']!=ROOT:return error('REMOTE_INVALID')
        for item in (body['items'] if name=='list_experiments' else [body]):
            if not policy.permits(pin,item):return error('REGISTRATION_CHANGED')
            if name.startswith('get_experiment_') and item['experiment']!=a.get('experiment'):
                return error('REGISTRATION_CHANGED')
            if name in ('get_waveform_info','read_waveform'):
                if item['path']!=a.get('path') or not item['path'].startswith(item['experiment']+'/'):
                    return error('REGISTRATION_CHANGED')
            if 'file' in a and item.get('file')!=a['file']:return error('REGISTRATION_CHANGED')
        if pin!=active():return error('ROOT_DISABLED')
        return body
    except (KeyError,ValueError,TypeError,AttributeError):
        return error('REMOTE_INVALID')
