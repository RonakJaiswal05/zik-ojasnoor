"""Replace the AI-drawn bottle in a Codex scene with the real studio cut-out.
spec: scene, variant, rect=(x0,y0,x1,y1) loose box around the AI bottle (scene px), top='left|right|up|down'
Steps: grabCut the AI bottle in rect -> mask; minAreaRect gives centre/angle/length; real cut-out is
rotated so its cap end points to `top`, scaled to cover the AI bottle; occluders (props in front) are
kept: pixels inside the AI bottle's convex hull that grabCut called background."""
import sys, json, cv2, numpy as np, os
from PIL import Image
from kit import load, l2s, s2l, _xform, grain
HERE = os.path.dirname(os.path.abspath(__file__))

def ai_mask(img, rect):
    m = np.zeros(img.shape[:2], np.uint8); bg = np.zeros((1, 65)); fg = np.zeros((1, 65))
    x0, y0, x1, y1 = rect
    cv2.grabCut(img, m, (x0, y0, x1 - x0, y1 - y0), bg, fg, 6, cv2.GC_INIT_WITH_RECT)
    a = np.where((m == 1) | (m == 3), 1, 0).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(a)
    k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]); a = (lab == k).astype(np.uint8)
    return cv2.morphologyEx(a, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))

def fit(spec, out, W=1600, H=2000, debug=False):
    sc = cv2.imread(spec['scene'])
    if spec.get('flip'): sc = sc[:, ::-1].copy()
    s = max(W / sc.shape[1], H / sc.shape[0])
    sc = cv2.resize(sc, (int(round(sc.shape[1] * s)), int(round(sc.shape[0] * s))), interpolation=cv2.INTER_LANCZOS4)
    l, t = (sc.shape[1] - W) // 2, (sc.shape[0] - H) // 2; sc = sc[t:t + H, l:l + W]
    rect = [int(v * s) for v in spec['rect']]; rect = [rect[0] - l, rect[1] - t, rect[2] - l, rect[3] - t]
    a = ai_mask(sc, rect)
    cnt = max(cv2.findContours(a, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0], key=cv2.contourArea)
    hull = np.zeros_like(a); cv2.fillPoly(hull, [cv2.convexHull(cnt)], 1)
    (cx, cy), (rw, rh), ang = cv2.minAreaRect(cnt)
    length, width = max(rw, rh), min(rw, rh)
    # axis direction of the long side
    if rw >= rh: axis = ang
    else: axis = ang + 90
    # angle for our CCW rotation so the cap end points to `top`
    want = spec.get('top', 'up')
    # base orientation: cap up = 0. long axis angle (deg, image coords, cv2) -> bottle rotation
    th = -axis  # CCW degrees of the long axis from +x
    cand = [th - 90, th + 90]  # cap pointing along either end
    def cap_dir(rot):
        r = np.radians(rot); return np.array([-np.sin(r), -np.cos(r)])  # up vector rotated CCW
    target = {'up': (0, -1), 'down': (0, 1), 'left': (-1, 0), 'right': (1, 0)}[want]
    rot = max(cand, key=lambda r: cap_dir(r) @ np.array(target))
    rot = ((rot + 180) % 360) - 180
    rot += spec.get('drot', 0)
    rgb, al = load(spec['variant'], spec.get('gain'))
    h0, w0 = al.shape
    ys, xs = np.nonzero(al > 0.5); bh, bw = np.ptp(ys) + 1, np.ptp(xs) + 1
    k = max(length / bh, width / bw) * spec.get('cover', 1.03)
    R, A = _xform(rgb, al, h0 * k, rot)
    R = cv2.GaussianBlur(R, (0, 0), 0.45)
    hh, ww = A.shape
    x0, y0 = int(round(cx + spec.get('dx', 0) - ww / 2)), int(round(cy + spec.get('dy', 0) - hh / 2))
    F = np.zeros((H, W), np.float32); RR = np.zeros((H, W, 3), np.float32)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + ww), min(H, y0 + hh)
    F[ya:yb, xa:xb] = A[ya - y0:yb - y0, xa - x0:xb - x0]; RR[ya:yb, xa:xb] = R[ya - y0:yb - y0, xa - x0:xb - x0]
    # occluders: inside hull, not AI bottle
    occ = ((hull > 0) & (a == 0)).astype(np.float32)
    occ = cv2.morphologyEx(occ, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    occ = cv2.GaussianBlur(occ, (0, 0), 1.2)
    if spec.get('no_occ'): occ[:] = 0
    F = F * (1 - occ)
    base = s2l(sc[..., ::-1])
    env = cv2.GaussianBlur(base, (0, 0), 30)
    # environment tint + light wrap
    edge = cv2.GaussianBlur(np.clip(F - cv2.erode(F, np.ones((5, 5), np.uint8)), 0, 1), (0, 0), 2)[..., None]
    amb = spec.get('amb', 0.06)
    RR = RR * (1 - amb) + RR * env / np.maximum(env.mean((0, 1)), 1e-4) * amb
    RR = RR * (1 - 0.10 * edge) + env * 0.10 * edge
    c = base * (1 - F[..., None]) + RR * F[..., None]
    Image.fromarray(l2s(grain(c, 0.008)).astype(np.uint8)).save(out, quality=93, subsampling=0)
    if debug:
        d = sc.copy(); cv2.drawContours(d, [cnt], -1, (0, 0, 255), 3); cv2.imwrite(out.replace('.jpg', '_dbg.jpg'), d)
    return dict(center=(cx, cy), length=length, width=width, rot=rot)

if __name__ == '__main__':
    spec = json.loads(sys.argv[1]); print(fit(spec, sys.argv[2], debug=True))
