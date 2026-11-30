from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlsplit
from http.cookies import SimpleCookie
from pathlib import Path
import json, secrets, logging, webbrowser
from datetime import datetime
from services.system import System
from utils.storage import Store, ROOT

system = System(Store(ROOT/'data/records.json'))
sessions = {}
SOURCES = ('main.py','models/entities.py','services/system.py','utils/storage.py','utils/validation.py','web_server.py','web/index.html','web/app.js','web/style.css','tests/test_system.py')

def public(record):
    return {k:v for k,v in record.items() if k != 'password_hash'}

class Handler(BaseHTTPRequestHandler):
    def send(self, data, status=200, mime='application/json', cookie=None):
        body = json.dumps(data).encode() if mime=='application/json' else data
        self.send_response(status); self.send_header('Content-Type',mime); self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        if cookie: self.send_header('Set-Cookie',cookie)
        self.end_headers(); self.wfile.write(body)
    def token(self):
        c=SimpleCookie(self.headers.get('Cookie','')); return c['session'].value if 'session' in c else ''
    def actor(self):
        a=sessions.get(self.token())
        if a and a.menu()!='Admin' and a.username not in system.db['employees']: return None
        return a
    def do_GET(self):
        path=urlsplit(self.path).path
        static={'/':('index.html','text/html'),'/app.js':('app.js','text/javascript'),'/style.css':('style.css','text/css')}
        if path in static:
            f,m=static[path]; return self.send((ROOT/'web'/f).read_bytes(),mime=m)
        if path=='/api/learn': return self.send({f:(ROOT/f).read_text(encoding='utf-8') for f in SOURCES})
        if path=='/api/state':
            a=self.actor(); result={'setup':system.db['admin'] is None,'role':a.menu() if a else None}
            if a:
                admin=a.menu()=='Admin'; tasks=system.tasks(None if admin else a.username)
                result.update(name=a.name, tasks=tasks, overdue=[t['id'] for t in system.overdue(tasks)], employees=[public(e) for e in system.search()] if admin else [public(system.employee(a.username))], reports=system.reports() if admin else [system.report(a.username)], waiting=list(system.waiting()) if admin else [], latest=system.latest_change() if admin else None)
            return self.send(result)
        self.send({'error':'Not found'},404)
    def do_POST(self):
        try:
            if self.headers.get('Origin') not in (None,'http://127.0.0.1:8000','http://localhost:8000'): raise PermissionError('Invalid origin')
            if self.headers.get_content_type()!='application/json': raise ValueError('JSON required')
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=65536: raise ValueError('Invalid request size')
            d=json.loads(self.rfile.read(n)); op=d['op']; a=self.actor(); result='Saved'
            if op=='setup': system.setup(d['password'])
            elif op=='login':
                a=system.login(d['username'],d['password'],admin=d['role']=='Admin'); sessions.pop(self.token(),None); token=secrets.token_urlsafe(32); sessions[token]=a
                return self.send({'message':'Welcome '+a.name},cookie=f'session={token}; HttpOnly; SameSite=Strict; Path=/')
            elif op=='logout':
                sessions.pop(self.token(),None); return self.send({'message':'Logged out'},cookie='session=; Max-Age=0; Path=/; HttpOnly; SameSite=Strict')
            else:
                if not a: raise PermissionError('Login required')
                if op=='status': system.update_status(a,d['id'],d['status'])
                else:
                    if a.menu()!='Admin': raise PermissionError('Admin only')
                    if op=='register': result='Created '+system.register(a,d['name'],d['email'],d['department'],d['password'])
                    elif op=='edit': system.update_employee(a,d['id'],name=d['name'],email=d['email'],department=d['department'])
                    elif op=='delete': system.delete_employee(a,d['id'])
                    elif op=='create': result='Created '+system.create_task(a,d['title'],d['deadline'],d['priority'])
                    elif op=='assign': system.assign(a,d['id'],d['employee'])
                    elif op=='report':
                        with (ROOT/'reports/employee_reports.txt').open('a',encoding='utf-8') as f: f.write('\nReport '+datetime.now().isoformat()+'\n'+json.dumps(system.reports(),indent=2)+'\n')
                        result='Report saved in reports/employee_reports.txt'
                    else: raise ValueError('Unknown operation')
            self.send({'message':result})
        except (ValueError,KeyError,TypeError,PermissionError,OSError) as e:
            logging.warning('Web operation failed: %s',type(e).__name__); self.send({'error':str(e)},400)

if __name__=='__main__':
    server=HTTPServer(('127.0.0.1',8000),Handler)
    print('Open http://127.0.0.1:8000 — Ctrl+C to stop')
    webbrowser.open('http://127.0.0.1:8000')
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
