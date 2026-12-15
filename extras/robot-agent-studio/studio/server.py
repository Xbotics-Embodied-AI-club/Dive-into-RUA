"""Local HTTP API and static studio. No external dependencies."""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from .workflow import Workflow, default_graph, agent_graph, validate_graph, TYPES, LABELS
from .agent import ChatModel
from .sim import PlanarSim
from .agent import SkillExecutor
from uuid import uuid4

WEB=Path(__file__).resolve().parents[1]/'web'
LOCK=threading.RLock(); sessions={}; skill_sessions={}

def new_workflow(body):
    if not isinstance(body,dict): raise ValueError('Expected JSON object')
    use_llm=body.get('llm',False)
    if type(use_llm) is not bool: raise ValueError('llm must be boolean')
    return Workflow(body.get('graph'),body.get('seed',0),body.get('slip',False),model=ChatModel() if use_llm else None)

class Handler(BaseHTTPRequestHandler):
    def send_json(self,obj,status=200):
        data=json.dumps(obj,ensure_ascii=False).encode(); self.send_response(status); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        if self.path=='/api/templates': return self.send_json({'workflow':default_graph(),'agent':agent_graph(),'types':TYPES,'labels':LABELS})
        if self.path in ('/','/index.html'):
            data=(WEB/'index.html').read_bytes(); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(data))); self.end_headers(); return self.wfile.write(data)
        self.send_json({'error':'Not found'},404)
    def do_POST(self):
        try:
            if self.headers.get_content_type()!='application/json': raise ValueError('Content-Type must be application/json')
            size=int(self.headers.get('Content-Length','0'))
            if not 0<=size<=200000: raise ValueError('Request too large')
            b=json.loads(self.rfile.read(size) or b'{}')
            if not isinstance(b,dict): raise ValueError('Expected JSON object')
            if self.path=='/api/run': return self.send_json(new_workflow(b).run())
            if self.path=='/api/validate': validate_graph(b.get('graph')); return self.send_json({'valid':True})
            with LOCK:
                if self.path=='/api/session':
                    w=new_workflow(b); i=uuid4().hex
                    if len(sessions)>=32: sessions.pop(next(iter(sessions)))
                    sessions[i]=w; return self.send_json({'session':i,**w.snapshot()})
                if self.path=='/api/step':
                    if b.get('session') not in sessions: raise ValueError('Unknown session')
                    return self.send_json(sessions[b['session']].step())
                if self.path=='/api/robot/reset':
                    seed=b.get('seed',0); slip=b.get('slip',False)
                    if type(seed) is not int or type(slip) is not bool: raise ValueError('Invalid seed/slip')
                    i=uuid4().hex; env=PlanarSim(seed,slip)
                    if len(skill_sessions)>=32: skill_sessions.pop(next(iter(skill_sessions)))
                    skill_sessions[i]=env; return self.send_json({'session':i,'state':env.observe()})
                if self.path=='/api/robot/skill':
                    if b.get('session') not in skill_sessions: raise ValueError('Unknown robot session')
                    env=skill_sessions[b['session']]; return self.send_json(SkillExecutor(env).execute(b.get('action')))
            self.send_json({'error':'Not found'},404)
        except (ValueError,KeyError,TypeError) as e: self.send_json({'error':str(e) if isinstance(e,ValueError) else 'Invalid request or missing configuration'},400)
        except Exception: self.send_json({'error':'Execution failed'},500)

def main():
    import argparse
    p=argparse.ArgumentParser(); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=8765); a=p.parse_args()
    print(f'Robot Agent Studio: http://{a.host}:{a.port}',flush=True)
    ThreadingHTTPServer((a.host,a.port),Handler).serve_forever()
if __name__=='__main__': main()
