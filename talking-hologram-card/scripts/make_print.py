#!/usr/bin/env python3
"""Printed card (85x55 mm + 3 mm bleed) with a QR code, plus the link-preview image.

  python make_print.py config.json portrait.png out/ [--share site/assets/share.jpg]

Run it only after the final address opens on a phone: a printed QR code cannot be changed."""
import argparse, base64, html, io, os, tempfile
import cv2
import numpy as np
import pymupdf
import segno
from PIL import Image
from playwright.sync_api import sync_playwright
from common import ASSETS, ICONS, load, rgb, svg, theme

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument('config'); p.add_argument('portrait'); p.add_argument('out'); p.add_argument('--share')
p.add_argument('--chrome', default=os.environ.get('CHROME_PATH'))
o = p.parse_args(); cfg = load(o.config); t = theme(cfg); T = cfg['t']; E = html.escape
if not cfg.get('url'): raise SystemExit('config needs "url": the final address of the card.')
os.makedirs(o.out, exist_ok=True)
b64 = lambda path: base64.b64encode(open(path, 'rb').read()).decode()
font = lambda n: f'url(data:font/woff2;base64,{b64(os.path.join(ASSETS, "fonts", n + ".woff2"))})'
qr = segno.make(cfg['url'], error='q', micro=False).svg_inline(border=0, dark=t['ink'], omitsize=True)


def ground(w, h):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    g, d, a = [np.array(rgb(c), np.float32) for c in (t['ground'], t['card'][2], t['accent'])]
    s = lambda cx, cy, r: np.exp(-(((x / w - cx) / r) ** 2 + ((y / h - cy) / r) ** 2))[..., None]
    im = g + (d - g) * s(.2, .7, .55) * .75 + (a - g) * s(.2, .85, .25) * .22
    b = io.BytesIO(); Image.fromarray(np.clip(im + np.random.default_rng(1).normal(0, 1, (h, w, 1)), 0, 255).astype(np.uint8)).save(b, 'JPEG', quality=92)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()


BG = ground(1075, 720); rtl = cfg['dir'] == 'rtl'; far, near = ('left', 'right') if rtl else ('right', 'left')
if not rtl: BG_CSS = 'transform:scaleX(-1);'
else: BG_CSS = ''
head = '400 25pt/1.15 L' if rtl else '800 18pt/1.2 V'; head2 = '400 16.5pt/1.3 L' if rtl else '800 14pt/1.2 V'
css = f'''@font-face{{font-family:L;src:{font('lalezar')}}}
@font-face{{font-family:V;font-weight:100 900;src:{font('vazirmatn')};unicode-range:U+0600-06FF,U+200C-200F,U+FB50-FDFF,U+FE70-FEFC}}
@font-face{{font-family:V;font-weight:100 900;src:{font('vazirmatn-latin')};unicode-range:U+0000-00FF}}
@page{{size:91mm 61mm;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font-family:V;direction:{cfg['dir']};-webkit-print-color-adjust:exact}}
.p{{width:91mm;height:61mm;position:relative;overflow:hidden;color:#fff;break-after:page;background:{t['ground']}}}.p:last-child{{break-after:auto}}
.bg{{position:absolute;inset:0;width:100%;height:100%;{BG_CSS}}}
.man{{position:absolute;{far}:9mm;top:9.5mm;width:22mm;height:43.8mm;object-fit:contain;object-position:50% 100%}}
.ring{{position:absolute;{far}:9mm;top:49.8mm;width:22mm;height:5.4mm;border:.35mm solid {t['accent']};border-radius:50%}}
h1{{font:{head};position:absolute;{near}:11mm;top:12.5mm;max-width:46mm}}h2{{font:600 8.5pt/1.5 V;color:{t['tint']};position:absolute;{near}:11mm;top:26mm;max-width:46mm}}
.sv{{position:absolute;{near}:11mm;bottom:10.5mm;display:grid;grid-template-columns:auto auto;gap:2mm 4mm}}
.s{{display:flex;align-items:center;gap:1.8mm;font:400 8pt/1.3 V;white-space:nowrap}}.s svg{{width:4.6mm;height:4.6mm;fill:none;stroke:{t['accent']};stroke-width:1.5;stroke-linecap:round;stroke-linejoin:round}}
.q{{position:absolute;{far}:11mm;top:15.5mm;width:30mm;height:30mm;background:#fff;border-radius:2mm;padding:3mm}}.q svg{{width:100%;height:100%;display:block}}
h3{{font:{head2};position:absolute;{near}:11mm;top:16mm;width:37mm}}h3 b{{color:{t['accent']};font-weight:inherit}}
.b p{{font:400 8.5pt/1.7 V;position:absolute;{near}:11mm;top:30mm;width:36mm}}
.u{{font:600 7.5pt/1 V;direction:ltr;color:{t['accent']};position:absolute;{near}:11mm;bottom:11mm}}'''
man = f'<img class="man" src="data:image/png;base64,{b64(o.portrait)}">'
sv = ''.join(f'<div class="s">{svg(ICONS.get(s.get("icon"), ICONS["star"]))}<span>{E(s["label"])}</span></div>' for s in cfg['services'])
shown = cfg['url'].split('//')[-1].rstrip('/')
page = f'''<html lang="{cfg['lang']}"><meta charset="utf-8"><style>{css}</style><body>
<div class="p f"><img class="bg" src="{BG}"><div class="ring"></div>{man}<h1>{E(cfg['name'])}</h1><h2>{E(cfg['role'])}</h2><div class="sv">{sv}</div></div>
<div class="p b"><img class="bg" src="{BG}"><div class="q">{qr}</div><h3>{T['print_title']}</h3><p>{T['print_text']}</p><div class="u">{E(shown)}</div></div></body></html>'''
tmp = tempfile.mkdtemp(); src = os.path.join(tmp, 'c.html'); open(src, 'w', encoding='utf-8').write(page)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=o.chrome, args=['--no-sandbox']); g = b.new_page()
    g.goto('file://' + src); g.evaluate('document.fonts.ready')
    over = g.evaluate('''()=>{const r=q=>document.querySelector(q).getBoundingClientRect(),hit=(a,b)=>a.left<b.right&&b.left<a.right&&a.top<b.bottom&&b.top<a.bottom;
      const bad=[];for(const[a,b]of[['h1','.man'],['h2','.man'],['h1','h2'],['h2','.sv'],['.sv','.man'],['h3','.q'],['h3','.b p'],['.u','.q'],['.b p','.u']])if(hit(r(a),r(b)))bad.push(a+' / '+b);return bad}''')
    if over: print('WARNING, overlapping text, shorten it:', over)
    raw = os.path.join(tmp, 'r.pdf'); g.pdf(path=raw, prefer_css_page_size=True, print_background=True)
    if o.share:
        s = b.new_page(viewport=dict(width=1200, height=630))
        s.set_content(f'''<style>{css}body{{width:1200px;height:630px;overflow:hidden;background:{t['ground']};color:#fff}}.w{{position:relative;width:91mm;height:47.8mm;zoom:3.489;overflow:hidden}}h1{{top:12mm}}h2{{top:25mm}}.man{{top:1.5mm}}.ring{{top:41.8mm}}</style>
<div class="w"><img class="bg" src="{BG}"><div class="ring"></div>{man}<h1>{E(cfg['name'])}</h1><h2>{E(cfg['role'])}</h2></div>''')
        s.evaluate('document.fonts.ready'); s.screenshot(path=o.share, type='jpeg', quality=88); print('share image:', o.share)
    b.close()
d = pymupdf.open(raw); bleed = 3 * 72 / 25.4
if len(d) != 2: raise SystemExit(f'expected 2 pages, got {len(d)}')
for i, pg in enumerate(d):
    r = pg.mediabox; pg.set_trimbox(pymupdf.Rect(bleed, bleed, r.width - bleed, r.height - bleed)); pg.set_bleedbox(r)
    pg.get_pixmap(dpi=300).save(os.path.join(o.out, ('front', 'back')[i] + '.png'))
d.save(os.path.join(o.out, 'business-card.pdf'), garbage=3, deflate=True)
got = cv2.QRCodeDetector().detectAndDecode(cv2.imread(os.path.join(o.out, 'back.png')))[0]
if got != cfg['url']: raise SystemExit(f'QR check FAILED: read {got!r}')
print('QR check passed:', got)
