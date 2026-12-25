"""Shared helpers: config loading, theme colours, icons, interface texts."""
import colorsys, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets')

THEMES = {  # accent = glow colour, ground = page background, card = business-card gradient
    'ember': dict(accent='#FF7A2B', ground='#0b0504', card=['#ff7a24', '#ee3a10', '#a81407', '#3a0805']),
    'gold': dict(accent='#E5B65A', ground='#060a14'),
    'ocean': dict(accent='#2BB3FF', ground='#03080f'),
    'emerald': dict(accent='#2EDC9A', ground='#030b08'),
    'violet': dict(accent='#A877FF', ground='#08050f'),
}

TEXT = {
    'fa': dict(go='{name} رو ببین', save='ذخیره مخاطب', wait='یه لحظه…', retry='دوباره بزن',
               loading='در حال آماده‌سازی…', mute='قطع صدا', unmute='وصل صدا', holo='هولوگرام {name}',
               nav='راه‌های ارتباطی', tilt='حرکت با گوشی', replay='پخش دوباره',
               print_title='کارت رو <b>زنده</b> ببین', print_text='با دوربین گوشی<br>کد رو اسکن کن',
               phone='تماس', website='سایت', linkedin='لینکدین', instagram='اینستاگرام',
               telegram='تلگرام', whatsapp='واتساپ', email='ایمیل'),
    'en': dict(go='Meet {name}', save='Save contact', wait='One moment…', retry='Tap again',
               loading='Getting ready…', mute='Mute', unmute='Unmute', holo='Hologram of {name}',
               nav='Contact', tilt='Move with phone', replay='Replay',
               print_title='See it come <b>alive</b>', print_text='Scan the code with<br>your phone camera',
               phone='Call', website='Website', linkedin='LinkedIn', instagram='Instagram',
               telegram='Telegram', whatsapp='WhatsApp', email='Email'),
}

ICONS = {
    'agent': '<rect x="5" y="8" width="14" height="11" rx="3"/><path d="M12 8V4.500M9.500 13v1.500M14.500 13v1.500M2.500 12v4M21.500 12v4"/><circle cx="12" cy="3.500" r="1"/>',
    'chat': '<path d="M4 5h16v11H11l-5 4v-4H4z"/><path d="M8.500 10.500h.01M12 10.500h.01M15.500 10.500h.01"/>',
    'automation': '<path d="M20 11A8 8 0 0 0 5.500 7.500L4 9M4 4.500V9h4.500M4 13a8 8 0 0 0 14.500 3.500L20 15M20 19.500V15h-4.500"/>',
    'web': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 9h18M6 7h.01M8.500 7h.01M9.500 16l-2-2 2-2M14.500 16l2-2-2-2"/>',
    'design': '<path d="M4 20l1-4.500L16.500 4 20 7.500 8.500 19z"/><path d="M14 6.500l3.500 3.500"/>',
    'camera': '<rect x="3" y="7" width="18" height="13" rx="2.500"/><path d="M8 7l1.500-3h5L16 7"/><circle cx="12" cy="13.500" r="3.500"/>',
    'home': '<path d="M4 11l8-7 8 7M6 9.500V20h12V9.500M10 20v-6h4v6"/>',
    'chart': '<path d="M4 4v16h16M8 16v-4M12.500 16V8M17 16v-6"/>',
    'heart': '<path d="M12 20S4 15 4 9a4.200 4.200 0 0 1 8-2 4.200 4.200 0 0 1 8 2c0 6-8 11-8 11z"/>',
    'book': '<path d="M12 6.500C10 5 7 4.500 4 5v14c3-.5 6 0 8 1.500 2-1.500 5-2 8-1.500V5c-3-.5-6 0-8 1.500zM12 6.500v14"/>',
    'star': '<path d="M12 3.500l2.600 5.400 5.900.8-4.300 4.100 1 5.900-5.200-2.800-5.200 2.800 1-5.900L3.500 9.700l5.900-.8z"/>',
    'cart': '<path d="M3 4h2.500l2 11h10l2-8H6.500"/><circle cx="9" cy="19" r="1.500"/><circle cx="16" cy="19" r="1.500"/>',
}

LINK_ICONS = {
    'phone': '<path d="M6 3.500h3l1.500 4.500-2 1.500a12 12 0 0 0 6 6l1.500-2 4.500 1.500v3a2 2 0 0 1-2.200 2A16.500 16.500 0 0 1 4 5.700 2 2 0 0 1 6 3.500z"/>',
    'website': '<circle cx="12" cy="12" r="8.500"/><path d="M3.500 12h17M12 3.500c5 5 5 12 0 17M12 3.500c-5 5-5 12 0 17"/>',
    'linkedin': '<rect x="3.500" y="3.500" width="17" height="17" rx="3"/><path d="M8 10.500V16M8 7.700v.01M11.500 16v-5.500M11.500 13c0-3 4.500-3.500 4.500 0v3"/>',
    'instagram': '<rect x="3.500" y="3.500" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M16.800 7.200v.01"/>',
    'telegram': '<path d="M3.500 11.500L20.500 4l-3 16-5.500-4-3 3v-5l8-7-10 6z"/>',
    'whatsapp': '<path d="M4 20l1.300-4A8.300 8.300 0 1 1 8.500 19z"/><path d="M9 9c0 3.500 2.500 6 6 6l1-1.800-2-1-1 1c-1-.5-1.700-1.200-2.200-2.200l1-1-1-2z"/>',
    'email': '<rect x="3" y="5.500" width="18" height="13" rx="2"/><path d="M3.500 7l8.500 6.500L20.500 7"/>',
}


def svg(d):
    return f'<svg viewBox="0 0 24 24">{d}</svg>'


def rgb(h):
    h = h.lstrip('#')
    if not re.fullmatch(r'[0-9a-fA-F]{6}', h):
        raise SystemExit(f'Colour must look like #FF7A2B, got: #{h}')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexa(c):
    return '#%02x%02x%02x' % tuple(int(max(0, min(255, round(v)))) for v in c)


def mix(a, b, t):
    a, b = rgb(a), rgb(b)
    return hexa([x + (y - x) * t for x, y in zip(a, b)])


def shade(h, light):
    """Same hue and saturation at another lightness."""
    a, _, s = colorsys.rgb_to_hls(*[v / 255 for v in rgb(h)])
    return hexa([v * 255 for v in colorsys.hls_to_rgb(a, light, s * .9)])


def theme(cfg):
    t = cfg.get('theme', 'ember')
    t = dict(THEMES[t]) if isinstance(t, str) else dict(t)
    a = t['accent']
    t.setdefault('ground', shade(a, .03))
    t.setdefault('card', [shade(a, .42), shade(a, .31), shade(a, .18), shade(a, .09)])
    t['light'] = mix(a, '#ffffff', .3)
    t['deep'] = mix(a, shade(a, .4), .3)
    t['tint'] = mix(a, '#ffffff', .72)
    t['ink'] = shade(a, .06)
    return t


def load(path):
    cfg = json.load(open(path, encoding='utf-8'))
    need = [k for k in ('name', 'role', 'services', 'links', 'subtitles') if not cfg.get(k)]
    if need:
        raise SystemExit('config is missing: ' + ', '.join(need))
    if len(cfg['services']) > 4 or len(cfg['links']) > 3:
        raise SystemExit('The layout holds up to 4 services and 3 link buttons.')
    cfg.setdefault('lang', 'fa')
    base = dict(TEXT['fa' if cfg['lang'] == 'fa' else 'en'])
    base.update(cfg.get('text', {}))
    short = cfg.get('short_name') or cfg['name'].split()[0]
    cfg['t'] = {k: v.replace('{name}', short) for k, v in base.items()}
    cfg['dir'] = cfg.get('dir', 'rtl' if cfg['lang'] in ('fa', 'ar', 'ur', 'he') else 'ltr')
    return cfg


def link_href(kind, value):
    v = value.strip()
    if kind == 'phone':
        return 'tel:' + re.sub(r'[^\d+]', '', v)
    if kind == 'email':
        return 'mailto:' + v
    if kind == 'whatsapp' and not v.startswith('http'):
        return 'https://wa.me/' + re.sub(r'\D', '', v)
    if not v.startswith(('http://', 'https://')):
        host = {'instagram': 'https://instagram.com/', 'telegram': 'https://t.me/',
                'linkedin': 'https://www.linkedin.com/in/'}.get(kind, 'https://')
        return host + v.lstrip('@')
    return v
