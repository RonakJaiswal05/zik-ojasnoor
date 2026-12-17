# F. Product cards 1600x2000: real cut-out bottle centred on the product's site tint, soft shadow.
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comp import *

W, H = 1600, 2000
TINT = {'aura': '#DBE7E8', 'bloom': '#E8CDC4'}   # site stage tints (base.css --mist / --blush; index.json)
def hexrgb(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255

for p, stage in [(p, st) for p in (sys.argv[1:] or ['aura', 'bloom']) for st in (False, True)]:
    t = hexrgb(TINT[p]) if not stage else np.ones(3, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # soft key from the right, as in the shoot: gentle lift behind/right of the bottle, exact tint at the frame edges
    r = np.sqrt(((xx - W * 0.56) / (W * 0.62)) ** 2 + ((yy - H * 0.44) / (H * 0.55)) ** 2)
    lift = np.clip(1 - r, 0, 1) ** 2 * 0.045
    edge = np.minimum.reduce([xx, W - 1 - xx, yy, H - 1 - yy]) / 120.0
    lift *= np.clip(edge, 0, 1)
    bg = np.clip(t[None, None] * (1 + lift[..., None]) + lift[..., None] * 0.02, 0, 1)
    if stage: bg = np.ones((H, W, 3), np.float32)          # pure #FFFFFF for the multiply stage (banner_product)
    # faint floor: very slightly deeper tone under the bottle to ground it
    floor = np.clip((yy - H * 0.80) / (H * 0.2), 0, 1) * 0.0
    bott = bottle(p)                                  # Aura: rim softening + luminance-only fill light
    s = 1.0
    b = scale(bott, s)
    bi = base_info(b)
    bh = b.shape[0]
    base_y = 1560                                      # verifier: 1.0x, centred, base ~y1560
    x = int(round(W / 2 - bi['cx'])); y = int(base_y - bi['bottom'])
    cx = x + bi['cx']
    # shadows (light from the right -> cast falls left/back)
    al_full = np.zeros((H, W), np.float32)
    sh = shadow_layers(H, W, cx, base_y, bi['width'], bi['foot'], a_scaled=b[..., 3], ox=x - int(bi['width'] * 0.45), oy=y,
                       contact=0.85, ao=0.42, cast=0.18, cast_len=0.5, softness=1.0)
    shade = t * np.array([0.55, 0.55, 0.58]) if p == 'aura' else t * np.array([0.58, 0.50, 0.50])
    if stage: shade = np.array([0.56, 0.56, 0.56], np.float32)      # neutral grey shadow on white
    img = apply_shadow(bg, sh, tint=shade)
    img = paste(img, b, x, y)
    if not stage: img = grain(img, 0.004, seed=7 if p == 'aura' else 9)
    os.makedirs(ROOT + 'out/cards', exist_ok=True)
    fn = ROOT + 'out/cards/%s-card%s.jpg' % (p, '-stage' if stage else '')
    q = save_jpg(img, fn)
    print(p, 'scale', s, 'bottle px', b.shape[1], 'x', b.shape[0], 'top', y + bi['top'], 'base', base_y, 'q', q,
          'bytes', os.path.getsize(fn), 'stage' if stage else 'tint')
