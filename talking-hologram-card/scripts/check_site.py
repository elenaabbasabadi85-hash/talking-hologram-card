#!/usr/bin/env python3
"""Open the card at three phone sizes, press the button, and check that it plays with sound.

  python check_site.py site/            (a local folder)
  python check_site.py https://card.example.com

Saves shot-*.png beside you: look at them. Needs Google Chrome (H.264)."""
import functools, http.server, os, sys, threading
from playwright.sync_api import sync_playwright

if len(sys.argv) < 2: raise SystemExit(__doc__)
url = sys.argv[1]
if not url.startswith('http'):
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=url))
    threading.Thread(target=srv.serve_forever, daemon=True).start(); url = f'http://127.0.0.1:{srv.server_port}/'
bad = 0
with sync_playwright() as pw:
    path = os.environ.get('CHROME_PATH')
    b = pw.chromium.launch(executable_path=path, channel=None if path else 'chrome', args=['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    for w, h in ((390, 664), (375, 548), (412, 820)):
        g = b.new_page(viewport=dict(width=w, height=h), has_touch=True, is_mobile=True); err = []
        g.on('pageerror', lambda e: err.append(str(e))); g.on('console', lambda m: m.type == 'error' and err.append(m.text))
        g.on('response', lambda r: r.status >= 400 and err.append(f'{r.status} {r.url}'))
        g.goto(url); g.wait_for_function("!document.querySelector('#go').disabled", timeout=90000)
        g.screenshot(path=f'shot-{w}x{h}-before.png'); g.click('#go')
        try: g.wait_for_function("document.querySelector('#v').currentTime>4", timeout=60000)
        except Exception: err.append('the video did not play')
        r = g.evaluate("""()=>{const v=document.querySelector('#v'),out=[...document.querySelectorAll('header b,header small,.links span,.links a,.save,.tag.in')].filter(e=>e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().right>innerWidth+1||e.getBoundingClientRect().left<-1).map(e=>e.textContent);
          return{time:v.currentTime,muted:v.muted,subtitle:document.querySelector('#sub').textContent,cut_off:out,sideways:document.documentElement.scrollWidth>innerWidth}}""")
        g.screenshot(path=f'shot-{w}x{h}-playing.png')
        ok = not err and not r['muted'] and r['time'] > 3 and not r['cut_off'] and not r['sideways']; bad += not ok
        print('OK  ' if ok else 'FAIL', f'{w}x{h}', r, err or ''); g.close()
    b.close()
raise SystemExit(1 if bad else 0)
