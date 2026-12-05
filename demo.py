from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import json,core,sqlite3
class Handler(BaseHTTPRequestHandler):
    def reply(self,body,mime,status=200):
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        self.reply(Path(__file__).with_name('index.html').read_bytes(),'text/html; charset=utf-8')
    def do_POST(self):
        if self.headers.get('Content-Type')!='application/json':return self.send_error(415)
        try:
            data=json.loads(self.rfile.read(int(self.headers['Content-Length'])))
            self.reply(json.dumps(core.request(data)).encode(),'application/json')
        except (ValueError,TypeError,KeyError,AttributeError,sqlite3.Error) as e:
            self.reply(str(e).encode(),'text/plain',400)
if __name__=='__main__':
    core.init()
    print('Open http://127.0.0.1:8765',flush=True)
    ThreadingHTTPServer(('127.0.0.1',8765),Handler).serve_forever()
