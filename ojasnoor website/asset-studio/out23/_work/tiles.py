"""Benefit + ingredient tiles: python plate (real bottles, client ingredient photos, real Ritu frames)
+ HTML type layer (Instrument Sans / Nunito) rendered by Playwright at 1600x2000."""
import sys, os, json, html as H_
from kit import *
from prod import WORLD
from vivid import VW, world as vworld
PAPER = {'aura': '#F6E6C8', 'bloom': '#C4E0E9'}
def bg(w, horizon=0.74): return vworld(w, min(0.92, horizon - 0.04))
def flat(w, col=None):
    c = canvas(col or w['paper']); c = pool(c, 0.70, 0.25, 0.75, 1.10); c = paper(c, 0.016, seed=11); return vignette(c, 0.12)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..')
ING = os.path.join(OUT, '_ing'); RITU = os.path.join(ROOT, 'reference', 'ugc-ritu')
INK = {'aura': '#5E3219', 'bloom': '#1B4757'}
SUB = {'aura': 'rgba(94,50,25,.80)', 'bloom': 'rgba(27,71,87,.82)'}

def photo(path, d_w, d_h, crop=None, cool=0.0):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    s = max(d_w / im.width, d_h / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    l, t = (im.width - d_w) // 2, (im.height - d_h) // 2
    a = s2l(np.array(im.crop((l, t, l + d_w, t + d_h))))
    if cool: a = a * np.array([1 - 0.05 * cool, 1.0, 1 + 0.07 * cool], np.float32)
    return a.astype(np.float32)

def inset(c, path, cx, cy, w, h=None, shape='circle', cool=0.0, shadow=0.22, crop=None):
    h = h or w; p = photo(path, w, h, crop, cool)
    m = np.zeros((h, w), np.float32)
    if shape == 'circle': cv2.ellipse(m, (w // 2, h // 2), (w // 2 - 1, h // 2 - 1), 0, 0, 360, 1, -1, cv2.LINE_AA)
    elif shape == 'arch':
        cv2.rectangle(m, (0, w // 2), (w - 1, h - 1), 1, -1); cv2.circle(m, (w // 2, w // 2), w // 2 - 1, 1, -1, cv2.LINE_AA)
    else: m[:] = 1
    m = cv2.GaussianBlur(m, (0, 0), 0.7)
    A = np.zeros((H, W), np.float32); R = np.zeros((H, W, 3), np.float32)
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    A[ya:yb, xa:xb] = m[ya - y0:yb - y0, xa - x0:xb - x0]; R[ya:yb, xa:xb] = p[ya - y0:yb - y0, xa - x0:xb - x0]
    if shadow: c = drop(c, A, -14, 18, 26, shadow)
    return c * (1 - A[..., None]) + R * A[..., None]

def esc(s): return H_.escape(s).replace('**', '')
def bold(s):  # **x** -> <b>x</b>
    parts = s.split('**'); return ''.join(('<b>%s</b>' % H_.escape(p)) if i % 2 else H_.escape(p) for i, p in enumerate(parts))

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1600px;height:2000px;overflow:hidden}
body{position:relative;font-family:'Nunito',sans-serif;color:var(--ink);-webkit-font-smoothing:antialiased}
.plate{position:absolute;inset:0;width:1600px;height:2000px}
.t{position:absolute}
.h{font-family:'Instrument Sans',sans-serif;font-weight:600;letter-spacing:-.035em;line-height:.94;text-wrap:balance}
.k{font-family:'Instrument Sans',sans-serif;font-weight:600;font-size:30px;letter-spacing:.14em;text-transform:uppercase;color:var(--sub)}
.p{font-size:40px;line-height:1.28;color:var(--sub);text-wrap:pretty}
.p b{color:var(--ink);font-weight:800}
ul.b{list-style:none}
ul.b li{font-size:42px;line-height:1.2;color:var(--sub);padding:0 0 30px 34px;position:relative;text-wrap:pretty}
ul.b li b{color:var(--ink);font-weight:800}
ul.b li:before{content:'';position:absolute;left:0;top:.48em;width:12px;height:12px;border-radius:50%;border:2.5px solid var(--ink)}
.n{font-family:'Instrument Sans',sans-serif;font-weight:600;font-size:34px;color:var(--ink);letter-spacing:-.01em}
.lab{font-family:'Instrument Sans',sans-serif;font-weight:600;font-size:36px;color:var(--ink);letter-spacing:-.015em;line-height:1.05}
.lab small{display:block;font-family:'Nunito';font-weight:500;font-size:27px;letter-spacing:0;color:var(--sub);margin-top:8px;line-height:1.25}
.q{font-family:'Instrument Sans',sans-serif;font-weight:500;font-style:italic;letter-spacing:-.02em;line-height:1.08}
.rule{position:absolute;background:var(--ink);opacity:.55}
.inv{color:#FBF8F4}.inv .p,.inv.p{color:rgba(251,248,244,.9)}
"""
def page(plate, ink, sub, body):
    return f"""<!doctype html><html><head><meta charset=utf-8>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:ital,wght@0,400..700;1,400..700&family=Nunito:wght@400..800&display=block" rel="stylesheet">
<style>{CSS}:root{{--ink:{ink};--sub:{sub}}}</style></head><body>
<img class=plate src="{os.path.basename(plate)}">{body}</body></html>"""

def T(x, y, w, cls, inner, extra=''):
    return f'<div class="t {cls}" style="left:{x}px;top:{y}px;width:{w}px;{extra}">{inner}</div>'

def line(x1, y1, x2, y2, t=2):
    import math as m
    L = m.hypot(x2 - x1, y2 - y1); a = m.degrees(m.atan2(y2 - y1, x2 - x1))
    return f'<div class=rule style="left:{x1}px;top:{y1}px;width:{L}px;height:{t}px;transform-origin:0 0;transform:rotate({a}deg)"></div>'

# ------------------------------------------------------------------ copy (verbatim from live PDP templates)
COPY = {
 'aura': dict(
   hero='Morning Glow Hero', name='Oja Timeless Aura', kind='Firming Radiance Serum · Morning',
   ben=['**Brightens** dull-looking skin', '**Restores** even-toned radiance', '**Targets** the look of marks and blotchiness', '**Imparts** complexion clarity'],
   ben_plain=['Brightens dull-looking skin', 'Restores even-toned radiance', 'Targets the look of marks and blotchiness', 'Imparts complexion clarity'],
   short='The glow of a classical face oil, in a serum as light as water.',
   tag='Ayurveda, without the oiliness.', tag2='The glow of an oil, the lightness of water.',
   every='on every complexion, whether dusky, wheatish or fair',
   how_h='Morning, 2–3 pumps.', how=['Press 2–3 pumps into clean, slightly damp skin.', 'Gently sweep outward from the centre of the face.', 'Always follow with sunscreen.'],
   inci='Haridra (Turmeric) · Mandukaparni (Centella) · Aloesin · Khadira · Asana · Kumari (Aloe) · Tetrahydrocurcumin · Liposomal centella · Liposomal hyaluronic acid · Bio-mimetic peptides',
   tiles=[('Turmeric, as tetrahydrocurcumin', 'Varnya. A colourless, non-staining form of turmeric that helps restore clarity and an even-toned glow.', 'AC-01_Tetrahydrocurcumin'),
          ('Khadira + Asana', 'Asanadi Gana. Twin herbs from the Astanga Hrdaya: a cooling defence against light and environmental stress.', 'BT-05_Khadira'),
          ('Aloesin', 'Targets the look of uneven tone and the marks left behind by warmth and flushing.', 'AC-03_Aloesin'),
          ('Centella (Mandukaparni)', 'Vayahsthapana. Used in three forms to soothe the skin and strengthen its barrier.', 'BT-02_Mandukaparni')],
   botan=[('Haridra', 'BT-03_Haridra'), ('Mandukaparni', 'BT-02_Mandukaparni'), ('Khadira', 'BT-05_Khadira'), ('Asana', 'BT-06_Asana'), ('Kumari', 'BT-04_Kumari')],
   clin=[('Tetrahydrocurcumin', 'AC-01_Tetrahydrocurcumin'), ('Aloesin', 'AC-03_Aloesin'), ('Liposomal centella', 'AC-02_Liposomal-Centella'), ('Liposomal hyaluronic acid', 'AC-04_Liposomal-Hyaluronic-Acid'), ('Bio-mimetic peptides', 'AC-05_Biomimetic-Peptides')],
   quote='“A single herb is a solo instrument; a synergistic blend is a complete orchestra.”',
   story_h='Ten complexion herbs.', story='Timeless Aura gathers ten complexion herbs from the Eladi tradition, with colourless turmeric for clarity.',
   pair='By day, Aura. By night, Bloom.'),
 'bloom': dict(
   hero='Night Repair Hero', name='Oja Midnight Bloom', kind='Tone Perfecting Serum · Evening',
   ben=['**Wake** to rested, smoother-looking skin', '**Softens** the look of fine expression lines', '**Plumps** dehydration creases', '**Calms** skin and settles congestion'],
   ben_plain=['Wake to rested, smoother-looking skin', 'Softens the look of fine expression lines', 'Plumps dehydration creases', 'Calms skin and settles congestion'],
   short='Midnight Bloom feeds the skin’s deepest layers while you sleep, in a water-light base.',
   tag='Repair while you sleep.', tag2='Wake up to skin that looks like yours, only brighter.',
   every='You wake to skin that feels plumper and softer, and looks rested.',
   how_h='The Lunar Ritual.', how=['As the last step at night, warm 3–4 drops between your palms.', 'Press them onto the face.', 'Massage in slow upward strokes for one minute. Leave it on overnight.'],
   inci='Edelweiss · Bio-mimetic peptides · Liposomal centella · Kumari (Aloe) · Mandukaparni · Haridra',
   tiles=[('Edelweiss', 'Shields against the look of environmental stress while the skin is at rest.', 'AC-08_Edelweiss'),
          ('Bio-mimetic peptides', 'Support the look of firmness through the night-time repair window.', 'AC-05_Biomimetic-Peptides'),
          ('Liposomal centella', 'Carried deeper to soothe and help restore a calm, even complexion.', 'AC-02_Liposomal-Centella'),
          ('Kumari (Aloe)', 'Cooling and Pitta-Samaka, it takes the heat out of reactive skin.', 'BT-04_Kumari')],
   botan=[('Edelweiss', 'AC-08_Edelweiss'), ('Kumari', 'BT-04_Kumari'), ('Mandukaparni', 'BT-02_Mandukaparni'), ('Haridra', 'BT-03_Haridra')],
   clin=[('Bio-mimetic peptides', 'AC-05_Biomimetic-Peptides'), ('Liposomal centella', 'AC-02_Liposomal-Centella')],
   quote='“What the day defends, the night restores.”',
   story_h='While you rest.', story='Night, ruled by the cooling Soma, is when Ayurveda places Prasadana (purification) and Posana (deep nourishment).',
   pair='By day, Aura. By night, Bloom.'),
}
def ip(n): return os.path.join(ING, n + '.png')

# ------------------------------------------------------------------ tiles
def tile(p, kind, k):
    w = dict(WORLD[p], **VW[p]); w['paper'] = PAPER[p]; G = w['gain']; C = COPY[p]; cap, opn, face = w['cap'], w['opn'], w['face']
    cool = 0.8 if p == 'bloom' else 0.0
    other = 'bloom' if p == 'aura' else 'aura'
    B = []  # html blocks
    if kind == 'b':
        if k == 1:
            c = bg(w, 0.82); c = floating(c, cap, 1130, 1260, 1080, -14, floor_y=1880, shadow=0.26, gain=G)
            B += [T(110, 130, 1100, 'k', esc(C['kind'])), T(104, 190, 900, 'h', esc(C['hero']), 'font-size:150px'),
                  T(110, 660, 620, '', '<ul class=b>' + ''.join(f'<li>{bold(x)}</li>' for x in C['ben']) + '</ul>')]
        elif k == 2:
            c = bg(w, 0.9)
            src = 'ritu-10.jpg' if p == 'aura' else 'ritu-15.jpg'
            crop = (0, 120, 1080, 1470) if p == 'aura' else (0, 60, 1080, 1410)
            c = inset(c, os.path.join(RITU, src), 800, 610, 1600, 1220, 'rect', 0, 0, crop=crop)
            if p == 'bloom': c = standing(c, cap, 1330, 1900, 560, 0, shadow=0.3, gain=G)
            B += [T(110, 1300, 1100, 'h', esc(C['tag2']), 'font-size:88px'),
                  T(110, 1560, 1250 if p == 'aura' else 1000, '', '<ul class=b style="columns:2;column-gap:60px">' + ''.join(f'<li>{bold(x)}</li>' for x in C['ben']) + '</ul>')]
        elif 3 <= k <= 6:
            i = k - 3; txt = C['ben_plain'][i]
            if i == 0:
                c = bg(w, 0.72); R, A = layer(cap, 760, 1530, 1060, 90, G)
                c = cast(c, A, 1530 + 246, kx=0.4, ky=0.06, opacity=0.32); c = ellipse_shadow(c, 760, 1774, 540, 14, 8, 0.55); c = integrate(c, R, A)
                c = standing(c, face, 1390, 1776, 240, 0, shadow=0.3, contact=0.5, gain=G)
            elif i == 1:
                c = bg(w, 0.86); c = standing(c, cap, 1300, 1560, 640, 0, shadow=0.3, blur=8, gain=G); c = standing(c, cap, 1010, 1700, 860, 0, shadow=0.34, blur=3, gain=G); c = standing(c, cap, 640, 1900, 1080, 0, shadow=0.38, gain=G)
            elif i == 2:
                c = bg(w, 0.9); c = floating(c, opn, 480, 1300, 760, 26, gain=G); c = floating(c, cap, 1110, 1430, 840, -22, gain=G); c = floating(c, face, 760, 1800, 230, 0, gain=G)
            else:
                c = bg(w, 0.97); c = floating(c, cap, 1040, 1420, 1500, -10, gain=G)
            B += [T(110, 140, 1380, '', f'<div class=h style="font-size:132px">{esc(txt)}</div><div class=p style="margin-top:34px">{esc(C["name"] + " · " + C["kind"].split(" · ")[0])}</div>')]
        elif k == 7:
            c = bg(w, 0.84); c = standing(c, opn, 800, 1640, 980, 0, shadow=0.38, gain=G)
            pos = [(110, 640), (1060, 640), (110, 1180), (1060, 1180)]
            B += [T(110, 120, 1380, 'h', 'Power in a pump', 'font-size:140px;text-align:center')]
            for (x, y), t, n in zip(pos, C['ben_plain'], ['01', '02', '03', '04']):
                B += [T(x, y, 430, 'lab', f'<span class=n style="display:block;margin-bottom:14px">{n}</span>{esc(t)}')]
        elif k == 8:
            c = flat(w); c = smear(c, [(220, 1500), (620, 1180), (1050, 980), (1380, 900)], 230, w['cream'], seed=4)
            for (x, y, r) in [(1280, 1240, 40), (1380, 1330, 22), (420, 1760, 30)]: c = drop_bead(c, x, y, r, w['cream'])
            c = lying_td(c, opn, 1040, 1620, 820, 62, gain=G)
            B += [T(110, 140, 1300, 'h', esc(C['tag']), 'font-size:132px'), T(116, 470, 900, 'p', esc(C['short'] if p == 'aura' else C['tag2']))]
        elif k == 9:
            c = bg(w, 0.8); c = standing(c, opn, 1170, 1720, 1020, 0, shadow=0.38, gain=G)
            B += [T(110, 130, 1380, 'h', esc(C['how_h']), 'font-size:140px')]
            for i, s in enumerate(C['how']):
                B += [T(110, 560 + i * 330, 640, '', f'<div class=n style="font-size:64px;margin-bottom:12px">0{i + 1}</div><div class=p>{esc(s)}</div>')]
        elif k == 10:
            c = canvas('#000000')
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); t = np.clip((xx - 0.18 * (yy - H / 2) - W / 2) / 6 + 0.5, 0, 1)[..., None]
            ca = vworld(VW['aura'], 0.84); cb = vworld(VW['bloom'], 0.84)
            c = ca * (1 - t) + cb * t; c = vignette(paper(c, 0.008), 0.08)
            c = standing(c, 'aura_cap', 470, 1780, 1060, 0, shadow=0.36, gain=WORLD['aura']['gain'])
            c = standing(c, 'bloom_cap', 1130, 1780, 1060, 0, shadow=0.36, gain=WORLD['bloom']['gain'])
            B += [T(110, 140, 1380, 'h', esc(C['pair']), 'font-size:128px;text-align:center'),
                  T(110, 470, 560, 'lab', 'Morning<small>' + esc(COPY['aura']['ben_plain'][0]) + '</small>', 'text-align:center'),
                  T(930, 470, 560, 'lab', 'Night<small>' + esc(COPY['bloom']['ben_plain'][0]) + '</small>', 'text-align:center')]
    else:  # ingredient tiles
        T4 = C['tiles']
        if k == 1:
            c = bg(w, 0.9); c = floating(c, cap, 1180, 1320, 1100, 24, gain=G)
            names = [x.strip() for x in C['inci'].split('·')]
            B += [T(110, 130, 1300, 'h', 'Key ingredients', 'font-size:140px'),
                  T(110, 400, 640, '', '<ul class=b>' + ''.join(f'<li><b>{esc(n)}</b></li>' for n in names) + '</ul>', 'font-size:0'),
                  T(110, 1840, 1100, 'p', 'The full INCI list publishes once formulation signs it off.', 'font-size:26px')]
        elif k == 2:
            c = bg(w, 0.86); c = standing(c, cap, 800, 1560, 900, 0, shadow=0.35, gain=G)
            spots = [(300, 620), (1300, 620), (300, 1420), (1300, 1420)]
            for (x, y), (nm, tx, img) in zip(spots, T4): c = inset(c, ip(img), x, y, 330, cool=cool)
            B += [T(110, 110, 1380, 'h', 'Inside every drop.', 'font-size:120px;text-align:center')]
            for (x, y), (nm, tx, img) in zip(spots, T4):
                ly = y + 190; B += [T(x - 230, ly, 460, 'lab', esc(nm), 'text-align:center;font-size:32px')]
            B += [line(470, 640, 640, 900), line(1130, 640, 960, 900), line(470, 1420, 640, 1300), line(1130, 1420, 960, 1300)]
        elif 3 <= k <= 6:
            nm, tx, img = T4[k - 3]
            c = bg(w, 0.9)
            c = inset(c, ip(img), 800, 1250, 1120, 1240, 'arch', cool=cool, shadow=0.18)
            c = standing(c, cap if k % 2 else opn, 1270, 1900, 760, 0, shadow=0.32, gain=G)
            B += [T(110, 110, 1380, 'h', esc(nm), 'font-size:' + ('112px' if len(nm) > 22 else '140px')),
                  T(116, 110 + (250 if len(nm) > 22 else 170), 1150, 'p', bold('**' + tx.split('. ')[0] + '.** ' + '. '.join(tx.split('. ')[1:])) if '. ' in tx and len(tx.split('. ')[0]) < 16 else esc(tx))]
        elif k == 7:
            c = bg(w, 0.92)
            L, R_ = C['botan'], C['clin']
            for i, (nm, img) in enumerate(L): c = inset(c, ip(img), 300, 600 + i * 270, 210, cool=cool, shadow=0.15)
            for i, (nm, img) in enumerate(R_): c = inset(c, ip(img), 1300, 600 + i * 270, 210, cool=cool, shadow=0.15)
            B += [f'<div class=rule style="left:799px;top:470px;width:2px;height:{len(max(L, R_, key=len)) * 270 + 60}px"></div>']
            B += [T(110, 110, 1380, 'h', 'The ayurvedic-clinical synergy', 'font-size:96px;text-align:center'),
                  T(110, 360, 400, 'k', 'Botanicals', 'text-align:center'), T(1100, 360, 400, 'k', 'Clinical actives', 'text-align:center')]
            for i, (nm, img) in enumerate(L): B += [T(440, 600 + i * 270 - 22, 330, 'lab', esc(nm), 'font-size:34px')]
            for i, (nm, img) in enumerate(R_): B += [T(830, 600 + i * 270 - 22, 330, 'lab', esc(nm), 'font-size:34px;text-align:right')]
        elif k == 8:
            c = bg(w, 0.88); c = standing(c, cap, 800, 1700, 860, 0, shadow=0.35, gain=G)
            ring = (C['botan'] + C['clin'])[:6]
            import math as m
            for i, (nm, img) in enumerate(ring):
                a = m.radians(200 + i * (140 / max(1, len(ring) - 1)))
                c = inset(c, ip(img), 800 + 640 * m.cos(a) * 0.95, 1240 + 560 * m.sin(a), 230, cool=cool, shadow=0.15)
            B += [T(160, 1820, 1280, 'q', esc(C['quote']), 'font-size:52px;text-align:center')]
        elif k == 9:
            c = bg(w, 0.95)
            g = (C['botan'] + C['clin'])[:6]
            for i, (nm, img) in enumerate(g):
                x = 330 + (i % 3) * 470; y = 520 + (i // 3) * 560
                c = inset(c, ip(img), x, y, 400, 400, 'rect', cool=cool, shadow=0.14)
            c = floating(c, cap, 800, 1690, 620, -12, gain=G)
            B += [T(110, 110, 1380, 'h', 'What goes inside.', 'font-size:128px;text-align:center')]
            for i, (nm, img) in enumerate(g):
                x = 330 + (i % 3) * 470; y = 520 + (i // 3) * 560
                B += [T(x - 210, y + 220, 420, 'lab', esc(nm), 'text-align:center;font-size:30px')]
        elif k == 10:
            c = bg(w, 0.9)
            big = 'BT-03_Haridra' if p == 'aura' else 'AC-08_Edelweiss'
            c = inset(c, ip(big), 800, 520, 1600, 1040, 'rect', cool=cool, shadow=0)
            c = standing(c, cap, 1180, 1880, 820, 0, shadow=0.34, gain=G)
            B += [T(110, 1110, 900, '', f'<div class=h style="font-size:120px">{esc(C["story_h"])}</div><div class=p style="margin-top:30px;max-width:760px">{esc(C["story"])}</div>')]
    return c, B

def render_all(jobs):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={'width': 1600, 'height': 2000})
        for (htmlf, outf) in jobs:
            pg.goto('file:///' + htmlf.replace('\\', '/')); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(250)
            pg.screenshot(path=outf, type='jpeg', quality=92); print('shot', os.path.basename(outf))
        br.close()

if __name__ == '__main__':
    p, kind = sys.argv[1], sys.argv[2]; ks = list(map(int, sys.argv[3:]))
    pdir = os.path.join(HERE, 'plates'); os.makedirs(pdir, exist_ok=True)
    fold = os.path.join(OUT, 'benefits' if kind == 'b' else 'ingredients'); os.makedirs(fold, exist_ok=True)
    jobs = []
    for k in ks:
        c, B = tile(p, kind, k)
        name = f'{p}-{kind}{k:02d}'
        plate = os.path.join(pdir, name + '.jpg'); save(c, plate)
        hf = os.path.join(pdir, name + '.html'); open(hf, 'w', encoding='utf8').write(page(plate, INK[p], SUB[p], ''.join(B)))
        jobs.append((hf, os.path.join(fold, name + '.jpg')))
    render_all(jobs)
