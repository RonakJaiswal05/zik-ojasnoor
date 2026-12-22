"""Builds the 17-Dec gallery (4:5, 1600x2000) and A+ modules (1:1, 2000x2000) from gen/*.png.
Type: Instrument Sans + Nunito (brand fonts). Copy: taken from the live product pages only.
python build17.py   (needs Python Playwright; run without -I)
"""
import pathlib, numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright

H = pathlib.Path(__file__).resolve().parent
GEN, FIN, TMP = H / 'gen', H / 'final', H / '_tmp'
FIN.mkdir(exist_ok=True); TMP.mkdir(exist_ok=True)

def load(n): return Image.open(GEN / f'{n}.png').convert('RGB')

def pad_to(im, ratio):
    """Widen im to width/height = ratio by extending its edge columns, blurred and feathered."""
    w, h = im.size; W = int(round(h * ratio))
    if W <= w: return im
    a = np.asarray(im).astype(np.float32); l = (W - w) // 2; r = W - w - l
    left = np.repeat(a[:, :6].mean(1, keepdims=True), l, 1); right = np.repeat(a[:, -6:].mean(1, keepdims=True), r, 1)
    big = np.concatenate([left, a, right], 1)
    blur = np.asarray(Image.fromarray(big.astype(np.uint8)).filter(ImageFilter.GaussianBlur(28))).astype(np.float32)
    m = np.zeros(W, np.float32); f = 60
    m[l:l + w] = 1; m[l:l + f] = np.linspace(0, 1, f); m[l + w - f:l + w] = np.linspace(1, 0, f)
    out = big * m[None, :, None] + blur * (1 - m[None, :, None])
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))

def crop_to(im, ratio, yc=0.5):
    w, h = im.size; nh = int(round(w / ratio))
    if nh >= h: return im
    top = int(min(max(yc * h - nh / 2, 0), h - nh))
    return im.crop((0, top, w, top + nh))

def fit(im, ratio, mode, yc=0.5):
    return pad_to(im, ratio) if mode == 'pad' else crop_to(im, ratio, yc)

def finish(im, size, path):
    im = im.resize(size, Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2, 60, 2))
    im.save(path, quality=92); print('wrote', path.name)

C = {
 'aura': dict(ink='#57311F', soft='#8A5B45', bg='#F2E8DF', accent='#B9774E',
   eb1='Firming Radiance Serum · Morning', h1='The glow of an oil, the lightness of water.',
   ben=['Restores even-toned radiance', 'Brightens dull-looking skin', 'Weightless, non-greasy', 'Barrier-kind botanicals'],
   ebc='Botanicals + clinical actives', hc='Heritage, measured.',
   call=[('Saffron (Kumkuma)', 'Prabha-Vardhaka · radiance-enhancing'), ('Turmeric, as tetrahydrocurcumin', 'Varnya · complexion-promoting'),
         ('Centella (Mandukaparni)', 'Vayahsthapana'), ('Aloesin', 'Rakta-Prasadana, Vyanga-Hara')],
   cy=[0.085, 0.09, 0.875, 0.865],
   ebh='The ritual · Morning', hh='How &amp; when<br>to use me.',
   steps=['Press 2–3 pumps into clean, slightly damp skin.', 'Gently sweep outward from the centre of the face.', 'Always follow with sunscreen.'],
   ebr='The ritual', hr='Light, made visible.', sr='A simple daily ritual: one step in the morning, one at night.',
   ebt='The texture', ht='Weightless, non-greasy.', st='Ayurveda, without the oiliness.',
   g5h='What goes inside.', g5b=['Saffron · Prabha-Vardhaka', 'Turmeric · Varnya', 'Centella · Vayahsthapana']),
 'bloom': dict(ink='#22304E', soft='#4E5E7E', bg='#E2ECF3', accent='#6F86A8',
   eb1='Tone Perfecting Serum · Evening', h1='Repair while<br>you sleep.',
   ben=['Deep overnight nourishment', 'Softens the appearance of fine expression lines', 'Plumps dehydration creases', 'Calms and comforts'],
   ebc='Four classical pillars of skin', hc='Built on the four pillars.',
   call=[('Edelweiss', 'Raksana · protective'), ('Shatavari', 'Rasayana · rejuvenating'),
         ('Liposomal centella', 'Vrana-Ropana · restorative'), ('Tulasi', 'Raktashodhana · purifying')],
   cy=[0.085, 0.075, 0.875, 0.86],
   ebh='The Lunar Ritual · Night', hh='How &amp; when<br>to use me.',
   steps=['As the last step at night, warm 3–4 drops between your palms.', 'Press them onto the face, then massage in slow upward strokes for a minute.', 'Leave it on overnight.'],
   ebr='Rātri Caryā', hr='What the day defends,<br>the night restores.', sr='Cooling herbs to settle the day’s heat, rejuvenating ones to feed the skin while you sleep.',
   ebt='The texture', ht='Rested, not coated.', st='A serum rather than a balm, so it does its work without leaving a film on the pillow.',
   g5h='Built on the<br>four pillars.', g5b=['Edelweiss · Raksana', 'Shatavari · Rasayana', 'Centella · Vrana-Ropana']),
}

ICON = {
 0: '<path d="M24 6v5M24 37v5M6 24h5M37 24h5M11.3 11.3l3.5 3.5M33.2 33.2l3.5 3.5M11.3 36.7l3.5-3.5M33.2 14.8l3.5-3.5"/><circle cx="24" cy="24" r="8"/>',
 1: '<path d="M24 7c1.6 9.2 7.8 15.4 17 17-9.2 1.6-15.4 7.8-17 17-1.6-9.2-7.8-15.4-17-17 9.2-1.6 15.4-7.8 17-17z"/>',
 2: '<path d="M24 6c6 8.5 12 15 12 22a12 12 0 0 1-24 0c0-7 6-13.5 12-22z"/>',
 3: '<path d="M10 38C10 20 22 10 40 9c0 18-10 29-27 29"/><path d="M10 38c6-8 12-13 20-18"/>',
}
FONTS = '<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700&family=Nunito:wght@400;500;600;700&display=block" rel="stylesheet">'

def page(w, h, c, css, body):
    return f"""<!doctype html><html><head><meta charset=utf-8>{FONTS}<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{w}px;height:{h}px;overflow:hidden}}
body{{position:relative;background:{c['bg']};color:{c['ink']};font-family:'Nunito',sans-serif;-webkit-font-smoothing:antialiased}}
.h{{font-family:'Instrument Sans',sans-serif;font-weight:600;letter-spacing:-.035em;line-height:1}}
.eb{{font-family:'Instrument Sans',sans-serif;font-weight:600;font-size:28px;letter-spacing:.22em;text-transform:uppercase;color:{c['soft']}}}
.abs{{position:absolute}} img.cv{{width:100%;height:100%;object-fit:cover;display:block}}
svg.i{{width:64px;height:64px;fill:none;stroke:currentColor;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round;flex:none}}
{css}</style></head><body>{body}</body></html>"""

def uri(im, name):
    p = TMP / f'{name}.png'; im.save(p); return p.as_uri()

def render(pw, html, w, h, out):
    f = TMP / (out.stem + '.html'); f.write_text(html, encoding='utf-8')
    pg = pw.new_page(viewport={'width': w, 'height': h}); pg.goto(f.as_uri()); pg.wait_for_timeout(1500)
    pg.evaluate('document.fonts.ready'); pg.screenshot(path=str(out), type='jpeg', quality=92); pg.close(); print('wrote', out.name)

def build(pw):
    for p, c in C.items():
        # ---------- gallery, 4:5 ----------
        g = [('1-hero', load(f'{p}-g1-hero'), 'pad'), ('2-open', load(f'{p}-g2-open'), 'pad'),
             ('3-duo', load(f'{p}-g3-duo'), 'pad'), ('4-model', load(f'{p}-g4-model'), 'crop'),
             ('6-swatch', load(f'{p}-g7-swatch'), 'crop')]
        for name, im, mode in g:
            finish(fit(im, 0.8, mode, 0.45), (1600, 2000), FIN / f'ojn27-gal-{p}-{name}.jpg')
        g5 = fit(load(f'{p}-g5-ingredients'), 0.8, 'pad').resize((1600, 2000), Image.LANCZOS)
        bl = ''.join(f'<li>{b}</li>' for b in c['g5b'])
        render(pw, page(1600, 2000, c, """
          .t{left:120px;top:150px;width:700px} .t .h{font-size:104px;margin-top:22px}
          ul{list-style:none;margin-top:44px;display:grid;gap:18px;font-size:34px;font-weight:600}
          li{display:flex;gap:16px;align-items:center} li:before{content:'';width:12px;height:12px;border-radius:50%;background:currentColor;opacity:.55}""",
          f"<img class='cv abs' style='inset:0' src='{uri(g5, p+'g5')}'><div class='abs t'><div class=eb>Inside the bottle</div><div class=h>{c['g5h']}</div><ul>{bl}</ul></div>"),
          1600, 2000, FIN / f'ojn27-gal-{p}-5-ingredients.jpg')

        # ---------- A+ 1: benefits split ----------
        a1 = load(f'{p}-a1-macro')
        rows = ''.join(f"<div class=row><svg class=i viewBox='0 0 48 48'>{ICON[i]}</svg><span>{t}</span></div>" for i, t in enumerate(c['ben']))
        render(pw, page(2000, 2000, c, """
          .t{left:150px;top:0;bottom:0;width:820px;display:flex;flex-direction:column;justify-content:center}
          .t .h{font-size:92px;margin:30px 0 64px}
          .row{display:flex;gap:30px;align-items:center;font-size:40px;font-weight:600;line-height:1.2;padding:28px 0;border-top:1.5px solid rgba(0,0,0,.12)}
          .card{right:110px;top:110px;bottom:110px;width:860px;border-radius:36px;overflow:hidden}""",
          f"<div class='abs t'><div class=eb>{c['eb1']}</div><div class=h>{c['h1']}</div>{rows}</div>"
          f"<div class='abs card'><img class=cv src='{uri(a1, p+'a1')}'></div>"), 2000, 2000, FIN / f'ojn27-aplus-{p}-1-benefits.jpg')

        # ---------- A+ 2: callout diagram ----------
        a2 = load(f'{p}-a2-callout'); ph = 1700; pw_ = int(a2.width * ph / a2.height); x0 = (2000 - pw_) // 2
        a2p = pad_to(a2.resize((pw_, ph), Image.LANCZOS), 2000 / ph)
        labels = ''
        for i, ((nm, role), y) in enumerate(zip(c['call'], c['cy'])):
            left = i % 2 == 0; top = 300 + int(y * ph) - 40
            side = f"left:70px;text-align:left" if left else f"right:70px;text-align:right"
            labels += f"<div class='abs lab' style='{side};top:{top}px'><b>{nm}</b><span>{role}</span></div>"
        render(pw, page(2000, 2000, c, f"""
          .plate{{left:0;top:300px;width:2000px;height:{ph}px}}
          .top{{left:0;right:0;top:100px;text-align:center}} .top .h{{font-size:96px;margin-top:20px}}
          .lab{{width:{x0 - 40}px;display:flex;flex-direction:column;gap:8px}}
          .lab b{{font-family:'Instrument Sans';font-size:36px;font-weight:600;letter-spacing:-.01em;line-height:1.1}}
          .lab span{{font-size:27px;color:{c['soft']};line-height:1.3}}""",
          f"<img class='abs plate' src='{uri(a2p, p+'a2')}' style='object-fit:cover'><div class='abs top'><div class=eb>{c['ebc']}</div><div class=h>{c['hc']}</div></div>{labels}"),
          2000, 2000, FIN / f'ojn27-aplus-{p}-2-ingredients.jpg')

        # ---------- A+ 3: how to use ----------
        a3 = load(f'{p}-a3-hand')
        st = ''.join(f"<div class=st><b>0{i+1}</b><span>{s}</span></div>" for i, s in enumerate(c['steps']))
        render(pw, page(2000, 2000, c, """
          .card{left:110px;top:110px;bottom:110px;width:900px;border-radius:36px;overflow:hidden}
          .t{left:1100px;right:130px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center}
          .t .h{font-size:100px;margin:30px 0 60px}
          .st{display:grid;grid-template-columns:110px 1fr;gap:10px;padding:34px 0;border-top:1.5px solid rgba(0,0,0,.12);font-size:38px;line-height:1.3;font-weight:500}
          .st b{font-family:'Instrument Sans';font-weight:500;font-size:60px;line-height:1;letter-spacing:-.03em}""",
          f"<div class='abs card'><img class=cv src='{uri(a3, p+'a3')}' style='object-position:50% 40%'></div>"
          f"<div class='abs t'><div class=eb>{c['ebh']}</div><div class=h>{c['hh']}</div>{st}</div>"), 2000, 2000, FIN / f'ojn27-aplus-{p}-3-howto.jpg')

        # ---------- A+ 4: ritual, band ----------
        a4 = load(f'{p}-a4-ritual')
        render(pw, page(2000, 2000, c, """
          .top{left:150px;right:150px;top:120px;height:440px;text-align:center} .top .h{font-size:100px;margin:24px 0 26px}
          .top p{font-size:36px;max-width:1150px;margin:0 auto;line-height:1.35;font-weight:500}
          .card{left:110px;right:110px;top:600px;bottom:110px;border-radius:36px;overflow:hidden}""",
          f"<div class='abs top'><div class=eb>{c['ebr']}</div><div class=h>{c['hr']}</div><p>{c['sr']}</p></div>"
          f"<div class='abs card'><img class=cv src='{uri(a4, p+'a4')}' style='object-position:50% 62%'></div>"), 2000, 2000, FIN / f'ojn27-aplus-{p}-4-ritual.jpg')

        # ---------- A+ 5: texture band ----------
        a5 = load(f'{p}-g6-ooze')
        render(pw, page(2000, 2000, c, """
          .top{left:150px;right:150px;top:120px;height:440px;text-align:center} .top .h{font-size:110px;margin:24px 0 26px}
          .top p{font-size:36px;max-width:1150px;margin:0 auto;line-height:1.35;font-weight:500}
          .card{left:110px;right:110px;top:560px;bottom:110px;border-radius:36px;overflow:hidden}""",
          f"<div class='abs top'><div class=eb>{c['ebt']}</div><div class=h>{c['ht']}</div><p>{c['st']}</p></div>"
          f"<div class='abs card'><img class=cv src='{uri(a5, p+'a5')}' style='object-position:50% 45%'></div>"), 2000, 2000, FIN / f'ojn27-aplus-{p}-5-texture.jpg')

    # ---------- A+ 6: the pair (both pages) ----------
    cb = load('combo-a6')
    for p, c in C.items():
        render(pw, page(2000, 2000, c, """
          .top{left:150px;right:150px;top:120px;height:440px;text-align:center} .top .h{font-size:100px;margin:24px 0 22px}
          .top p{font-size:36px;font-weight:500}
          .card{left:110px;right:110px;top:600px;bottom:110px;border-radius:36px;overflow:hidden}""",
          "<div class='abs top'><div class=eb>Complete your ritual</div><div class=h>By day, Aura.<br>By night, Bloom.</div>"
          "<p>One step in the morning, one at night.</p></div>"
          f"<div class='abs card'><img class=cv src='{uri(cb, 'combo')}' style='object-position:50% 50%'></div>"), 2000, 2000, FIN / f'ojn27-aplus-{p}-6-pair.jpg')

if __name__ == '__main__':
    with sync_playwright() as s:
        b = s.chromium.launch(); build(b); b.close()
