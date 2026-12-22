"""Local interactive viewer. A fixed SSH command, bounded JSON stdin, no writes to the browser's download folder."""
import argparse
import http.client
import json
import os
from pathlib import Path
import queue
import re
import secrets
import socket
import subprocess
import sys
import threading
import time
import webbrowser

PROJECT='projects/bvm-8380c30b'
COMMAND='cd '+PROJECT+' && exec ./python/bin/python3 -I -B active/tools/bvm_v2/serve.py'
DEFAULT=('M207_T200','20261222_161807_kUoj0h','plots_l0dm79b0')

def ssh():
    return str(Path(os.environ['SYSTEMROOT'])/'System32/OpenSSH/ssh.exe') if os.name=='nt' else 'ssh'

def local_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        return s.getsockname()[1]

def close(proc):
    try:
        proc.stdin.close()
    except OSError:
        pass
    try:
        proc.wait(timeout=4)
    except subprocess.TimeoutExpired:
        proc.terminate()
        proc.wait(timeout=5)

def open_session(c,rid,group,page):
    values=[(c,r'[A-Za-z][A-Za-z0-9_]{0,79}'),(rid,r'[0-9]{8}_[0-9]{6}_[a-zA-Z0-9]{6}'),
            (group,r'plots_[A-Za-z0-9_-]{4,48}'),(page,r'(res(?:_[A-Za-z0-9_]+)?\.html)?')]
    if not all(re.fullmatch(p,v) for v,p in values):
        raise ValueError('Invalid case, run ID, plot group or page')
    config=subprocess.run([ssh(),'-G','wenhao'],capture_output=True,timeout=6,check=True).stdout
    if re.search(rb'(?im)^(localforward|remoteforward|dynamicforward|remotecommand)\s',config):
        raise RuntimeError('Unexpected forwarding or remote command in SSH alias. Use an isolated alias before viewing.')
    local=local_port()
    remote=secrets.randbelow(28000)+32768
    opts=['BatchMode=yes','StrictHostKeyChecking=yes','ForwardAgent=no','ForwardX11=no',
          'ConnectTimeout=10','ServerAliveInterval=15','ServerAliveCountMax=2',
          'ExitOnForwardFailure=yes','ControlMaster=no','ControlPath=none','PermitLocalCommand=no','ProxyCommand=none','UpdateHostKeys=no']
    args=[ssh(),'-T','-L',f'127.0.0.1:{local}:127.0.0.1:{remote}']
    for o in opts:args+=['-o',o]
    proc=subprocess.Popen([*args,'wenhao',COMMAND],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    try:
        proc.stdin.write(json.dumps(dict(case=c,run=rid,group=group,port=remote,local=local)).encode()+b'\n')
        proc.stdin.flush()
        q=queue.Queue()
        threading.Thread(target=lambda:q.put(proc.stdout.readline(4096)),daemon=True).start()
        try:
            msg=json.loads(q.get(timeout=20))
        except (queue.Empty,ValueError):
            raise RuntimeError('No SSH viewer response. Check VPN, SSH, run ID and publication.') from None
        prefix=msg['url']
        if not re.fullmatch(r'/[a-zA-Z0-9_-]{43}/'+re.escape(c+'/'+rid+'/'+group+'/'),prefix):
            raise RuntimeError('Unexpected viewer response')
        if page and page not in msg['pages']:
            raise ValueError('This page is not published')
        conn=http.client.HTTPConnection('127.0.0.1',local,timeout=8)
        try:
            conn.request('HEAD',prefix)
            if conn.getresponse().status!=200:
                raise RuntimeError('Forward did not reach the registered view')
        finally:
            conn.close()
        return proc,f'http://127.0.0.1:{local}'+prefix+page
    except BaseException:
        close(proc)
        raise

def main():
    p=argparse.ArgumentParser()
    p.add_argument('case')
    p.add_argument('run_id')
    p.add_argument('--plots')
    p.add_argument('--page',default='')
    p.add_argument('--no-browser',action='store_true')
    a=p.parse_args()
    group=a.plots
    if not group:
        if (a.case,a.run_id)==DEFAULT[:2]:
            group=DEFAULT[2]
        else:
            p.error('Supply --plots plots_ID from the publication receipt for a new case.')
    proc,url=open_session(a.case,a.run_id,group,a.page)
    try:
        print(url,flush=True)
        if not a.no_browser:
            if os.name=='nt':os.startfile(url)
            else:webbrowser.open(url)
        print('Private one-session URL. Do not share. Press Enter or Ctrl+C to close. Idle timeout: 60 minutes.',flush=True)
        stop=threading.Event()
        def read_stop():
            try:sys.stdin.readline()
            finally:stop.set()
        threading.Thread(target=read_stop,daemon=True).start()
        while not stop.wait(.35):
            if proc.poll() is not None:
                print('SSH ended or idle timeout reached. Relaunch to view again.',file=sys.stderr)
                return proc.returncode
    finally:
        close(proc)
    return 0

if __name__=='__main__':
    try:sys.exit(main())
    except KeyboardInterrupt:pass
    except (ValueError,OSError,RuntimeError,KeyError) as e:
        print(str(e), file=sys.stderr)
        sys.exit(2)
