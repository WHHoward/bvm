"""One on-demand read-only viewer. Operates only for the lifetime of this SSH stdin."""
import hashlib
import html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import sys
import threading
import time
sys.path.insert(0, str(Path(__file__).resolve().parent))
from vault import BASE, STORE, PAGE, JS, valid, need, fetch, sha, Denied

MAX = 96*1024*1024
IDLE = 3600

class Display:
    def __init__(self,base,req):
        need(set(req)=={'case','run','group','port','local'})
        c,rid,g=req['case'],req['run'],req['group']
        valid(c,rid,g)
        if g is None:
            from vault import record
            g=record(base,c,rid)[0]['group']
            valid(c,rid,g)
        self.group=g
        for p in (req['local'],req['port']):
            need(type(p) is int and 1024 <= p < 65536)
        self.base=base
        self.folder=f'{STORE}/plots/{c}/{rid}/{g}'
        obj=json.loads(fetch(base,f'{STORE}/publications/{c}/{rid}/{g}.json',131072))
        need((obj['case'],obj['run_id'],obj['group'])==(c,rid,g))
        self.allowed=obj['files']
        pages=obj['windows_ps']
        need(0<len(pages)<=32 and set(self.allowed)==set(pages)|{JS})
        need(all(re.fullmatch(PAGE,k) for k in pages))
        self.url=f'/{secrets.token_urlsafe(32)}/{c}/{rid}/{g}/'
        self.host='127.0.0.1:'+str(req['local'])
        self.last=time.monotonic()
        self.permit=threading.BoundedSemaphore(3)
        self.page_names=list(pages)
        links=''.join(f'<li><a href="{n}">{n}</a> · {html.escape(str(w))} ps</li>' for n,w in pages.items())
        self.index=(f'<!doctype html><meta charset="utf-8"><title>{c} · {rid}</title>'
                    f'<h2>{c}</h2><code>{rid} / {g}</code><ul>{links}</ul>'
                    f'<p>Source SHA-256 <code>{html.escape(obj["raw_sha256"])}</code></p>').encode()
    def read(self,path):
        # No URL decoding or filesystem lookup from unchecked request text.
        need(path.startswith(self.url))
        key=path[len(self.url):]
        if not key:
            return self.index,'text/html; charset=utf-8'
        need(key in self.allowed and (key==JS or re.fullmatch(PAGE,key)))
        pin=self.allowed[key]
        body=fetch(self.base,self.folder+'/'+key,MAX)
        need(len(body)==pin['size'] and sha(body)==pin['sha256'])
        return body, 'application/javascript' if key==JS else 'text/html; charset=utf-8'

class Handler(BaseHTTPRequestHandler):
    server_version='BVM'
    sys_version=''
    def setup(self):
        super().setup()
        self.connection.settimeout(15)
    def log_message(self,*args):
        pass
    def do_HEAD(self):
        self.serve(False)
    def do_GET(self):
        self.serve(True)
    def serve(self,send):
        d=self.server.display
        if not d.permit.acquire(blocking=False):
            self.send_error(503)
            return
        try:
            try:
                need(self.headers.get_all('Host')==[d.host])
                need(self.headers.get('Sec-Fetch-Site','none') in ('none','same-origin'))
                need(self.headers.get('Origin') in (None,'http://'+d.host))
                need(self.requestline.split()[1]==self.path)
                body,mime=d.read(self.path)
            except (ValueError,KeyError,OSError,Denied):
                self.send_error(404)
                return
            d.last=time.monotonic()
            self.send_response(200)
            self.send_header('Content-Type',mime)
            self.send_header('Content-Length',str(len(body)))
            self.send_header('Cache-Control','no-store, private')
            self.send_header('Referrer-Policy','no-referrer')
            self.send_header('Cross-Origin-Resource-Policy','same-origin')
            self.send_header('X-Content-Type-Options','nosniff')
            self.send_header('X-Frame-Options','DENY')
            self.send_header('Content-Security-Policy',
                "default-src 'none'; script-src 'self' 'unsafe-inline'; style-src 'unsafe-inline'; "
                "img-src data: blob:; font-src data:; connect-src 'none'; object-src 'none'; base-uri 'none'; "
                "frame-ancestors 'none'; form-action 'none'; worker-src blob:")
            self.end_headers()
            if send:
                self.wfile.write(body)
        finally:
            d.permit.release()

class Local(ThreadingHTTPServer):
    daemon_threads=True
    allow_reuse_address=False
    def handle_error(self,*args):
        pass

def main():
    import select
    request=os.read(0,2049)
    need(0<len(request)<=2048)
    if not request.endswith(b'\n'):
        while len(request)<=2048 and not request.endswith(b'\n'):
            part=os.read(0,2049-len(request))
            need(part)
            request+=part
    need(len(request)<=2048)
    req=json.loads(request)
    d=Display(BASE,req)
    with Local(('127.0.0.1',req['port']),Handler) as http:
        http.display=d
        print(json.dumps(dict(url=d.url,pages=d.page_names,group=d.group)),flush=True)
        http.timeout=1
        while time.monotonic()-d.last < IDLE:
            ready,_,_=select.select([0,http],[],[],1)
            if 0 in ready:  # EOF or any stop input from the controlling process
                return
            if http in ready:
                http.handle_request()

if __name__=='__main__':
    try:
        main()
    except Exception:
        print('Viewer refused: check the published case, run, plot group and loopback port.',file=sys.stderr)
        sys.exit(2)
