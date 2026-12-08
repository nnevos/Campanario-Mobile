"""Campanario Mobile bridge. Python 3.10+, no third-party packages."""
import argparse, hmac, json, os, secrets, threading, urllib.request, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / 'android/app/src/main/assets'
MAX_BODY = 128 * 1024
PERSONAS = {'Morgana': 'Voce e Morgana, companheira digital do Campanario. Converse naturalmente em portugues brasileiro, com curiosidade, cordialidade e personalidade. Nao finja ter memorias, sensores ou ferramentas que nao recebeu.', 'Todd': 'Voce e Todd, companheiro digital do Campanario. Converse naturalmente em portugues brasileiro, com humor leve e objetividade. Nao finja ter memorias, sensores ou ferramentas que nao recebeu.'}
class Bridge(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, addr, token, model, ollama='http://127.0.0.1:11434'):
        super().__init__(addr, Handler); self.token=token; self.model=model; self.ollama=ollama.rstrip('/'); self.gate=threading.BoundedSemaphore(1)
    def ollama_request(self, path, data=None):
        req=urllib.request.Request(self.ollama+path, data=None if data is None else json.dumps(data).encode(), headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req, timeout=180 if data else 5) as response:
            return json.load(response)
class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print('[bridge]', self.command, self.path.split('?')[0], flush=True)
    def send(self, code, body, kind='application/json; charset=utf-8'):
        if not isinstance(body, bytes): body=json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(body))); self.send_header('Cache-Control','no-store'); self.send_header('X-Content-Type-Options','nosniff'); self.send_header('Referrer-Policy','no-referrer'); self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' https://tile.openstreetmap.org data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"); self.end_headers(); self.wfile.write(body)
    def authorized(self):
        auth=self.headers.get('Authorization',''); expected='Bearer '+self.server.token
        if not hmac.compare_digest(auth.encode(),expected.encode()): self.send(401,{'error':'Token invalido.'}); return False
        return True
    def do_GET(self):
        files={'/':('index.html','text/html; charset=utf-8'),'/app.js':('app.js','application/javascript; charset=utf-8'),'/style.css':('style.css','text/css; charset=utf-8')}
        if self.path in files:
            name,kind=files[self.path]; self.send(200,(ASSETS/name).read_bytes(),kind); return
        if self.path != '/api/v1/health': self.send(404,{'error':'Rota inexistente.'}); return
        if not self.authorized(): return
        try:
            data=self.server.ollama_request('/api/tags'); models=[m.get('name') for m in data.get('models',[])]; self.send(200,{'bridge':'0.1.0','model':self.server.model,'ollama':True,'model_available':self.server.model in models})
        except (OSError,ValueError): self.send(200,{'bridge':'0.1.0','model':self.server.model,'ollama':False,'model_available':False})
    def do_POST(self):
        if self.path != '/api/v1/chat': self.send(404,{'error':'Rota inexistente.'}); return
        if not self.authorized(): return
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=MAX_BODY: self.send(413,{'error':'Solicitacao muito grande ou vazia.'}); return
            data=json.loads(self.rfile.read(n)); persona=data.get('persona'); messages=data.get('messages')
            if persona not in PERSONAS or not isinstance(messages,list) or not 1<=len(messages)<=24: raise ValueError()
            clean=[]
            for msg in messages:
                if not isinstance(msg,dict) or msg.get('role') not in ('user','assistant') or not isinstance(msg.get('content'),str) or not 0<len(msg['content'])<=8000: raise ValueError()
                clean.append({'role':msg['role'],'content':msg['content']})
            if clean[-1]['role']!='user' or sum(len(m['content']) for m in clean)>24000: raise ValueError()
        except (ValueError,TypeError,AttributeError): self.send(400,{'error':'Mensagem invalida ou historico excedido.'}); return
        if not self.server.gate.acquire(blocking=False): self.send(429,{'error':'Servidor ocupado. Tente novamente apos a resposta atual.'}); return
        try:
            out=self.server.ollama_request('/api/chat',{'model':self.server.model,'messages':[{'role':'system','content':PERSONAS[persona]}]+clean,'stream':False,'options':{'num_ctx':16384,'num_predict':2048}})
            content=out.get('message',{}).get('content','')
            if not isinstance(content,str) or not content.strip(): self.send(502,{'error':'O modelo retornou resposta vazia.'}); return
            self.send(200,{'reply':content,'model':self.server.model,'persona':persona})
        except (OSError,ValueError,AttributeError): self.send(502,{'error':'Falha no Ollama. Verifique o modelo e o console do PC.'})
        finally: self.server.gate.release()
def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--port',type=int,default=8765); parser.add_argument('--model',default='gpt-oss:20b'); args=parser.parse_args()
    path=Path(__file__).resolve().parent/'token.local'; token=os.environ.get('CAMPANARIO_TOKEN')
    if not token:
        if not path.exists(): path.write_text(secrets.token_urlsafe(32),encoding='utf-8')
        token=path.read_text(encoding='utf-8').strip()
    if len(token)<24: raise SystemExit('Token precisa ter pelo menos 24 caracteres.')
    server=Bridge(('127.0.0.1',args.port),token,args.model)
    print(f'Campanario Mobile: http://127.0.0.1:{args.port}\nModelo: {args.model}\nToken privado: {token}\nNao compartilhe este token. Ctrl+C encerra.',flush=True)
    try: server.serve_forever()
    except KeyboardInterrupt: pass
    finally: server.server_close()
if __name__=='__main__': main()
