#!/usr/bin/env python3
"""Local-only preview. Refresh after saving content to rebuild automatically."""
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlsplit
import argparse
import html
import importlib.util
import threading

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('homepage_build', ROOT / 'scripts/build.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
lock = threading.Lock()
last_signature = None

def signature():
    files = [*sorted((ROOT / 'data').glob('*.json')), ROOT / 'scripts/build.py']
    return tuple((str(p), p.stat().st_mtime_ns, p.stat().st_size) for p in files)

def refresh():
    global last_signature
    with lock:
        current = signature()
        if current != last_signature:
            spec.loader.exec_module(module)
            module.build()
            last_signature = current

class PreviewHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()

    def do_GET(self):
        try:
            refresh()
        except Exception as exc:
            self.send_response(500)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(('<!doctype html><meta charset="utf-8"><title>Preview build error</title><h1>内容文件需要修正</h1><pre>' + html.escape(str(exc)) + '</pre><p>修正后刷新即可；没有发布任何更改。</p>').encode('utf-8'))
            return
        super().do_GET()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8001)
    args = parser.parse_args()
    refresh()
    try:
        server = ThreadingHTTPServer(('127.0.0.1', args.port), PreviewHandler)
    except OSError as exc:
        raise SystemExit(f'Cannot start preview on port {args.port}: {exc}. Try --port 8002.')
    print(f'Local preview: http://127.0.0.1:{args.port}/', flush=True)
    print('Save data/*.json, then refresh the browser. Press Ctrl+C to stop. Nothing is uploaded.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()
