# C. A+ images, 2000x2000 (content kept inside x 200..1800 so a centred 4:5 crop is safe).
# Photographic layers are built in Python (real cut-out bottle + shadows); all type, rules and icons
# are HTML/CSS (Instrument Sans + Nunito via the site's Google Fonts link) rendered in headless Chrome.
# Every word below is copied from the theme templates (page.pdp-*.json, index.json) or the bottle labels.
import sys, os, html, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comp import *
from render import render

N = 2000
W_ = ROOT + 'out/_work/'
GEN = W_ + 'gen/'; HT = W_ + 'html/'; LAY = W_ + 'aplus_layers/'
OUT = ROOT + 'out/aplus/'
for d in (HT, LAY, OUT): os.makedirs(d, exist_ok=True)

FONTS = '<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600&family=Nunito:wght@400;500;600&display=swap" rel="stylesheet">'
BROWN, BROWN70, BROWN40, BROWN15, IVORY = '#57311F', '#8A6A5A', '#BBA597', '#E4D8CE', '#FBF8F4'
GROUND = {'aura': (0xF5, 0xEE, 0xE5), 'bloom': (0xF0, 0xDF, 0xD8)}       # ivory-sand / ivory-blush
def rgbf(t): return np.array(t, np.float32) / 255

# ---------------- icons (drawn here, 24-unit grid, brown stroke) ----------------
ICON = {
 'sun':   '<circle cx="12" cy="12" r="3.6"/><path d="M12 3v2.4M12 18.6V21M3 12h2.4M18.6 12H21M5.6 5.6l1.7 1.7M16.7 16.7l1.7 1.7M18.4 5.6l-1.7 1.7M7.3 16.7l-1.7 1.7"/>',
 'spark': '<path d="M12 3.2c.7 4.4 2.5 6.3 6.8 6.9-4.3.7-6.1 2.5-6.8 6.9-.7-4.4-2.5-6.2-6.8-6.9 4.3-.6 6.1-2.5 6.8-6.9z"/><path d="M18.6 16.2v3.6M16.8 18h3.6"/>',
 'drop':  '<path d="M12 3.6c3.1 4 5.4 7.1 5.4 10a5.4 5.4 0 0 1-10.8 0c0-2.9 2.3-6 5.4-10z"/><path d="M9.6 14.2a2.5 2.5 0 0 0 2.2 2.4"/>',
 'moon':  '<path d="M18.8 14.6A7.4 7.4 0 0 1 9.4 5.2a7.4 7.4 0 1 0 9.4 9.4z"/>',
 'leaf':  '<path d="M5.2 18.8C5 10.6 9.6 5.6 18.8 5.2c-.3 9.1-5.3 13.7-13.6 13.6z"/><path d="M5.2 18.8l7.6-7.6"/>',
}
def icon(name, size):
    return ('<svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="1.1" '
            'stroke-linecap="round" stroke-linejoin="round">%s</svg>' % (size, size, BROWN, ICON[name]))

# ---------------- copy (verbatim from the site) ----------------
C = {
 'aura': dict(
   kind='Brightening serum · Morning', name='Oja Timeless Aura', label='Firming Radiance Serum',
   ritual_line='The glow of a classical face oil, in a serum as light as water.',
   benefits=[('sun', 'Restores even-toned radiance'), ('spark', 'Brightens dull-looking skin'), ('drop', 'Weightless, non-greasy')],
   why_eyebrow='Botanicals + clinical actives', why_head='Turmeric, as tetrahydrocurcumin',
   why_body='A colourless, non-staining form of turmeric that helps restore clarity and an even-toned glow.',
   why_a='Haridra (Turmeric)', why_b='Tetrahydrocurcumin',
   badges=['Aqueous Ayurveda', 'Weightless, non-greasy', 'Nothing is chemically bleached'],
   ing_eyebrow='Ingredients', ing_head='Heritage, measured.',
   ings=[('Kumkuma (Saffron)', 'Classical Varnya herb for clarity and an even-looking tone'),
         ('Haridra (Turmeric)', 'Calms the look of redness and brightens dull-looking skin'),
         ('Mandukaparni', 'Supports firmness and helps smooth the look of fine lines'),
         ('Aloesin', 'Targets the look of uneven tone and dark spots')],
   how_eyebrow='The ritual · Morning', how_head='How to use',
   steps=['Press 2–3 pumps into clean, slightly damp skin.', 'Gently sweep outward from the centre of the face.', 'Always follow with sunscreen.'],
   tex_line='The glow of an oil, the lightness of water.',
   tex_note='The serum’s golden-honey colour comes from saffron.'),
 'bloom': dict(
   kind='Night repair · Evening', name='Oja Midnight Bloom', label='Tone Perfecting Serum',
   ritual_line='Repair while you sleep. Wake up to skin that looks like yours, only brighter.',
   benefits=[('moon', 'Deep overnight nourishment'), ('drop', 'Plumps dehydration creases'), ('leaf', 'Calms and comforts')],
   why_eyebrow='Four classical pillars of skin', why_head='Liposomal centella',
   why_body='Carried deeper to soothe and help restore a calm, even complexion.',
   why_a='Mandukaparni (Centella)', why_b='Liposomal centella',
   badges=['Aqueous Ayurveda', 'A gel rather than a balm', 'Calms and comforts'],
   ing_eyebrow='Ingredients', ing_head='Built on the four pillars.',
   ings=[('Edelweiss', 'Shields against the look of environmental stress overnight'),
         ('Shatavari', 'Deeply nourishing, eases the feel of dryness and tightness'),
         ('Bio-mimetic Peptides', 'Support the look of firmness while you sleep'),
         ('Liposomal Centella', 'Carried deeper to soothe and help restore a calm complexion')],
   how_eyebrow='The ritual · Evening', how_head='How to use: the Lunar Ritual',
   steps=['As the last step at night, warm 3–4 drops between your palms.', 'Press them onto the face, then massage in slow upward strokes for one minute.', 'Leave it on overnight.'],
   tex_line='A gel rather than a balm, so it does its work without leaving a film on the pillow.',
   tex_note=None),
}
PAIR = dict(eyebrow='Complete your ritual', head='By day, Aura. By night, Bloom.')

# ---------------- photographic layers ----------------
def studio(p, light=(0.58, 0.42)):
    g = rgbf(GROUND[p]); yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    r = np.sqrt(((xx - N * light[0]) / (N * 0.65)) ** 2 + ((yy - N * light[1]) / (N * 0.6)) ** 2)
    lift = np.clip(1 - r, 0, 1) ** 2 * 0.035
    return np.clip(g[None, None] * (1 + lift[..., None]) + 0.01 * lift[..., None], 0, 1)

def put_bottle(img, p, s, cx, base_y, mul, relit=True, sh=None, seed=1):
    bott = load_cutout(p)
    if relit: bott = relight(bott, rim=0.85, top=0.6)
    b = scale(bott, s); bi = base_info(b)
    x = int(round(cx - bi['cx'])); y = int(base_y - bi['bottom'])
    kw = dict(contact=0.85, ao=0.40, cast=0.16, cast_len=0.5, softness=1.0); kw.update(sh or {})
    shm = shadow_layers(img.shape[0], img.shape[1], x + bi['cx'], base_y, bi['width'], bi['foot'], a_scaled=b[..., 3],
                        ox=x - int(bi['width'] * 0.45), oy=y, **kw)
    img = apply_shadow_mul(img, shm, mul); img = paste(img, b, x, y)
    return img, (x, y, b.shape[1], b.shape[0], y + bi['top'])

def save_layer(img, name):
    path = LAY + name + '.png'
    Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)).save(path); return path

MUL = {'aura': (0.55, 0.50, 0.46), 'bloom': (0.56, 0.48, 0.47)}

# ---------------- HTML ----------------
def page(body, bg_path, extra_css=''):
    return ('<!doctype html><html><head><meta charset="utf-8">' + FONTS + '<style>'
      '*{box-sizing:border-box;margin:0;padding:0}html,body{width:2000px;height:2000px;overflow:hidden}'
      'body{position:relative;color:%s;font-family:"Nunito",sans-serif;-webkit-font-smoothing:antialiased}'
      '.bg{position:absolute;left:0;top:0;width:2000px;height:2000px}'
      '.eyebrow{font-family:"Instrument Sans";font-weight:500;font-size:30px;letter-spacing:.18em;text-transform:uppercase;color:%s}'
      '.disp{font-family:"Instrument Sans";font-weight:500;letter-spacing:-.01em;line-height:1.12;color:%s;text-wrap:balance}'
      '.body{font-family:"Nunito";font-weight:400;line-height:1.5;color:%s;text-wrap:pretty}'
      '.abs{position:absolute}.c{text-align:center}'
      % (BROWN, BROWN70, BROWN, '#6A4433') + extra_css + '</style></head><body>'
      '<img class="bg" src="file:///' + bg_path + '">' + body + '</body></html>')

def build(p, n, html_s):
    hp = HT + '%s-%s.html' % (p, n); open(hp, 'w', encoding='utf-8').write(html_s)
    png = LAY + '%s-%s-render.png' % (p, n); render(hp, png, N, N)
    im = np.asarray(Image.open(png).convert('RGB')).astype(np.float32) / 255
    q = save_jpg(im, OUT + '%s-%s.jpg' % (p, n))
    print(p, n, 'q', q, os.path.getsize(OUT + '%s-%s.jpg' % (p, n)))

import re as _re
def E(t):
    t = html.escape(t)
    return _re.sub(r'(\S+-\S+)', r'<span style="white-space:nowrap">\1</span>', t)

def a1_ritual(p):
    c = C[p]; img = studio(p)
    img, bb = put_bottle(img, p, 0.84, N / 2, 1545, MUL[p])
    img = grain(img, 0.004, seed=21)
    bg = save_layer(img, '%s-1' % p)
    cols = ''.join('<div style="width:440px;display:flex;flex-direction:column;align-items:center;gap:26px">%s'
                   '<div class="body c" style="font-size:40px;line-height:1.35;color:%s">%s</div></div>' % (icon(i, 96), BROWN, E(t))
                   for i, t in c['benefits'])
    body = ('<div class="abs c" style="left:250px;width:1500px;top:180px"><div class="eyebrow">%s</div>'
            '<div class="disp" style="font-size:84px;margin-top:34px">%s</div></div>'
            '<div class="abs" style="left:200px;width:1600px;top:1650px;display:flex;justify-content:space-between">%s</div>'
            '<div class="abs" style="left:733px;top:1645px;width:1px;height:200px;background:%s"></div>'
            '<div class="abs" style="left:1266px;top:1645px;width:1px;height:200px;background:%s"></div>'
            % (E(c['kind']), E(c['ritual_line']), cols, BROWN15, BROWN15))
    build(p, '1-ritual', page(body, bg))

def a2_why(p):
    c = C[p]; img = grain(studio(p, (0.5, 0.5)), 0.004, seed=22); bg = save_layer(img, '%s-2' % p)
    A, B = GEN + 'why-%s-a.png' % p, GEN + 'why-%s-b.png' % p
    circ = lambda src, lab, x: ('<div class="abs c" style="left:%dpx;top:720px;width:620px">'
        '<img src="file:///%s" style="width:620px;height:620px;border-radius:50%%;object-fit:cover;display:block;box-shadow:0 0 0 1px %s">'
        '<div style="font-family:Instrument Sans;font-weight:500;font-size:40px;margin-top:40px;color:%s">%s</div></div>' % (x, src, BROWN15, BROWN, E(lab)))
    arrow = ('<svg class="abs" style="left:930px;top:1000px" width="140" height="60" viewBox="0 0 140 60" fill="none" stroke="%s" '
             'stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 30h118M112 16l16 14-16 14"/></svg>' % BROWN70)
    badges = ''.join('<div style="height:80px;padding:0 30px;border:1.5px solid %s;display:flex;align-items:center;white-space:nowrap;'
                     'font-family:Nunito;font-weight:600;font-size:25px;letter-spacing:.12em;text-transform:uppercase;color:%s"><span>%s</span></div>'
                     % (BROWN40, BROWN, html.escape(b)) for b in c['badges'])
    body = ('<div class="abs c" style="left:250px;width:1500px;top:170px"><div class="eyebrow">%s</div>'
            '<div class="disp" style="font-size:88px;margin-top:30px">%s</div>'
            '<div class="body c" style="font-size:40px;margin:30px auto 0;max-width:1180px">%s</div></div>'
            '%s%s%s<div class="abs" style="left:200px;width:1600px;top:1650px;display:flex;flex-wrap:wrap;justify-content:center;gap:24px">%s</div>'
            % (E(c['why_eyebrow']), E(c['why_head']), E(c['why_body']), circ(A, c['why_a'], 260), arrow, circ(B, c['why_b'], 1120), badges))
    build(p, '2-why', page(body, bg))

def a3_ingredients(p):
    c = C[p]; img = studio(p)
    img, (x, y, bw, bh, top) = put_bottle(img, p, 0.95, N / 2, 1820, MUL[p])
    img = grain(img, 0.004, seed=23); bg = save_layer(img, '%s-3' % p)
    a = scale(load_cutout(p), 0.95)[..., 3]
    def edge(yy, side):
        row = np.where(a[yy - y] > 0.5)[0]
        return x + (row.min() if side == 'L' else row.max())
    ys = [top + int(bh * 0.17), top + int(bh * 0.80)]      # cap and lower body: blank plastic, away from the label
    def call(i, side, yy):
        nm, tx = c['ings'][i]
        if side == 'L':
            txt = ('<div class="abs" style="left:200px;width:470px;top:%dpx;transform:translateY(-50%%);text-align:right">' % yy)
            e = edge(yy, 'L') - 22
            line = '<div class="abs" style="left:690px;top:%dpx;width:%dpx;height:1.5px;background:%s"></div>' % (yy, e - 690, BROWN70)
            dot = '<div class="abs" style="left:%dpx;top:%dpx;width:12px;height:12px;border-radius:50%%;background:%s"></div>' % (e - 6, yy - 5, BROWN)
        else:
            txt = ('<div class="abs" style="left:1330px;width:470px;top:%dpx;transform:translateY(-50%%);text-align:left">' % yy)
            e = edge(yy, 'R') + 22
            line = '<div class="abs" style="left:%dpx;top:%dpx;width:%dpx;height:1.5px;background:%s"></div>' % (e, yy, 1310 - e, BROWN70)
            dot = '<div class="abs" style="left:%dpx;top:%dpx;width:12px;height:12px;border-radius:50%%;background:%s"></div>' % (e - 6, yy - 5, BROWN)
        txt += ('<div style="font-family:Instrument Sans;font-weight:500;font-size:44px;line-height:1.2">%s</div>'
                '<div class="body" style="font-size:31px;margin-top:12px;line-height:1.45">%s</div></div>' % (E(nm), E(tx)))
        return line + dot + txt
    body = ('<div class="abs c" style="left:250px;width:1500px;top:170px"><div class="eyebrow">%s</div>'
            '<div class="disp" style="font-size:88px;margin-top:30px">%s</div></div>' % (E(c['ing_eyebrow']), E(c['ing_head']))
            + call(0, 'L', ys[0]) + call(1, 'L', ys[1]) + call(2, 'R', ys[0]) + call(3, 'R', ys[1]))
    build(p, '3-ingredients', page(body, bg))

def a4_howto(p):
    c = C[p]; img = studio(p, (0.3, 0.5))
    img, bb = put_bottle(img, p, 0.86, 470, 1720, MUL[p])
    img = grain(img, 0.004, seed=24); bg = save_layer(img, '%s-4' % p)
    steps = ''.join('<div style="display:grid;grid-template-columns:150px 1fr;gap:20px;align-items:start;padding:44px 0;border-top:1.5px solid %s">'
                    '<div style="font-family:Instrument Sans;font-weight:500;font-size:84px;line-height:1;color:%s">%02d</div>'
                    '<div class="body" style="font-size:47px;line-height:1.4;color:%s;padding-top:6px">%s</div></div>'
                    % (BROWN15, BROWN40, i + 1, BROWN, E(s)) for i, s in enumerate(c['steps']))
    body = ('<div class="abs c" style="left:250px;width:1500px;top:170px"><div class="eyebrow">%s</div>'
            '<div class="disp" style="font-size:88px;margin-top:30px">%s</div></div>'
            '<div class="abs" style="left:830px;width:970px;top:1235px;transform:translateY(-50%%)">%s</div>' % (E(c['how_eyebrow']), E(c['how_head']), steps))
    build(p, '4-howto', page(body, bg))

def a5_texture(p):
    c = C[p]; bg, s_ = load_bg(GEN + 'tex3-%s.png' % p, N, N)
    mul = (0.48, 0.42, 0.36) if p == 'aura' else (0.14, 0.15, 0.18)
    kw = dict(contact=0.9, ao=0.42, cast=0.26) if p == 'aura' else dict(contact=1.0, ao=0.62, cast=0.28)
    img, bb = put_bottle(bg, p, TEX_POS[p][2], TEX_POS[p][0] * N, TEX_POS[p][1] * N, mul, relit=(p == 'aura'), sh=kw)
    img = grain(img, 0.005, seed=25); bgp = save_layer(img, '%s-5' % p)
    col = BROWN if p == 'aura' else IVORY; ecol = BROWN70 if p == 'aura' else 'rgba(251,248,244,.75)'
    note = ('<div class="body" style="font-size:38px;margin-top:26px;color:%s">%s</div>' % (col, E(c['tex_note']))) if c['tex_note'] else ''
    body = ('<div class="abs" style="left:230px;width:1100px;top:200px"><div class="eyebrow" style="color:%s">%s</div>'
            '<div class="disp" style="font-size:80px;margin-top:30px;color:%s">%s</div>%s</div>'
            % (ecol, E(c['name']), col, E(c['tex_line']), note))
    build(p, '5-texture', page(body, bgp))

TEX_POS = {'aura': (0.72, 0.775, 0.72), 'bloom': (0.72, 0.775, 0.72)}

def a6_pair_layer():
    bg, s_ = load_bg(GEN + 'pair.png', N, N)
    img, _ = put_bottle(bg, 'aura', 0.86, PAIR_POS[0] * N, PAIR_POS[2] * N, (0.48, 0.42, 0.36), relit=True,
                        sh=dict(contact=0.9, ao=0.42, cast=0.22))
    img, _ = put_bottle(img, 'bloom', 0.86, PAIR_POS[1] * N, PAIR_POS[2] * N, (0.36, 0.38, 0.44), relit=False,
                        sh=dict(contact=0.95, ao=0.5, cast=0.22))
    return save_layer(grain(img, 0.005, seed=26), 'pair')
PAIR_POS = (0.37, 0.63, 0.865)

def a6_pair(p, bgp):
    body = ('<div class="abs c" style="left:250px;width:1500px;top:170px"><div class="eyebrow">%s</div>'
            '<div class="disp" style="font-size:96px;margin-top:30px">%s</div></div>' % (E(PAIR['eyebrow']), E(PAIR['head'])))
    build(p, '6-pair', page(body, bgp, '.eyebrow{color:%s;font-weight:600}' % BROWN))

if __name__ == '__main__':
    which = sys.argv[1:] or ['1', '2', '3', '4', '5', '6']
    for p in ['aura', 'bloom']:
        if '1' in which: a1_ritual(p)
        if '2' in which: a2_why(p)
        if '3' in which: a3_ingredients(p)
        if '4' in which: a4_howto(p)
        if '5' in which: a5_texture(p)
    if '6' in which:
        bgp = a6_pair_layer()
        for p in ['aura', 'bloom']: a6_pair(p, bgp)
