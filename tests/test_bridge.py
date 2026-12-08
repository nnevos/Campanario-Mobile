import importlib.util, json, threading, unittest, urllib.request, urllib.error
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
spec=importlib.util.spec_from_file_location('bridge',Path(__file__).resolve().parents[1]/'server-bridge/server.py')
bridge=importlib.util.module_from_spec(spec);spec.loader.exec_module(bridge)
TOKEN='a'*32
class Mock(BaseHTTPRequestHandler):
    received=None
    def log_message(self,*args): pass
    def out(self,body):
        data=json.dumps(body).encode();self.send_response(200);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    def do_GET(self): self.out({'models':[{'name':'gpt-oss:20b'}]})
    def do_POST(self):
        Mock.received=json.loads(self.rfile.read(int(self.headers['Content-Length'])));self.out({'message':{'content':'Ola, teste!'}})
class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mock=ThreadingHTTPServer(('127.0.0.1',0),Mock);threading.Thread(target=cls.mock.serve_forever,daemon=True).start()
        cls.s=bridge.Bridge(('127.0.0.1',0),TOKEN,'gpt-oss:20b',f'http://127.0.0.1:{cls.mock.server_port}');threading.Thread(target=cls.s.serve_forever,daemon=True).start()
        cls.url=f'http://127.0.0.1:{cls.s.server_port}'
    @classmethod
    def tearDownClass(cls):
        for s in (cls.s,cls.mock):s.shutdown();s.server_close()
    def req(self,path,body=None,token=TOKEN):
        req=urllib.request.Request(self.url+path,data=None if body is None else json.dumps(body).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json'})
        try: r=urllib.request.urlopen(req,timeout=3)
        except urllib.error.HTTPError as e:r=e
        with r:return r.status,r.read(),r.headers
    def test_assets(self):
        for path in ('/','/style.css','/app.js'):
            code,data,h=self.req(path,token='');self.assertEqual(code,200);self.assertTrue(data);self.assertIn('Content-Security-Policy',h)
    def test_auth(self): self.assertEqual(self.req('/api/v1/health',token='wrong')[0],401)
    def test_health(self):
        code,data,_=self.req('/api/v1/health');self.assertEqual(code,200);self.assertTrue(json.loads(data)['model_available'])
    def test_chat(self):
        code,data,_=self.req('/api/v1/chat',{'persona':'Todd','messages':[{'role':'user','content':'Oi'}]});self.assertEqual(code,200);self.assertEqual(json.loads(data)['reply'],'Ola, teste!');self.assertIn('Todd',Mock.received['messages'][0]['content']);self.assertEqual(Mock.received['stream'],False)
    def test_chat_auth(self): self.assertEqual(self.req('/api/v1/chat',{'persona':'Todd'},token='')[0],401)
    def test_bad_role(self): self.assertEqual(self.req('/api/v1/chat',{'persona':'Morgana','messages':[{'role':'system','content':'x'}]})[0],400)
    def test_bad_persona(self): self.assertEqual(self.req('/api/v1/chat',{'persona':'Outro','messages':[{'role':'user','content':'x'}]})[0],400)
    def test_busy(self):
        self.s.gate.acquire()
        try:self.assertEqual(self.req('/api/v1/chat',{'persona':'Todd','messages':[{'role':'user','content':'Oi'}]})[0],429)
        finally:self.s.gate.release()
    def test_large(self):self.assertEqual(self.req('/api/v1/chat',{'persona':'Todd','messages':[{'role':'user','content':'x'*9000}]})[0],400)
    def test_unknown(self):self.assertEqual(self.req('/api/v1/exec')[0],404)
    def test_no_ollama(self):
        old=self.s.ollama;self.s.ollama='http://127.0.0.1:1'
        try:
            code,data,_=self.req('/api/v1/health');self.assertEqual(code,200);self.assertFalse(json.loads(data)['ollama']);self.assertEqual(self.req('/api/v1/chat',{'persona':'Todd','messages':[{'role':'user','content':'Oi'}]})[0],502)
        finally:self.s.ollama=old
if __name__=='__main__':unittest.main()
