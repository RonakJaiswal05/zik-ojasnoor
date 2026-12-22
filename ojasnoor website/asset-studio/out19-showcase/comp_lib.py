"""Replace the AI-rendered bottle in each scene with the REAL photographed bottle (cutouts in cut/).
python comp.py [job ...]  -> comp/<p>-<key>.png  (+ comp/_dbg-<job>.png)
Box = rough bottle box (fractions of the 1024x1536 frame: x0,y0,x1,y1) incl. cap/pump, excluding a lying cap.
"""
import sys, pathlib
import numpy as np, cv2
from PIL import Image, ImageFilter
from rembg import remove, new_session

H = pathlib.Path(__file__).resolve().parent
GEN = H.parent / 'out17' / 'gen2'; OUT = H / 'comp'; OUT.mkdir(exist_ok=True)
S = new_session('isnet-general-use')

JOBS = {
 'aura-p01-hero': ('capped', (0.27, 0.13, 0.72, 0.88)),
 'aura-p02-open': ('open', (0.10, 0.12, 0.58, 0.89)),
 'aura-p05-ingredients': ('capped', (0.50, 0.17, 0.86, 0.77)),
 'aura-p06-hero-ingredient': ('capped', (0.40, 0.14, 0.80, 0.75)),
 'aura-p07-texture': ('open', (0.46, 0.15, 0.89, 0.81)),
 'aura-p08-lifestyle': ('open', (0.13, 0.12, 0.50, 0.82)),
 'aura-p09-callout': ('open', (0.35, 0.21, 0.69, 0.76)),
 'aura-p03-model': ('capped', (0.155, 0.34, 0.36, 0.70)),
 'aura-p04-model-apply': ('open', (0.645, 0.51, 0.915, 0.94)),
 'aura-p10-hand': ('open', (0.36, 0.22, 0.78, 0.92)),
 'aura-p11-flatlay': ('capped-rot', (0.18, 0.10, 0.62, 0.74)),
 'bloom-p01-hero': ('capped', (0.23, 0.08, 0.77, 0.93)),
 'bloom-p02-open': ('open', (0.12, 0.15, 0.59, 0.89)),
 'bloom-p05-ingredients': ('capped', (0.49, 0.22, 0.85, 0.82)),
 'bloom-p06-hero-ingredient': ('capped', (0.43, 0.15, 0.84, 0.80)),
 'bloom-p07-texture': ('open', (0.47, 0.15, 0.89, 0.76)),
 'bloom-p08-lifestyle': ('open', (0.18, 0.16, 0.53, 0.92)),
 'bloom-p09-callout': ('open', (0.37, 0.21, 0.73, 0.76)),
 'bloom-p03-model': ('capped', (0.12, 0.33, 0.35, 0.70)),
 'bloom-p04-model-apply': ('open', (0.645, 0.52, 0.89, 0.94)),
 'bloom-p10-hand': ('open', (0.45, 0.25, 0.82, 0.92)),
 'bloom-p11-flatlay': ('capped-rot', (0.20, 0.12, 0.70, 0.80)),
}

# extra areas (pixels x0,y0,x1,y1) where leftovers of the AI bottle must be painted out
FORCE_Y1 = {}
MATCH = True
EXTRA = {'aura-p02-open': [(150, 175, 505, 405)],
 'bloom-p02-open': [(100, 250, 620, 700), (90, 500, 150, 1370), (590, 940, 880, 1360)],
 'bloom-p07-texture': [(520, 150, 780, 330)],
 'bloom-p08-lifestyle': [(140, 200, 560, 930)]}

def lum(a): return (a[..., 0] * .299 + a[..., 1] * .587 + a[..., 2] * .114)

def load_cut(p, state):
    c = np.asarray(Image.open(H / 'cut' / f'{p}-{state}.png').convert('RGBA')).astype(np.float32)
    if state == 'open':  # remove the warm/green cast of the open-cap shoot: match body colour to the studio capped shot
        ref = np.asarray(Image.open(H / 'cut' / f'{p}-capped.png').convert('RGBA')).astype(np.float32)
        def body(a):
            h = a.shape[0]; reg = a[int(h * .62):int(h * .9)]; m = reg[..., 3] > 250
            return np.median(reg[..., :3][m], 0)
        c[..., :3] *= body(ref) / body(c)
    return c

def comp_rot(job, p, box):
    g = np.asarray(Image.open(GEN / f'{job}.png').convert('RGB')); Hh, W = g.shape[:2]
    x0, y0, x1, y1 = int(box[0] * W), int(box[1] * Hh), int(box[2] * W), int(box[3] * Hh)
    gc = np.zeros((Hh, W), np.uint8); b1 = np.zeros((1, 65)); b2 = np.zeros((1, 65))
    cv2.grabCut(cv2.cvtColor(g, cv2.COLOR_RGB2BGR), gc, (x0, y0, x1 - x0, y1 - y0), b1, b2, 6, cv2.GC_INIT_WITH_RECT)
    fg = ((gc == 1) | (gc == 3)).astype(np.uint8); fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg); k = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    pts = np.column_stack(np.where(lab == k))[:, ::-1].astype(np.float32)
    (cx, cy), (w, h), ang = cv2.minAreaRect(pts)
    length, width = max(w, h), min(w, h)
    if w > h: ang = ang - 90   # make the angle the long axis' tilt from vertical
    c = load_cut(p, 'capped'); rh, rw = c.shape[:2]
    s = width / rw * 1.02
    ci = Image.fromarray(c.clip(0, 255).astype(np.uint8), 'RGBA').resize((int(rw * s), int(rh * s)), Image.LANCZOS)
    # cap end towards the top of the frame
    ci = ci.rotate(-ang, resample=Image.BICUBIC, expand=True)
    out = Image.fromarray(g).convert('RGBA'); ox, oy = int(cx - ci.width / 2), int(cy - ci.height / 2)
    a = np.asarray(ci)[..., 3]; a = cv2.erode(a, np.ones((5, 5), np.uint8)); ci.putalpha(Image.fromarray(a).filter(ImageFilter.GaussianBlur(1.2)))
    out.alpha_composite(ci, (ox, oy)); out.convert('RGB').save(OUT / f'{job}.png')
    return f'{job}: rot centre {cx:.0f},{cy:.0f} len {length:.0f} w {width:.0f} angle {ang:.1f} (real len {rh*s:.0f})'

def comp(job):
    p = job.split('-')[0]; state, box = JOBS[job]
    if state == 'capped-rot': return comp_rot(job, p, box)
    g = np.asarray(Image.open(GEN / f'{job}.png').convert('RGB')).astype(np.float32); Hh, W = g.shape[:2]
    x0, y0, x1, y1 = int(box[0] * W), int(box[1] * Hh), int(box[2] * W), int(box[3] * Hh)
    # measure the generated bottle from its colour edges (1-D region growing from the body)
    lab = cv2.cvtColor(g.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    ry = int(y0 + (y1 - y0) * .86); cx = (x0 + x1) // 2
    body_lab = np.median(lab[ry - 4:ry + 4, cx - 10:cx + 10].reshape(-1, 3), 0)
    bg_lab = np.median(np.concatenate([lab[ry - 4:ry + 4, max(x0 - 40, 0):max(x0 - 20, 1)].reshape(-1, 3), lab[ry - 4:ry + 4, min(x1 + 20, W - 2):min(x1 + 40, W - 1)].reshape(-1, 3)]), 0)
    thr = max(np.linalg.norm(body_lab - bg_lab) * .5, 4)
    def run(y, x, dx, dy, lim):
        n = 0
        while n < lim:
            yy, xx = y + dy * n, x + dx * n
            if not (0 <= yy < Hh and 0 <= xx < W): break
            if np.linalg.norm(lab[yy - 2:yy + 3, xx].mean(0) - body_lab) > thr if dx else np.linalg.norm(lab[yy, xx - 2:xx + 3].mean(0) - body_lab) > thr: break
            n += 1
        return n
    lim = int((x1 - x0) * .75)
    bx0 = cx - run(ry, cx, -1, 0, lim); bx1 = cx + run(ry, cx, 1, 0, lim)
    if abs((bx1 - bx0) - (x1 - x0)) > (x1 - x0) * .10: bx0, bx1 = x0, x1
    by1 = ry + run(ry, cx, 0, 1, int((y1 - y0) * .25))
    if abs(by1 - y1) > (y1 - y0) * .06: by1 = y1
    if job in FORCE_Y1: by1 = FORCE_Y1[job]
    by0 = y0; bw = bx1 - bx0
    # generated bottle mask for clean-up: flood fill from body + cap seeds, limited to the box
    ff = np.zeros((Hh + 2, W + 2), np.uint8); lab8 = cv2.cvtColor(g.astype(np.uint8), cv2.COLOR_RGB2LAB)
    t = int(min(thr, 18)); gm = np.zeros((Hh, W), bool)
    for sy in [ry, int(y0 + (y1 - y0) * .25), int(y0 + (y1 - y0) * .5)]:
        m2 = np.zeros((Hh + 2, W + 2), np.uint8)
        cv2.floodFill(lab8.copy(), m2, (cx, sy), 0, (t, t, t), (t, t, t), 4 | cv2.FLOODFILL_MASK_ONLY | (255 << 8) | cv2.FLOODFILL_FIXED_RANGE)
        gm |= m2[1:-1, 1:-1] > 0
    box = np.zeros_like(gm); box[max(y0 - 10, 0):by1 + 3, max(bx0 - 6, 0):bx1 + 6] = True
    gm = cv2.morphologyEx((gm & box).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8)).astype(bool) & box
    px, py = int((x1 - x0) * .08), int((y1 - y0) * .05)
    cx0, cy0, cx1, cy1 = max(x0 - px, 0), max(y0 - py, 0), min(x1 + px, W), min(y1 + py, Hh)
    m = gm[cy0:cy1, cx0:cx1]
    # real bottle: scale by BODY width, stand it on the same base line (true proportions)
    c = load_cut(p, state); rh, rw = c.shape[:2]
    ra = c[..., 3] > 128; rws = [np.where(ra[yy])[0] for yy in range(int(rh * .6), int(rh * .85))]
    rbw = np.median([w.max() - w.min() for w in rws if len(w)])
    s = (bw / rbw) * 1.012
    nw, nh = int(round(rw * s)), int(round(rh * s))
    ci = Image.fromarray(c.clip(0, 255).astype(np.uint8), 'RGBA').resize((nw, nh), Image.LANCZOS)
    c = np.asarray(ci).astype(np.float32)
    ox = int(round((bx0 + bx1) / 2 - nw / 2)); oy = int(by1 - nh + 1)
    # colour: gentle grade (keep the real product's shading and colour, take the scene's light)
    a = c[..., 3:] / 255; body = a[..., 0] > .99
    gb = g[by1 - (by1 - by0) // 3: by1 - (by1 - by0) // 12, bx0 + bw // 4: bx1 - bw // 4].reshape(-1, 3)
    tl = np.percentile(lum(gb), 65); L = lum(c[..., :3]); Lm = np.percentile(L[body], 65)
    bgpix = g[cy0:cy1, cx0:cx1][~m]; wb = np.median(bgpix, 0); wb = wb / wb.mean()
    chrom = c[..., :3] / np.maximum(L, 1)[..., None]; cmed = np.median(chrom[body & (L > Lm * .8)], 0)
    wgt = np.clip((L / Lm - .45) / .3, 0, 1)[..., None]                    # 1 on plastic, 0 on label ink
    chrom = chrom + wgt * .55 * (cmed - chrom)                              # tame the navy studio reflections
    Ln = L + wgt[..., 0] * ((L * .8 + Lm * .2) - L)
    c[..., :3] = chrom * Ln[..., None] * (tl / Lm)
    c[..., :3] *= 1 + (.7 if p == 'aura' else .25) * (wb - 1)
    if MATCH:  # per-channel match of the real body to the AI body colour (the AI bottle already carries the scene's light)
        rb = c[..., :3][body & (L > Lm * .8)]; rmed = np.median(rb, 0)
        gmed = np.median(gb, 0)
        c[..., :3] *= (gmed / np.maximum(rmed, 1))[None, None, :]
    # paste region bounds
    X0, Y0 = max(ox, 0), max(oy, 0); X1, Y1 = min(ox + nw, W), min(oy + nh, Hh)
    cc = c[Y0 - oy:Y1 - oy, X0 - ox:X1 - ox]
    al = cv2.erode(cc[..., 3], np.ones((5, 5), np.uint8))  # drop the dark-background fringe
    al = cv2.GaussianBlur(al / 255, (5, 5), 0)[..., None]
    out = g.copy()
    # clean the parts of the generated bottle that the real one does not cover
    realm = np.zeros((Hh, W), np.uint8); realm[Y0:Y1, X0:X1] = (cc[..., 3] > 30).astype(np.uint8)
    peek = (gm & ~cv2.dilate(realm, np.ones((3, 3), np.uint8)).astype(bool))
    for ex0, ey0, ex1, ey1 in EXTRA.get(job, []):
        r = np.zeros_like(peek); r[ey0:ey1, ex0:ex1] = True; peek |= r & ~cv2.dilate(realm, np.ones((3, 3), np.uint8)).astype(bool)
    peek = cv2.dilate(peek.astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
    out = cv2.inpaint(out.clip(0, 255).astype(np.uint8), peek, 9, cv2.INPAINT_TELEA).astype(np.float32)
    out[Y0:Y1, X0:X1] = cc[..., :3] * al + out[Y0:Y1, X0:X1] * (1 - al)
    res = Image.fromarray(out.clip(0, 255).astype(np.uint8))
    res.save(OUT / f'{job}.png')
    return f'{job}: gen box {bx0},{by0}-{bx1},{by1}  scale {s:.3f}  lum {tl:.0f}/{Lm:.0f}  peek px {int((peek>0).sum())}'

if __name__ == '__main__':
    for j in (sys.argv[1:] or JOBS):
        print(comp(j), flush=True)
