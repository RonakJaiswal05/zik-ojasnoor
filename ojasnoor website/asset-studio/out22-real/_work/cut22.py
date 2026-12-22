# Cut the REAL bottles out of the opencap studio frames (dark charcoal paper). No AI anywhere.
# threshold -> GrabCut -> matte -> silhouette contour smoothed (light on the sides, stronger at the dark base where
# the bottle meets its own shadow on black paper) and re-rasterised with 4x supersampling -> lens-soft edge (0.6 px)
# -> edge colour decontaminated (interior colour extended into the outer 2 px) -> dark rim/base lifted a little.
# usage: python cut22.py [names]  -> cut/<name>.png (RGBA, cropped)
import os, sys, numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
OUT = os.path.join(HERE, 'cut'); os.makedirs(OUT, exist_ok=True)
FRAMES = {'aura_cap': 'oc-7429', 'aura_open': 'oc-7432', 'bloom_open': 'oc-7422', 'bloom_cap': 'oc-7428'}

def s2l(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def l2s(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)

def extend(img, m, sigma):
    m = m.astype(np.float32); out = np.zeros_like(img); done = np.zeros(m.shape, bool)
    acc = img * m[..., None]
    for s in (sigma, sigma * 2, sigma * 4, sigma * 8, sigma * 16):
        num = cv2.GaussianBlur(acc, (0, 0), s); den = cv2.GaussianBlur(m, (0, 0), s)
        ok = (den > 1e-3) & ~done
        out[ok] = num[ok] / den[ok, None]; done |= ok
    return out

def fill_holes(m):
    h, w = m.shape; ff = (m > 0).astype(np.uint8).copy(); mask = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(ff, mask, (0, 0), 2)
    return ff != 2

def largest(m):
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    return lbl == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])

def smooth_contour_alpha(m, sig_side=1.4, sig_base=12.0, base_frac=0.12, blur=0.6):
    cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cs, key=cv2.contourArea)[:, 0, :].astype(np.float64)
    ys = c[:, 1]; y0, y1 = ys.min(), ys.max(); yb = y1 - base_frac * (y1 - y0)
    n = len(c)
    # per-point sigma: strong near the base, light elsewhere; smooth with a circular gaussian per point
    sig = np.where(ys > yb, sig_side + (sig_base - sig_side) * np.clip((ys - yb) / (y1 - yb) * 2.5, 0, 1), sig_side)
    sig = np.convolve(np.r_[sig[-30:], sig, sig[:30]], np.ones(31) / 31, 'same')[30:-30]
    out = np.empty_like(c); K = int(3 * sig.max()) + 1; idx = np.arange(-K, K + 1)
    for i in range(n):
        w = np.exp(-0.5 * (idx / sig[i]) ** 2); w /= w.sum()
        out[i] = (c[(i + idx) % n] * w[:, None]).sum(0)
    S = 4
    big = np.zeros((m.shape[0] * S, m.shape[1] * S), np.uint8)
    cv2.fillPoly(big, [np.round((out + 0.5) * S * 16).astype(np.int32)], 255, lineType=cv2.LINE_AA, shift=4)
    a = cv2.resize(big, (m.shape[1], m.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return cv2.GaussianBlur(a, (0, 0), blur)

def symmetric_base(am):
    """The bottle is a body of revolution shot straight on, so its silhouette is left-right symmetric. The base's
    shadow side (left, away from the key) melts into the black paper and the matte loses it; the lit right side is
    clean. In the lower 22%: mirror the right half onto the left, and make the bottom arc fall monotonically from the
    centre outwards (front half of the elliptical footprint seen from slightly above)."""
    ys, xs = np.where(am > 0); top, bot = ys.min(), ys.max(); Hh = bot - top
    rows = range(int(top + 0.55 * Hh), int(top + 0.75 * Hh))
    axis = np.mean([(np.where(am[r])[0].min() + np.where(am[r])[0].max()) / 2 for r in rows])
    ax = int(round(axis)); z0 = int(top + 0.78 * Hh)
    out = am.copy()
    w = am.shape[1]
    for dx in range(0, w):
        xr, xl = ax + dx, ax - dx
        if xr >= w or xl < 0: break
        out[z0:, xl] = am[z0:, xr]; out[z0:, xr] = am[z0:, xr]
    # monotone bottom arc
    low = np.full(w, -1)
    for dx in range(0, w):
        xr = ax + dx
        if xr >= w: break
        col = np.where(out[z0:, xr] > 0)[0]
        low[dx] = z0 + col.max() if len(col) else -1
    mono = np.maximum.accumulate(low[::-1])[::-1]
    for dx in range(0, w):
        if mono[dx] < 0 or ax + dx >= w or ax - dx < 0: break
        out[z0:mono[dx] + 1, ax + dx] = 1; out[z0:mono[dx] + 1, ax - dx] = 1
    return out

def cut(name, frame):
    bgr = cv2.imread(os.path.join(ROOT, 'reference', 'opencap', frame + '.jpg'))
    img = bgr[..., ::-1].astype(np.float32) / 255
    Y = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32)
    m0 = fill_holes(largest(Y > 58))
    gc = np.full(Y.shape, cv2.GC_BGD, np.uint8)
    gc[cv2.dilate(m0.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0] = cv2.GC_PR_BGD
    gc[m0] = cv2.GC_PR_FGD
    gc[cv2.erode(m0.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0] = cv2.GC_FGD
    bg, fg = np.zeros((1, 65)), np.zeros((1, 65))
    cv2.grabCut(bgr, gc, None, bg, fg, 5, cv2.GC_INIT_WITH_MASK)
    m = fill_holes(largest((gc == 1) | (gc == 3)))
    # matte in a thin band -> 50% contour (sub-pixel position from the actual photo edge)
    mu = m.astype(np.uint8)
    inner = cv2.erode(mu, np.ones((7, 7), np.uint8)) > 0
    outer = cv2.dilate(mu, np.ones((9, 9), np.uint8)) == 0
    F = extend(img, inner, 2.0); B = extend(img, outer, 3.0); d = F - B
    a = np.clip(np.sum((img - B) * d, -1) / np.maximum(np.sum(d * d, -1), 1e-4), 0, 1)
    a[inner] = 1; a[outer] = 0
    ys0, _ = np.where(m); top0, bot0 = ys0.min(), ys0.max()
    upper = (np.arange(Y.shape[0]) < top0 + 0.75 * (bot0 - top0))[:, None]
    a[(~inner) & (Y / 255 < 0.30) & upper] = 0               # dark specks (pump stem gap etc.), not at the base
    am = cv2.morphologyEx((a > 0.5).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    am = fill_holes(largest(am)).astype(np.uint8)
    am = symmetric_base(am)
    alpha = smooth_contour_alpha(am)
    alpha = np.clip((alpha - 0.04) / 0.96, 0, 1)              # hair of a choke: no paper-coloured halo
    core = cv2.erode((alpha > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
    Fc = extend(img, core, 1.5)
    col = np.where(core[..., None], img, Fc)
    # rim + base lift (linear light): edges and base went dark because the studio around them is black
    solid = (alpha > 0.5).astype(np.uint8)
    dist = cv2.distanceTransform(solid, cv2.DIST_L2, 5)
    ysx, xsx = np.where(solid > 0); W = xsx.max() - xsx.min(); H = ysx.max() - ysx.min(); ybot = ysx.max()
    t = np.clip(1 - dist / (0.055 * W), 0, 1) ** 2
    yy = np.arange(img.shape[0])[:, None].astype(np.float32)
    tb = np.clip((yy - (ybot - 0.10 * H)) / (0.10 * H), 0, 1) ** 1.5
    col = l2s(s2l(col) * (1 + 0.28 * t + 0.10 * tb)[..., None])
    ys, xs = np.where(alpha > 0.003); pad = 6
    y0, y1, x0, x1 = ys.min() - pad, ys.max() + pad + 1, xs.min() - pad, xs.max() + pad + 1
    rgba = np.dstack([col, alpha])[y0:y1, x0:x1]
    Image.fromarray((np.clip(rgba, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name + '.png'))
    # unlifted version for colour measurement against the reference (same pixels, no rim/base lift)
    raw = np.dstack([np.where(core[..., None], img, Fc), alpha])[y0:y1, x0:x1]
    Image.fromarray((np.clip(raw, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name + '_raw.png'))
    print(name, frame, 'crop', (int(x0), int(y0), int(x1), int(y1)), 'size', rgba.shape[1], 'x', rgba.shape[0])

if __name__ == '__main__':
    for k, v in FRAMES.items():
        if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
        cut(k, v)
