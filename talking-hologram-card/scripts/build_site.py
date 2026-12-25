#!/usr/bin/env python3
"""Build the card web page from config.json.

  python build_site.py config.json card.mp4 site/

site/ is a plain static folder: it runs on any host, with no outside service."""
import hashlib, html, json, os, shutil, sys
import numpy as np
from PIL import Image
from common import ASSETS, ICONS, LINK_ICONS, link_href, load, rgb, svg, theme

E = lambda s: html.escape(str(s), quote=True)


def background(t, path):
    """Opaque glow baked into one image. Semi-transparent CSS gradients shift hue on some phones."""
    w, h = 720, 1560
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    g, a, d = [np.array(rgb(c), np.float32) for c in (t['ground'], t['accent'], t['card'][2])]
    spot = lambda cx, cy, rx, ry: np.exp(-(((x / w - cx) / rx) ** 2 + ((y / h - cy) / ry) ** 2))[..., None]
    im = g + (d - g) * spot(.5, .56, .75, .30) * .62 + (a - g) * spot(.5, .62, .42, .11) * .20
    im += np.random.default_rng(1).normal(0, 1.1, (h, w, 1))  # grain hides banding
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(path, quality=88)


def vcard(cfg):
    esc = lambda s: str(s).replace('\\', '\\\\').replace(',', '\\,').replace(';', '\\;').replace('\n', '\\n')
    parts = cfg['name'].split()
    out = ['BEGIN:VCARD', 'VERSION:3.0', f"N:{esc(' '.join(parts[1:]))};{esc(parts[0])};;;",
           f"FN:{esc(cfg['name'])}", f"TITLE:{esc(cfg['role'])}"]
    if cfg.get('company'):
        out.append('ORG:' + esc(cfg['company']))
    for l in cfg['links']:
        u = link_href(l['type'], l['value'])
        out.append({'phone': 'TEL;TYPE=CELL:' + u[4:], 'email': 'EMAIL:' + u[7:]}.get(l['type'], 'URL:' + u))
    if cfg.get('url'):
        out.append('URL:' + cfg['url'])
    return '\r\n'.join(out + ['END:VCARD', ''])


def main(cfg_path, video, out):
    cfg = load(cfg_path)
    t, T, A = theme(cfg), cfg['t'], os.path.join(out, 'assets')
    os.makedirs(A, exist_ok=True)
    shutil.copy(video, os.path.join(A, 'card.mp4'))
    for f in ('lalezar', 'vazirmatn', 'vazirmatn-latin'):
        shutil.copy(os.path.join(ASSETS, 'fonts', f + '.woff2'), A)
    background(t, os.path.join(A, 'bg.jpg'))
    open(os.path.join(out, 'contact.vcf'), 'w', encoding='utf-8', newline='').write(vcard(cfg))

    end = cfg['subtitles'][-1][1]
    tags = [s.get('at') or [end * (i + 1) / 6, end * (i + 2) / 6] for i, s in enumerate(cfg['services'])]
    js = dict(lead=cfg.get('lead', 1.5), subtitles=cfg['subtitles'], tags=tags,
              t={k: T[k] for k in ('wait', 'retry', 'loading', 'mute', 'unmute')})
    links = []
    for l in cfg['links']:
        k = l['type']
        ext = '' if k in ('phone', 'email') else ' target="_blank" rel="noopener"'
        shown = l.get('label') or l['value'].split('//')[-1].removeprefix('www.').rstrip('/')
        links.append(f'<a href="{E(link_href(k, l["value"]))}"{ext}>{svg(LINK_ICONS[k])}{E(l.get("title") or T[k])}<span>{E(shown)}</span></a>')
    url = cfg.get('url', '').rstrip('/')
    og = f'<meta property="og:image" content="{E(url)}/assets/share.jpg">\n<meta property="og:url" content="{E(url)}/">' if url else ''
    nums = lambda h: ','.join(map(str, rgb(h)))
    v = dict(lang=cfg['lang'], dir=cfg['dir'], name=E(cfg['name']), role=E(cfg['role']), og=og,
             description=E(cfg.get('description') or '، '.join(s['label'] for s in cfg['services'])),
             accent=t['accent'], icon=t['accent'][1:], light=t['light'], deep=t['deep'], ground=t['ground'], tint=t['tint'], ink=t['ink'],
             a_rgb=nums(t['accent']), l_rgb=nums(t['tint']), glsl=','.join('%.3f' % (c / 255) for c in rgb(t['accent'])),
             card=','.join(f'{c} {p}' for c, p in zip(t['card'], ('0', '34%', '66%', '100%'))),
             links='\n    '.join(links), nlinks=len(links),
             tags='\n      '.join(f'<div class="tag t{i + 1}">{svg(ICONS.get(s.get("icon"), ICONS["star"]))}{E(s["label"])}</div>' for i, s in enumerate(cfg['services'])),
             v=hashlib.md5(open(video, 'rb').read()).hexdigest()[:8],  # new clip -> new address, so phones never show the old one
             js=json.dumps(js, ensure_ascii=False).replace('<', '\\u003c'))
    v.update({'t_' + k: E(x) for k, x in T.items()})
    page = open(os.path.join(ASSETS, 'template.html'), encoding='utf-8').read()
    for k, x in v.items():
        page = page.replace('{{%s}}' % k, str(x))
    if '{{' in page:
        raise SystemExit('unfilled placeholder: ' + page[page.index('{{'):][:40])
    open(os.path.join(out, 'index.html'), 'w', encoding='utf-8').write(page)
    print('site ready:', out)


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
