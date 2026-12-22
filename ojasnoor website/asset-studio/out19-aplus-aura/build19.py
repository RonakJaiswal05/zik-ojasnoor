"""Rebuild Aura A+ (ojn27 layout from out17/build17.py) with real-bottle photos from out18/gen3. Output: ojn29-aplus-aura-*.jpg"""
import pathlib, sys, numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(H.parent / 'out17'))
import build17 as B
G3 = H.parent / 'out18' / 'gen3'
FIN = H; B.TMP = H / '_tmp'; B.TMP.mkdir(exist_ok=True)
def L(n): return Image.open(G3 / f'{n}.png').convert('RGB')
c = B.C['aura']; page, uri, render, ICON = B.page, B.uri, B.render, B.ICON

def pad_bg(im, ratio):
    """Widen to ratio: side fill = per-row background colour (robust median of the image's own bg), heavy blur, feathered."""
    w, h = im.size; W = int(round(h * ratio)); a = np.asarray(im).astype(np.float32)
    l = (W - w) // 2; r = W - w - l
    # per-row bg: median of the 25% least-saturated pixels near both edges (excludes props)
    band = np.concatenate([a[:, :80], a[:, -80:]], 1)
    gbg = np.median(a[int(h*.35):int(h*.65)].reshape(-1, 3)[np.r_[0:1]] if False else np.concatenate([a[int(h*.35):int(h*.65), :60], a[int(h*.35):int(h*.65), -60:]], 1).reshape(-1, 3), 0)
    ok = np.linalg.norm(band - gbg, axis=2) < 22
    rows = np.full((h, 3), np.nan, np.float32)
    for y in range(h):
        if ok[y].sum() > 10: rows[y] = band[y][ok[y]].mean(0)
    idx = np.arange(h); good = ~np.isnan(rows[:, 0])
    for k in range(3): rows[:, k] = np.interp(idx, idx[good], rows[good, k])
    from scipy.ndimage import gaussian_filter1d
    rows = gaussian_filter1d(rows, 60, axis=0)
    sm = rows[:, None, :]
    big = np.concatenate([np.repeat(sm, l, 1), a, np.repeat(sm, r, 1)], 1)
    m = np.zeros(W, np.float32); f = 90
    m[l:l + w] = 1; m[l:l + f] = np.linspace(0, 1, f); m[l + w - f:l + w] = np.linspace(1, 0, f)
    fill = np.concatenate([np.repeat(sm, W, 1)], 1)
    out = big * m[None, :, None] + fill * (1 - m[None, :, None])
    return Image.fromarray(out.clip(0, 255).astype(np.uint8))

def zoom_out(im, k, anchor_y=0.93):
    w, h = im.size; a = np.asarray(im).astype(np.float32)
    lc, rc = a[:, :24].mean(1), a[:, -24:].mean(1); t = np.linspace(0, 1, w)[None, :, None]
    bg = Image.fromarray((lc[:, None] * (1 - t) + rc[:, None] * t).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(30))
    sm = im.resize((int(w * k), int(h * k)), Image.LANCZOS); f = 50
    mm = np.ones((sm.size[1], sm.size[0]), np.float32); ramp = np.linspace(0, 1, f)
    mm[:f] *= ramp[:, None]; mm[-f:] *= ramp[::-1][:, None]; mm[:, :f] *= ramp[None]; mm[:, -f:] *= ramp[::-1][None]
    m = Image.fromarray((mm * 255).astype(np.uint8))
    x = (w - sm.size[0]) // 2; y = int(anchor_y * h * (1 - k))
    out = bg.copy(); out.paste(sm, (x, y), m); return out

DUO = """.card{display:grid;grid-template-columns:1fr 1fr;gap:20px;background:transparent}
 .card .cell{border-radius:36px;overflow:hidden;height:100%}"""
def duo(a, b, pa='50% 50%', pb='50% 50%', na='x', nb='y'):
    return (f"<div class='abs card'><div class=cell><img class=cv src='{uri(a, na)}' style='object-position:{pa}'></div>"
            f"<div class=cell><img class=cv src='{uri(b, nb)}' style='object-position:{pb}'></div></div>")

def build(pw, only=None):
    p = 'aura'
    if not only or 1 in only:
        a1 = L('aura-p01-hero')
        rows = ''.join(f"<div class=row><svg class=i viewBox='0 0 48 48'>{ICON[i]}</svg><span>{t}</span></div>" for i, t in enumerate(c['ben']))
        render(pw, page(2000, 2000, c, """
          .t{left:150px;top:0;bottom:0;width:820px;display:flex;flex-direction:column;justify-content:center}
          .t .h{font-size:92px;margin:30px 0 64px}
          .row{display:flex;gap:30px;align-items:center;font-size:40px;font-weight:600;line-height:1.2;padding:28px 0;border-top:1.5px solid rgba(0,0,0,.12)}
          .card{right:110px;top:110px;bottom:110px;width:860px;border-radius:36px;overflow:hidden}""",
          f"<div class='abs t'><div class=eb>{c['eb1']}</div><div class=h>{c['h1']}</div>{rows}</div>"
          f"<div class='abs card'><img class=cv src='{uri(a1, 'a1')}'></div>"), 2000, 2000, FIN / 'ojn29-aplus-aura-1-benefits.jpg')
    if not only or 2 in only:
        a2 = L('aura-p09-callout'); ph = 1700; pw_ = int(a2.width * ph / a2.height); x0 = (2000 - pw_) // 2
        a2p = pad_bg(a2.resize((pw_, ph), Image.LANCZOS), 2000 / ph)
        labels = ''
        for i, ((nm, role), y) in enumerate(zip(c['call'], c['cy'])):
            left = i % 2 == 0; top = 300 + int(y * ph) - 40
            side = "left:70px;text-align:left" if left else "right:70px;text-align:right"
            labels += f"<div class='abs lab' style='{side};top:{top}px'><b>{nm}</b><span>{role}</span></div>"
        render(pw, page(2000, 2000, c, f"""
          .plate{{left:0;top:300px;width:2000px;height:{ph}px}}
          .top{{left:0;right:0;top:100px;text-align:center}} .top .h{{font-size:96px;margin-top:20px}}
          .lab{{width:{x0 - 40}px;display:flex;flex-direction:column;gap:8px}}
          .lab b{{font-family:'Instrument Sans';font-size:36px;font-weight:600;letter-spacing:-.01em;line-height:1.1}}
          .lab span{{font-size:27px;color:{c['soft']};line-height:1.3}}""",
          f"<img class='abs plate' src='{uri(a2p, 'a2')}' style='object-fit:cover'><div class='abs top'><div class=eb>{c['ebc']}</div><div class=h>{c['hc']}</div></div>{labels}"),
          2000, 2000, FIN / 'ojn29-aplus-aura-2-ingredients.jpg')
    if not only or 3 in only:
        a3 = L('aura-p04-model-apply')
        st = ''.join(f"<div class=st><b>0{i+1}</b><span>{s}</span></div>" for i, s in enumerate(c['steps']))
        render(pw, page(2000, 2000, c, """
          .card{left:110px;top:110px;bottom:110px;width:900px;border-radius:36px;overflow:hidden}
          .t{left:1100px;right:130px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center}
          .t .h{font-size:100px;margin:30px 0 60px}
          .st{display:grid;grid-template-columns:110px 1fr;gap:10px;padding:34px 0;border-top:1.5px solid rgba(0,0,0,.12);font-size:38px;line-height:1.3;font-weight:500}
          .st b{font-family:'Instrument Sans';font-weight:500;font-size:60px;line-height:1;letter-spacing:-.03em}""",
          f"<div class='abs card'><img class=cv src='{uri(a3, 'a3')}' style='object-position:88% 50%'></div>"
          f"<div class='abs t'><div class=eb>{c['ebh']}</div><div class=h>{c['hh']}</div>{st}</div>"), 2000, 2000, FIN / 'ojn29-aplus-aura-3-howto.jpg')
    if not only or 4 in only:
        render(pw, page(2000, 2000, c, """
          .top{left:150px;right:150px;top:120px;height:440px;text-align:center} .top .h{font-size:100px;margin:24px 0 26px}
          .top p{font-size:36px;max-width:1150px;margin:0 auto;line-height:1.35;font-weight:500}
          .card{left:110px;right:110px;top:600px;bottom:110px}""" + DUO,
          f"<div class='abs top'><div class=eb>{c['ebr']}</div><div class=h>{c['hr']}</div><p>{c['sr']}</p></div>"
          + duo(L('aura-p08-lifestyle'), L('aura-p03-model'), na='a4a', nb='a4b')), 2000, 2000, FIN / 'ojn29-aplus-aura-4-ritual.jpg')
    if not only or 5 in only:
        render(pw, page(2000, 2000, c, """
          .top{left:150px;right:150px;top:120px;height:440px;text-align:center} .top .h{font-size:110px;margin:24px 0 26px}
          .top p{font-size:36px;max-width:1150px;margin:0 auto;line-height:1.35;font-weight:500}
          .card{left:110px;right:110px;top:560px;bottom:110px}""" + DUO,
          f"<div class='abs top'><div class=eb>{c['ebt']}</div><div class=h>{c['ht']}</div><p>{c['st']}</p></div>"
          + duo(L('aura-p07-texture'), L('aura-p02-open'), na='a5a', nb='a5b')), 2000, 2000, FIN / 'ojn29-aplus-aura-5-texture.jpg')
    if not only or 6 in only:
        render(pw, page(2000, 2000, c, """
          .top{left:150px;right:150px;top:120px;height:440px;text-align:center} .top .h{font-size:100px;margin:24px 0 22px}
          .top p{font-size:36px;font-weight:500}
          .card{left:110px;right:110px;top:600px;bottom:110px}""" + DUO,
          "<div class='abs top'><div class=eb>Complete your ritual</div><div class=h>By day, Aura.<br>By night, Bloom.</div>"
          "<p>One step in the morning, one at night.</p></div>"
          + duo(L('aura-p01-hero'), zoom_out(L('bloom-p01-hero'), 0.88), na='a6a', nb='a6b')), 2000, 2000, FIN / 'ojn29-aplus-aura-6-pair.jpg')

if __name__ == '__main__':
    only = [int(x) for x in sys.argv[1:]] or None
    with sync_playwright() as s:
        b = s.chromium.launch(); build(b, only); b.close()
