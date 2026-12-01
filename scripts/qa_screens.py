#!/usr/bin/env python3
"""Visual QA: serve a built deck and screenshot every slide with Playwright.
usage: python3 scripts/qa_screens.py dist/day1-video out_dir [--clicks 20]"""
import http.server, socketserver, threading, sys, os, functools, re
from pathlib import Path
from playwright.sync_api import sync_playwright

dist, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
clicks = sys.argv[sys.argv.index('--clicks') + 1] if '--clicks' in sys.argv else None

class SPA(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_head(self):
        p = Path(self.translate_path(self.path))
        if not p.exists(): self.path = '/index.html'
        return super().send_head()

srv = socketserver.TCPServer(('127.0.0.1', 0), functools.partial(SPA, directory=str(dist)))
port = srv.server_address[1]; threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={'width': 1280, 'height': 720}, device_scale_factor=1)
    errors = []
    pg.on('pageerror', lambda e: errors.append(str(e)))
    pg.goto(f'http://127.0.0.1:{port}/2'); pg.wait_for_timeout(1500)
    # the deck's own footer prints "n / total"
    total = int(pg.inner_text('.va-foot .pg').split('/')[-1])
    for n in range(1, total + 1):
        url = f'http://127.0.0.1:{port}/{n}' + (f'?clicks={clicks}' if clicks else '')
        pg.goto(url); pg.wait_for_timeout(700)
        pg.screenshot(path=str(out / f'{n:02d}.png'))
    print('slides:', total, 'errors:', errors[:5])
    b.close()
srv.shutdown()
