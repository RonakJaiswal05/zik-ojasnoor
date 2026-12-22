"""Rebuild Bloom A+ modules (2000x2000) from out17/build17.py layout, with real-bottle photos from out18/gen3.
Copy of build17 layout code, copy text unchanged. python build19.py"""
import pathlib, numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).resolve().parent
GEN = H.parent / 'out18' / 'gen3'; FIN = H / 'final'; TMP = H / '_tmp'
FIN.mkdir(exist_ok=True); TMP.mkdir(exist_ok=True)
def load(n): return Image.open(GEN / f'{n}.png').convert('RGB')
def pad_to(im, ratio):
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

def smooth1d(v, sig):
    k = np.exp(-0.5 * (np.arange(-3 * sig, 3 * sig + 1) / sig) ** 2); k /= k.sum()
    p = np.pad(v, ((3 * sig, 3 * sig), (0, 0)), mode='edge')
    return np.stack([np.convolve(p[:, i], k, mode='valid') for i in range(v.shape[1])], 1)
def rowbg(a, isbg, side, frac=0.12):
    h, w, _ = a.shape; n = max(20, int(frac * w)); sub = a[:, :n] if side == 'l' else a[:, w - n:]
    m = isbg(sub).astype(np.float32); cnt = m.sum(1); val = (sub * m[..., None]).sum(1) / np.maximum(cnt, 1)[:, None]
    ys = np.arange(h)
    def interp(val, ok): return val if ok.all() else np.stack([np.interp(ys, ys[ok], val[ok, i]) for i in range(3)], 1)
    cur = smooth1d(interp(val, cnt > 40), 60)
    for _ in range(3):  # refine: keep only pixels close to the current backdrop estimate
        m2 = m * (np.sqrt(((sub - cur[:, None]) ** 2).sum(-1)) < 12); c2 = m2.sum(1)
        v2 = (sub * m2[..., None]).sum(1) / np.maximum(c2, 1)[:, None]; cur = smooth1d(interp(v2, c2 > 50), 50)
    return cur
def blue(p): return (p[..., 2] > p[..., 0] + 6) & (p[..., 2] >= p[..., 1] - 4)
def near(ref, d=40): return lambda p: np.sqrt(((p - ref) ** 2).sum(-1)) < d
def anyp(p): return np.ones(p.shape[:2], bool)
def canvas_bg(W, H, items):
    """items: list of (a, x0, y0, isbg). Background rows from each image's left/right strips, blended across width."""
    cols = []
    for a, x0, y0, isbg in items:
        h = a.shape[0]; src = np.clip(np.arange(H) - y0, 0, h - 1)
        cols += [(x0, rowbg(a, isbg, 'l')[src]), (x0 + a.shape[1], rowbg(a, isbg, 'r')[src])]
    xs = np.array([c[0] for c in cols], np.float32); out = np.zeros((H, W, 3), np.float32)
    X = np.clip(np.arange(W), xs.min(), xs.max())
    for i in range(len(cols) - 1):
        xa, xb = xs[i], xs[i + 1]; sel = (X >= xa) & (X <= xb) if i == 0 else (X > xa) & (X <= xb)
        t = ((X[sel] - xa) / max(xb - xa, 1)); t = t * t * (3 - 2 * t)
        out[:, sel] = cols[i][1][:, None] * (1 - t[None, :, None]) + cols[i + 1][1][:, None] * t[None, :, None]
    return out
def paste(out, a, x0, y0, f=70):
    h, w, _ = a.shape; H, W, _ = out.shape
    my = np.ones(h, np.float32); mx = np.ones(w, np.float32); r = np.linspace(0, 1, f)
    if y0 > 0: my[:f] = np.minimum(my[:f], r)
    if y0 + h < H: my[-f:] = np.minimum(my[-f:], r[::-1])
    if x0 > 0: mx[:f] = np.minimum(mx[:f], r)
    if x0 + w < W: mx[-f:] = np.minimum(mx[-f:], r[::-1])
    m = (my[:, None] * mx[None, :])[..., None]
    out[y0:y0 + h, x0:x0 + w] = a * m + out[y0:y0 + h, x0:x0 + w] * (1 - m)
def fill(im, W, H, isbg, y0f=0.0, y1f=1.0, f=70):
    """Scale vertical band of im to height H, centre on W x H canvas, fill sides with smooth backdrop."""
    w, h = im.size; im = im.crop((0, int(y0f * h), w, int(y1f * h)))
    s = H / im.height; im = im.resize((int(im.width * s), H), Image.LANCZOS); a = np.asarray(im).astype(np.float32)
    x0 = (W - a.shape[1]) // 2; out = canvas_bg(W, H, [(a, x0, 0, isbg)]); paste(out, a, x0, 0, f)
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))
def bbox(a, isbg):
    m = ~isbg(a); ys = np.where(m.mean(1) > 0.02)[0]; xs = np.where(m.mean(0) > 0.02)[0]
    return xs[0], ys[0], xs[-1], ys[-1]

def band(im, y0, y1, ratio):
    """Crop vertical window [y0,y1] (fractions), then widen to ratio."""
    w, h = im.size; return pad_to(im.crop((0, int(y0 * h), w, int(y1 * h))), ratio)
c = dict(ink='#22304E', soft='#4E5E7E', bg='#E2ECF3', accent='#6F86A8',
   eb1='Tone Perfecting Serum · Evening', h1='Repair while<br>you sleep.',
   ben=['Deep overnight nourishment', 'Softens the appearance of fine expression lines', 'Plumps dehydration creases', 'Calms and comforts'],
   ebc='Four classical pillars of skin', hc='Built on the four pillars.',
   call=[('Edelweiss', 'Raksana · protective'), ('Shatavari', 'Rasayana · rejuvenating'),
         ('Liposomal centella', 'Vrana-Ropana · restorative'), ('Tulasi', 'Raktashodhana · purifying')],
   cy=[0.085, 0.075, 0.875, 0.86],
   ebh='The Lunar Ritual · Night', hh='How &amp; when<br>to use me.',
   steps=['As the last step at night, warm 3–4 drops between your palms.', 'Press them onto the face, then massage in slow upward strokes for a minute.', 'Leave it on overnight.'],
   ebr='Rātri Caryā', hr='What the day defends,<br>the night restores.', sr='Cooling herbs to settle the day’s heat, rejuvenating ones to feed the skin while you sleep.',
   ebt='The texture', ht='Rested, not coated.', st='A serum rather than a balm, so it does its work without leaving a film on the pillow.')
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
def pair():
    """Aura hero left, Bloom hero right, bottles matched in height on one soft day-to-night backdrop; 1780x1290."""
    W, Hh = 1780, 1290; BH = 900; base = Hh - 150; items = []
    for n, cx in (('aura-p01-hero', 445 + 40), ('bloom-p01-hero', 1335 - 40)):
        im = load(n); a0 = np.asarray(im).astype(np.float32); ref = np.median(a0[:40, :40].reshape(-1, 3), 0)
        isbg = near(ref, 30); x0b, y0b, x1b, y1b = bbox(a0, isbg); s = BH / (y1b - y0b)
        a = np.asarray(im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)).astype(np.float32)
        ox = int(cx - (x0b + x1b) / 2 * s); oy = int(base - y1b * s); print(n, 'bbox', x0b, y0b, x1b, y1b, 'scale', round(s, 3), 'at', ox, oy, a.shape)
        items.append((a, ox, oy, isbg))
    # crop images to canvas
    cl = []
    for a, ox, oy, isbg in items:
        h, w, _ = a.shape; l = max(0, -ox); t = max(0, -oy); r = min(w, W - ox); b = min(h, Hh - oy)
        cl.append((a[t:b, l:r], ox + l, oy + t, isbg))
    out = canvas_bg(W, Hh, cl)
    for a, ox, oy, _ in cl: paste(out, a, ox, oy, 180)
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))
def build(pw, P):
    p = 'bloom'
    a1 = load(P['1']); rows = ''.join(f"<div class=row><svg class=i viewBox='0 0 48 48'>{ICON[i]}</svg><span>{t}</span></div>" for i, t in enumerate(c['ben']))
    render(pw, page(2000, 2000, c, """
      .t{left:150px;top:0;bottom:0;width:820px;display:flex;flex-direction:column;justify-content:center}
      .t .h{font-size:92px;margin:30px 0 64px}
      .row{display:flex;gap:30px;align-items:center;font-size:40px;font-weight:600;line-height:1.2;padding:28px 0;border-top:1.5px solid rgba(0,0,0,.12)}
      .card{right:110px;top:110px;bottom:110px;width:860px;border-radius:36px;overflow:hidden}""",
      f"<div class='abs t'><div class=eb>{c['eb1']}</div><div class=h>{c['h1']}</div>{rows}</div>"
      f"<div class='abs card'><img class=cv src='{uri(a1, p+'a1')}'></div>"), 2000, 2000, FIN / f'ojn29-aplus-{p}-1-benefits.jpg')
    a2 = load(P['2']); ph = 1700; pw_ = int(a2.width * ph / a2.height); x0 = (2000 - pw_) // 2
    a2p = fill(a2, 2000, ph, blue); labels = ''
    for i, ((nm, role), y) in enumerate(zip(c['call'], P['cy'])):
        left = i % 2 == 0; top = 300 + int(y * ph) - 40
        side = "left:70px;text-align:left" if left else "right:70px;text-align:right"
        labels += f"<div class='abs lab' style='{side};top:{top}px'><b>{nm}</b><span>{role}</span></div>"
    render(pw, page(2000, 2000, c, f"""
      .plate{{left:0;top:300px;width:2000px;height:{ph}px}}
      .top{{left:0;right:0;top:100px;text-align:center}} .top .h{{font-size:96px;margin-top:20px}}
      .lab{{width:{x0 - 40}px;display:flex;flex-direction:column;gap:8px}}
      .lab b{{font-family:'Instrument Sans';font-size:36px;font-weight:600;letter-spacing:-.01em;line-height:1.1}}
      .lab span{{font-size:27px;color:{c['soft']};line-height:1.3}}""",
      f"<img class='abs plate' src='{uri(a2p, p+'a2')}' style='object-fit:cover'><div class='abs top'><div class=eb>{c['ebc']}</div><div class=h>{c['hc']}</div></div>{labels}"),
      2000, 2000, FIN / f'ojn29-aplus-{p}-2-ingredients.jpg')
    a3 = load(P['3']); st = ''.join(f"<div class=st><b>0{i+1}</b><span>{s}</span></div>" for i, s in enumerate(c['steps']))
    render(pw, page(2000, 2000, c, f"""
      .card{{left:110px;top:110px;bottom:110px;width:900px;border-radius:36px;overflow:hidden}}
      .t{{left:1100px;right:130px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center}}
      .t .h{{font-size:100px;margin:30px 0 60px}}
      .st{{display:grid;grid-template-columns:110px 1fr;gap:10px;padding:34px 0;border-top:1.5px solid rgba(0,0,0,.12);font-size:38px;line-height:1.3;font-weight:500}}
      .st b{{font-family:'Instrument Sans';font-weight:500;font-size:60px;line-height:1;letter-spacing:-.03em}}""",
      f"<div class='abs card'><img class=cv src='{uri(a3, p+'a3')}' style='object-position:{P['3pos']}'></div>"
      f"<div class='abs t'><div class=eb>{c['ebh']}</div><div class=h>{c['hh']}</div>{st}</div>"), 2000, 2000, FIN / f'ojn29-aplus-{p}-3-howto.jpg')
    a4 = fill(load(P['4']), 1780, 1290, anyp, *P['4band'], f=220)
    render(pw, page(2000, 2000, c, """
      .top{left:150px;right:150px;top:120px;height:440px;text-align:center} .top .h{font-size:100px;margin:24px 0 26px}
      .top p{font-size:36px;max-width:1150px;margin:0 auto;line-height:1.35;font-weight:500}
      .card{left:110px;right:110px;top:600px;bottom:110px;border-radius:36px;overflow:hidden}""",
      f"<div class='abs top'><div class=eb>{c['ebr']}</div><div class=h>{c['hr']}</div><p>{c['sr']}</p></div>"
      f"<div class='abs card'><img class=cv src='{uri(a4, p+'a4')}' style='object-position:50% 50%'></div>"), 2000, 2000, FIN / f'ojn29-aplus-{p}-4-ritual.jpg')
    a5 = fill(load(P['5']), 1780, 1330, blue, *P['5band'])
    render(pw, page(2000, 2000, c, """
      .top{left:150px;right:150px;top:120px;height:440px;text-align:center} .top .h{font-size:110px;margin:24px 0 26px}
      .top p{font-size:36px;max-width:1150px;margin:0 auto;line-height:1.35;font-weight:500}
      .card{left:110px;right:110px;top:560px;bottom:110px;border-radius:36px;overflow:hidden}""",
      f"<div class='abs top'><div class=eb>{c['ebt']}</div><div class=h>{c['ht']}</div><p>{c['st']}</p></div>"
      f"<div class='abs card'><img class=cv src='{uri(a5, p+'a5')}' style='object-position:50% 50%'></div>"), 2000, 2000, FIN / f'ojn29-aplus-{p}-5-texture.jpg')
    cb = pair()
    render(pw, page(2000, 2000, c, """
      .top{left:150px;right:150px;top:120px;height:440px;text-align:center} .top .h{font-size:100px;margin:24px 0 22px}
      .top p{font-size:36px;font-weight:500}
      .card{left:110px;right:110px;top:600px;bottom:110px;border-radius:36px;overflow:hidden}""",
      "<div class='abs top'><div class=eb>Complete your ritual</div><div class=h>By day, Aura.<br>By night, Bloom.</div>"
      "<p>One step in the morning, one at night.</p></div>"
      f"<div class='abs card'><img class=cv src='{uri(cb, 'combo')}' style='object-position:50% 50%'></div>"), 2000, 2000, FIN / f'ojn29-aplus-{p}-6-pair.jpg')
P = {'1': 'bloom-p01-hero', '2': 'bloom-p09-callout', 'cy': [0.085, 0.075, 0.875, 0.86],
     '3': 'bloom-p10-hand', '3pos': '50% 40%', '4': 'bloom-p08-lifestyle', '4band': (0.32, 1.0),
     '5': 'bloom-p07-texture', '5band': (0.0, 1.0)}
if __name__ == '__main__':
    with sync_playwright() as s:
        b = s.chromium.launch(); build(b, P); b.close()
