# E. Home showcase panels: desktop 1672x941 (bottle in the left third; right side dark for the site's white copy)
# and mobile 1086x1448 (bottle in the upper half; bottom blends exactly into the block's bg colour).
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comp import *

GEN = ROOT + 'out/_work/gen/'; OUT = ROOT + 'out/showcase/'; os.makedirs(OUT, exist_ok=True)
BG = {'aura': (0, 0, 0), 'bloom': (0x0b, 0x17, 0x33)}      # index.json showcase block "bg" (mobile copy background)
CFG = {
 # name: (plate, W, H, bottle scale, cx frac, base frac, mul, relight, shadow kw)
 'aura-desktop':  ('sc-aura-d', 1672, 941, 0.58, 0.215, 0.905, (0.30, 0.24, 0.18), dict(rim=0.5, top=0.4), dict(contact=1.0, ao=0.55, cast=0.30)),
 'aura-mobile':   ('sc-aura-m', 1086, 1448, 0.63, 0.50, 0.605, (0.30, 0.24, 0.18), dict(rim=0.5, top=0.4), dict(contact=1.0, ao=0.55, cast=0.30)),
 'bloom-desktop': ('sc-bloom-d', 1672, 941, 0.58, 0.225, 0.87, (0.15, 0.16, 0.20), None, dict(contact=1.0, ao=0.6, cast=0.28)),
 'bloom-mobile':  ('sc-bloom-m', 1086, 1448, 0.63, 0.47, 0.585, (0.15, 0.16, 0.20), None, dict(contact=1.0, ao=0.6, cast=0.28)),
}
def run(key):
    plate, W, H, s, cxf, bf, mul, rl, shk = CFG[key]; p = key.split('-')[0]
    bg, up = load_bg(GEN + plate + '.png', W, H)
    bott = load_cutout(p)
    if rl: bott = relight(bott, **rl)
    b = scale(bott, s); bi = base_info(b)
    base_y = int(round(bf * H)); x = int(round(cxf * W - bi['cx'])); y = base_y - bi['bottom']
    # light pool so the scene is lit like the bottle (bottle pixels are never graded)
    POOL = {'aura': (np.array([1.0, 0.78, 0.50]), 0.30), 'bloom': (np.array([0.62, 0.74, 1.0]), 0.20)}
    col, k = POOL[p]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    bcx, bcy, bh = x + bi['cx'], base_y - (bi['bottom'] - bi['top']) * 0.45, bi['bottom'] - bi['top']
    g = np.exp(-(((xx - bcx) / (bh * 0.55)) ** 2 + ((yy - bcy) / (bh * 0.75)) ** 2))
    g += 0.8 * np.exp(-(((xx - bcx) / (bh * 0.45)) ** 2 + ((yy - base_y) / (bh * 0.07)) ** 2))   # pool on the ledge
    g *= np.clip((W * 0.42 - xx) / (W * 0.08), 0, 1) if W > H else 1.0                    # never into the copy side
    bg = 1 - (1 - bg) * (1 - k * g[..., None] * col)                                         # screen
    kw = dict(cast_len=0.5, softness=1.0); kw.update(shk)
    sh = shadow_layers(H, W, x + bi['cx'], base_y, bi['width'], bi['foot'], a_scaled=b[..., 3], ox=x - int(bi['width'] * 0.45), oy=y, **kw)
    img = apply_shadow_mul(bg, sh, mul); img = paste(img, b, x, y)
    img = grain(img, 0.004, seed=31)
    if key.endswith('mobile'):
        # last 9% of rows ease into the exact block colour so the image joins the copy below without a seam
        c = np.array(BG[p], np.float32) / 255; yy = np.arange(H, dtype=np.float32)
        t = np.clip((yy - 0.91 * H) / (0.09 * H), 0, 1) ** 1.5
        img = img * (1 - t[:, None, None]) + c * t[:, None, None]
    q = save_jpg(img, OUT + key + '.jpg')
    print(key, (W, H), 'bottle', b.shape[1], 'x', b.shape[0], 'at x', x, 'top', y + bi['top'], 'base', base_y, 'q', q)
for k in (sys.argv[1:] or CFG): run(k)
