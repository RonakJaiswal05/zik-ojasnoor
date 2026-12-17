# Label repair for generated bottles (SPEC 1, rule 3): put the REAL printed label from the shoot onto a
# generated bottle, relit by the scene. Steps:
#   1. SIFT match the real cut-out against the generated image -> similarity transform (RANSAC).
#   2. Real ink layer = cut-out / its own plastic shading (ink is <1, the pale sub-line is >1, plain plastic = 1).
#   3. Generated plastic shading = generated pixels with their (model-drawn) ink closed away, smoothed.
#   4. Result in the label area = generated plastic shading x real ink layer; feathered into the original.
# usage: python labelfix.py <aura|bloom> <generated.png> <out.png> [debug.png]
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comp import load_cutout, label_box
from PIL import Image

def plastic(img, k):
    """Shading of the plastic with the print removed (morphological closing per channel, then blur)."""
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    c = np.stack([cv2.morphologyEx(img[..., i], cv2.MORPH_CLOSE, ker) for i in range(3)], -1)
    return cv2.GaussianBlur(c, (0, 0), k / 4)

def locate(cut, gen):
    a = cut[..., 3]; src = (cut[..., :3] * a[..., None] * 255).astype(np.uint8)
    g8 = (gen * 255).astype(np.uint8)
    sift = cv2.SIFT_create(nfeatures=6000)
    m1 = (a > 0.9).astype(np.uint8) * 255
    k1, d1 = sift.detectAndCompute(cv2.cvtColor(src, cv2.COLOR_RGB2GRAY), m1)
    k2, d2 = sift.detectAndCompute(cv2.cvtColor(g8, cv2.COLOR_RGB2GRAY), None)
    mt = cv2.BFMatcher().knnMatch(d1, d2, k=2)
    good = [m for m, n in (x for x in mt if len(x) == 2) if m.distance < 0.78 * n.distance]
    if len(good) < 8: return None, len(good), 0
    p1 = np.float32([k1[m.queryIdx].pt for m in good]); p2 = np.float32([k2[m.trainIdx].pt for m in good])
    M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=4.0, maxIters=20000)
    return M, len(good), int(inl.sum()) if inl is not None else 0

def fix(p, gen_path, out_path, dbg=None, M=None, max_dab=30.0):
    cut = load_cutout(p).astype(np.float32)
    gen = np.asarray(Image.open(gen_path).convert('RGB')).astype(np.float32) / 255
    H, W = gen.shape[:2]
    if M is None:
        M, ng, ni = locate(cut, gen)
        print('matches', ng, 'inliers', ni)
        if M is None: raise SystemExit('could not locate the bottle')
    s = float(np.hypot(M[0, 0], M[0, 1])); ang = np.degrees(np.arctan2(M[1, 0], M[0, 0]))
    print('scale %.3f  rotation %.2f deg  offset (%.1f, %.1f)' % (s, ang, M[0, 2], M[1, 2]))
    # SAFETY: the area we are about to overwrite must be this bottle's plastic, not skin/background
    a0 = cut[..., 3]
    pl = (a0 > 0.99) & (cv2.cvtColor(cut[..., :3], cv2.COLOR_RGB2GRAY) > np.percentile(cv2.cvtColor(cut[..., :3], cv2.COLOR_RGB2GRAY)[a0 > 0.99], 40))
    wpl = cv2.warpAffine(pl.astype(np.float32), M, (W, H)) > 0.5
    if wpl.sum() < 50: raise ValueError('safety: bottle maps outside the image')
    la = cv2.cvtColor(gen.astype(np.float32), cv2.COLOR_RGB2LAB)[wpl]; lc = cv2.cvtColor(cut[..., :3], cv2.COLOR_RGB2LAB)[pl]
    dab = float(np.hypot(*(np.median(la[:, 1:], 0) - np.median(lc[:, 1:], 0))))
    tex = float(np.std(cv2.Laplacian(cv2.cvtColor(gen, cv2.COLOR_RGB2GRAY), cv2.CV_32F)[wpl]))
    print('safety: plastic chroma distance %.1f, texture %.4f' % (dab, tex))
    if dab > max_dab: raise ValueError('safety: target chroma differs from the bottle plastic (%.1f) - wrong place?' % dab)
    # real ink layer (at shoot resolution), then warp into the generated frame
    rgb = cut[..., :3]; P = plastic(rgb, 31)
    ratio = np.clip(rgb / np.maximum(P, 1e-3), 0, 3)
    x0, y0, x1, y1 = label_box(load_cutout(p))
    box = np.zeros(cut.shape[:2], np.float32); box[max(y0 - 50, 0):y1 + 90, max(x0 - 40, 0):x1 + 40] = 1   # generous: the model may draw its text offset
    a = cut[..., 3]
    inner = cv2.erode((a > 0.99).astype(np.uint8), np.ones((25, 25), np.uint8)).astype(np.float32)
    m = cv2.GaussianBlur(box * inner, (0, 0), 6) * inner
    wr = cv2.warpAffine(ratio, M, (W, H), flags=cv2.INTER_LANCZOS4, borderValue=(1, 1, 1))
    wm = cv2.warpAffine(m, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=0)
    # generated plastic shading with its own drawn text removed
    k = max(9, int(31 * s) | 1)
    Pg = plastic(gen, k)
    # ink: the SHOOT's own ink colour, relit by brightness only (scene plastic Y / shoot plastic Y) -> hue stays maroon
    Yw = lambda c: c @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    rgb_w = cv2.warpAffine(rgb, M, (W, H), flags=cv2.INTER_LANCZOS4, borderValue=(1, 1, 1))
    P_w = cv2.warpAffine(P, M, (W, H), flags=cv2.INTER_LINEAR, borderValue=(1, 1, 1))
    gain = (Yw(Pg) / np.maximum(Yw(P_w), 1e-3))[..., None]
    w_ink = np.clip((1 - Yw(wr)) * 4, 0, 1)[..., None]                      # 1 on ink cores, 0 on plain plastic
    out = Pg * wr * (1 - w_ink) + np.clip(rgb_w * gain, 0, 1) * w_ink
    # occlusion: anything in the raw generation over the bottle that is neither plastic nor dark maroon print
    # (leaves, petals, flowers, droplets) is kept from the generation, never pasted over
    lg = cv2.cvtColor(gen.astype(np.float32), cv2.COLOR_RGB2LAB); lp = cv2.cvtColor(Pg.astype(np.float32), cv2.COLOR_RGB2LAB)
    dL, da, db = lg[..., 0] - lp[..., 0], lg[..., 1] - lp[..., 1], lg[..., 2] - lp[..., 2]
    dE = np.sqrt(dL ** 2 + da ** 2 + db ** 2)
    inklike = (dL < -6) & (da > -2) & (db > -4)
    occ = ((dE > 10) & ~inklike) | (dL > 10)
    occ = cv2.morphologyEx(occ.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lbl, st, _ = cv2.connectedComponentsWithStats(occ, 8)
    keep_c = np.zeros(n, bool); keep_c[1:] = st[1:, cv2.CC_STAT_AREA] >= max(12, int(60 * s * s))
    occ = keep_c[lbl].astype(np.float32)
    occ = cv2.GaussianBlur(cv2.dilate(occ, np.ones((5, 5), np.uint8)), (0, 0), 1.5)
    wm = wm * (1 - np.clip(occ * 1.5, 0, 1))
    print('occluded px under label mask: %d' % int((occ > 0.5).sum() * 1))
    # keep the generated surface's fine grain
    # keep the generated surface's fine grain, but NOT where the model drew its own print (it would ghost)
    hf = gen - cv2.GaussianBlur(gen, (0, 0), 1.2)
    gink = np.clip((np.abs(Pg - gen).mean(-1) - 0.012) / 0.03, 0, 1)
    gink = cv2.GaussianBlur(cv2.dilate(gink, np.ones((7, 7), np.uint8)), (0, 0), 1.5)
    rink = cv2.warpAffine(np.clip(np.abs(1 - ratio).mean(-1) * 6, 0, 1), M, (W, H), borderValue=0)
    keep = (1 - gink) * (1 - rink)
    noise = np.random.default_rng(5).normal(0, float(np.std(hf[keep > 0.9])) if (keep > 0.9).any() else 0.004, (H, W, 1)).astype(np.float32)
    out = out + hf * keep[..., None] + noise * (1 - keep[..., None]) * 0.8
    res = gen * (1 - wm[..., None]) + np.clip(out, 0, 1) * wm[..., None]
    Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(out_path, quality=95)
    if dbg:
        ys, xs = np.where(wm > 0.05); pad = 30
        c = (slice(max(ys.min() - pad, 0), ys.max() + pad), slice(max(xs.min() - pad, 0), xs.max() + pad))
        sb = np.concatenate([gen[c], np.ones((gen[c].shape[0], 8, 3)), res[c]], 1)
        Image.fromarray((np.clip(sb, 0, 1) * 255).astype(np.uint8)).save(dbg)
    return M

if __name__ == '__main__':
    fix(sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else None)

def locate_tm(cut, gen, scales=np.concatenate([np.arange(0.08, 0.20, 0.005), np.arange(0.20, 0.62, 0.01)]), angles=np.arange(-12, 12.1, 1.5), roi=None):
    """Fallback for small or tilted bottles: grey NCC template match of the real label over scale x rotation.
    Returns a 2x3 similarity transform from cut-out space to the generated image, and the best score."""
    x0, y0, x1, y1 = label_box(load_cutout_cached())  # uses _CUR[0]
    lab = cv2.cvtColor((cut[y0:y1, x0:x1, :3] * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    g = cv2.cvtColor((gen * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    ox, oy = 0, 0
    if roi: ox, oy = roi[0], roi[1]; g = g[roi[1]:roi[3], roi[0]:roi[2]]
    best = (-1, None)
    cx, cy = (x1 - x0) / 2, (y1 - y0) / 2
    for s in scales:
        for a in angles:
            R = cv2.getRotationMatrix2D((cx, cy), a, s)
            w, h = int((x1 - x0) * s) + 4, int((y1 - y0) * s) + 4
            R[0, 2] += w / 2 - cx; R[1, 2] += h / 2 - cy
            t = cv2.warpAffine(lab, R, (w, h), flags=cv2.INTER_AREA, borderValue=float(np.median(lab)))
            if t.shape[0] >= g.shape[0] or t.shape[1] >= g.shape[1]: continue
            r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
            if mx > best[0]:
                # cut-out point (x, y) -> label-local (x - x0, y - y0) -> R -> + loc
                M = R.copy(); M[:, 2] = R[:, 2] + np.array(loc) + np.array([ox, oy]) - R[:, :2] @ np.array([x0, y0])
                best = (mx, M)
    return best[1], best[0]

_CUT = {}; _CUR = ['aura']
def load_cutout_cached(p=None):
    p = p or _CUR[0]
    return _CUT.setdefault(p, load_cutout(p))
