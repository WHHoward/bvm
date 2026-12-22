"""Windows stdio adapter for one approved grant. No request fields become SSH arguments."""
import json
import os
from pathlib import Path
import re
import subprocess

ROOT='lab.bvm.runs'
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
        d=json.loads(GRANT.read_text(encoding='utf-8-sig'))
        if (d.get('enabled') is True and d.get('scope')=='m207-r1' and d.get('root')==ROOT
            and d.get('experiment')==EXP and re.fullmatch('[a-f0-9]{64}',d['sha256'])):
            return d['sha256']
    except (OSError,ValueError,TypeError,KeyError,AttributeError):
        pass
    return None

def roots():
    if not active():return []
    return [dict(root=ROOT,source='remote_lab',operations=list(OPS),experiment=EXP,
        purpose='Approved server replay only. Call get_experiment_files with experiment, then use its exact path for waveforms. Native seconds, raw mode. No WSL fallback.')]

def error(kind):
    return dict(error=kind,source='remote_lab',root=ROOT,fallback=False)

def invoke(name,a):
    pin=active()
    if not pin:return error('ROOT_DISABLED')
    if name not in OPS or a.get('root')!=ROOT:return error('ACCESS_DENIED')
    data=json.dumps([name,a],ensure_ascii=False,allow_nan=False).encode()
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
            if item['registration_sha256']!=pin or item['experiment']!=EXP:return error('REGISTRATION_CHANGED')
        if pin!=active():return error('ROOT_DISABLED')
        return body
    except (KeyError,ValueError,TypeError,AttributeError):
        return error('REMOTE_INVALID')
