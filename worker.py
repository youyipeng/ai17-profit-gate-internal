import argparse
import json
import signal
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from engine import Gate, Transient, ProcessLock, Worker
from validation import validator


def health_server(worker,port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in ('/health','/ready'):
                self.send_response(404); self.end_headers(); return
            info=dict(worker.health)
            healthy=info['status'] in ('READY','RUNNING')
            self.send_response(200 if self.path=='/health' or healthy else 503)
            self.send_header('Content-Type','application/json'); self.end_headers()
            self.wfile.write(json.dumps(info).encode())
        def log_message(self,*args): pass
    server=ThreadingHTTPServer(('127.0.0.1',port),Handler)
    threading.Thread(target=server.serve_forever,daemon=True).start()
    return server


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--config',required=True)
    parser.add_argument('--status',action='store_true')
    parser.add_argument('--resume',action='store_true')
    parser.add_argument('--maximum',type=int)
    parser.add_argument('--no-integrations',action='store_true',
                        help='Serve the execution checkpoint without flushing outbound integration queues')
    args=parser.parse_args()
    config=json.loads(Path(args.config).read_text(encoding='utf-8-sig'))
    root=Path(__file__).resolve().parent
    runtime=Path(config.get('runtime_directory',str(root/'.runtime')))
    worker=Worker(config,runtime,root)
    worker.validator=validator(root,worker.store)
    if args.status:
        _,cp=worker.store.load(); print(json.dumps(cp,indent=2)); return
    try:
        with ProcessLock(runtime/'worker.lock'):
            server=health_server(worker,config.get('health_port',18117))
            signal.signal(signal.SIGINT,lambda *a:worker.model.stop.set())
            sync_stop=threading.Event()
            def sync():
                while not sync_stop.is_set():
                    try: worker.integrations()
                    except (Gate,Transient): worker.health['reporting_snapshot']='pending'
                    sync_stop.wait(60)
            if not args.maximum and not args.no_integrations:
                threading.Thread(target=sync,daemon=True).start()
            try:
                result=worker.run(args.resume,args.maximum)
                print(json.dumps(result))
                next_observation=0
                while not args.maximum and not worker.model.stop.is_set() and not (runtime/'STOP').exists():
                    if worker.health.get('phase')=='POST_RELEASE_OBSERVATION' and time.monotonic()>=next_observation:
                        try:
                            from release_monitor import observe
                            observe(worker)
                        except (Gate,Transient,OSError,ValueError):
                            worker.health['observation_transport']='retry_pending'
                        next_observation=time.monotonic()+900
                    marker=runtime/'RESUME'
                    if marker.exists():
                        marker.unlink(); result=worker.run(resume=True)
                        print(json.dumps(result))
                    worker.model.stop.wait(5)
            finally: sync_stop.set(); server.shutdown()
    except Gate as e:
        print(json.dumps({'status':'BLOCKED','blocker':e.code}))


if __name__=='__main__': main()
