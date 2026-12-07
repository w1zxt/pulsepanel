import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from time import sleep

from .metrics import Monitor

monitor = Monitor()
page = Path(__file__).with_name('index.html').read_bytes()


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            body, kind = page, 'text/html; charset=utf-8'
        elif self.path == '/metrics':
            with monitor.lock:
                body = json.dumps(list(monitor.history)).encode()
            kind = 'application/json'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', kind)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def collect():
    while True:
        monitor.sample()
        sleep(2)


def main():
    monitor.sample()
    Thread(target=collect, daemon=True).start()
    with ThreadingHTTPServer(('127.0.0.1', 8765), Handler) as server:
        print('http://127.0.0.1:8765')
        server.serve_forever()


if __name__ == '__main__':
    main()
