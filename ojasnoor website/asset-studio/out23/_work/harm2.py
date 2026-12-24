"""Exact-bottle reinsertion v2: each real bottle layer is registered (similarity: move/scale/rotate only, never reshaped)
to where the AI left it, relit with the AI's low-frequency light, and composited over the AI scene."""
import sys, os, cv2, pickle, numpy as np
from PIL import Image
from kit import s2l, l2s
W, H = 1600, 2000
SIFT = cv2.SIFT_create(nfeatures=6000)
TINT = 0.35
def rd(p): return np.array(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
def nblur(x, m, s):
    num = cv2.GaussianBlur(x * m[..., None], (0, 0), s); den = cv2.GaussianBlur(m, (0, 0), s)[..., None]
    return num / np.maximum(den, 1e-4)
def full(lay):
    (y0, x0), R, A = lay; Rf = np.zeros((H, W, 3), np.float32); Af = np.zeros((H, W), np.float32)
    h, w = A.shape; Rf[y0:y0 + h, x0:x0 + w] = R.astype(np.float32); Af[y0:y0 + h, x0:x0 + w] = A / 255.0
    return Rf, Af
def register(Rs, A, G8):
    """similarity transform taking our bottle (Rs sRGB uint8, mask A) onto the AI image."""
    m = (cv2.erode((A > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)) * 255)
    ys, xs = np.nonzero(m); pad = int(0.45 * max(np.ptp(ys), np.ptp(xs)))
    y0, y1, x0, x1 = max(0, ys.min() - pad), min(H, ys.max() + pad), max(0, xs.min() - pad), min(W, xs.max() + pad)
    gm = np.zeros((H, W), np.uint8); gm[y0:y1, x0:x1] = 255
    k1, d1 = SIFT.detectAndCompute(cv2.cvtColor(Rs, cv2.COLOR_RGB2GRAY), m)
    k2, d2 = SIFT.detectAndCompute(cv2.cvtColor(G8, cv2.COLOR_RGB2GRAY), gm)
    if d1 is None or d2 is None or len(k1) < 8: return None, 0
    good = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * b.distance]
    if len(good) < 8: return None, len(good)
    p1 = np.float32([k1[g.queryIdx].pt for g in good]); p2 = np.float32([k2[g.trainIdx].pt for g in good])
    T, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=5, maxIters=5000)
    n = int(inl.sum()) if inl is not None else 0
    if T is None or n < 8: return None, n
    s = np.hypot(T[0, 0], T[1, 0]); ang = np.degrees(np.arctan2(T[1, 0], T[0, 0]))
    cy, cx = ys.mean(), xs.mean(); nx, ny = T @ np.array([cx, cy, 1.0])
    if not (0.75 < s < 1.33) or abs(ang) > 8 or np.hypot(nx - cx, ny - cy) > 160: return None, -n
    return T, n
def run(base, ai, out, debug=None, occl=True, sigma=22, tol=0.30):
    G = rd(ai); G8 = G.astype(np.uint8); Gl = s2l(G)
    layers = pickle.load(open(base.replace('.jpg', '.pkl').replace(os.sep + '_base' + os.sep, os.sep + '_masks' + os.sep).replace('/_base/', '/_masks/').replace('/scenes/', '/_masks/').replace('/vivid/', '/_masks/'), 'rb'))
    outl = Gl.copy(); report = []; dbgm = np.zeros((H, W), np.uint8)
    for lay in layers:
        R, A = full(lay); Rs = l2s(R).astype(np.uint8)
        T, n = register(Rs, A, G8)
        if T is None: report.append(f'NOREG({n})'); T = np.float32([[1, 0, 0], [0, 1, 0]])
        else: report.append(f's={np.hypot(T[0,0],T[1,0]):.3f} dx={T[0,2]:.0f} dy={T[1,2]:.0f} n={n}')
        Rw = cv2.warpAffine(R, T, (W, H), flags=cv2.INTER_CUBIC); Aw = np.clip(cv2.warpAffine(A, T, (W, H), flags=cv2.INTER_LINEAR), 0, 1)
        core = cv2.erode((Aw > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
        ratio = np.clip(nblur(Gl, core, sigma) / np.maximum(nblur(Rw, core, sigma), 1e-4), 0.3, 2.4)
        lum = (ratio * np.array([0.2126, 0.7152, 0.0722], np.float32)).sum(2, keepdims=True)
        ratio = lum * (1 + TINT * (ratio / np.maximum(lum, 1e-4) - 1))
        B = Rw * ratio; keep = Aw.copy()
        if occl:
            Bb, Gb = cv2.GaussianBlur(B, (0, 0), 4), cv2.GaussianBlur(Gl, (0, 0), 4)
            d = np.abs(Bb - Gb).sum(2) / np.maximum(Bb.sum(2), 1e-3)
            oc = cv2.morphologyEx(((d > tol) & (Aw > 0.5)).astype(np.uint8), cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
            nn, lab, st, _ = cv2.connectedComponentsWithStats(oc); big = np.zeros_like(oc)
            inner = cv2.erode((Aw > 0.5).astype(np.uint8), np.ones((31, 31), np.uint8))
            for i in range(1, nn):
                if st[i, cv2.CC_STAT_AREA] > 1500 and int(((lab == i) & (inner > 0)).sum()) > 2500: big[lab == i] = 1
            dbgm |= big
            keep = Aw * (1 - cv2.GaussianBlur(big.astype(np.float32), (0, 0), 3))
        outl = outl * (1 - keep[..., None]) + B * keep[..., None]
    o = l2s(outl).astype(np.uint8); Image.fromarray(o).save(out, quality=93, subsampling=0)
    if debug:
        d = o.copy(); d[dbgm > 0] = (d[dbgm > 0] * 0.4 + np.array([255, 0, 0]) * 0.6).astype(np.uint8)
        Image.fromarray(d).resize((400, 500)).save(debug)
    return report
if __name__ == '__main__':
    os.makedirs('../final', exist_ok=True)
    for a in sys.argv[1:]:
        n, src = (a.split(':') + ['_base'])[:2]
        ai = f'../_harm/{n}.png' if os.path.exists(f'../_harm/{n}.png') else f'../_harm/h1-{n}.png'
        print(n, run(f'../{src}/{n}.jpg', ai, f'../final/{n}.jpg', f'../test/dbg-{n}.jpg'))
