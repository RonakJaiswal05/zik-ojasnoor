# COLOUR LOCK for OjasNoor bottles (DIRECTION-21Dec, non-negotiable 1).
# The bottle's ALBEDO (hue + chroma) must match the real product in every image; light may only shade it.
#
# Measure: bottle mask -> lit side (upper 45% of L inside the eroded mask, label ink + speculars removed)
#          -> median Lab. Target = the reference albedo re-exposed to the SAME lightness (same linear-RGB
#          chromaticity, luminance scaled to the measured L), so we compare hue/chroma only and keep L.
# Correct: in LCh, L untouched: one hue rotation + one chroma ratio for the whole bottle, solved so the lit-side
#          median hits the target (iterated). Low-chroma pixels (clipped highlights) barely move. Core shadows get
#          only part of the correction (--shadow-min) so they keep some scene bounce. By default a little of the
#          scene's light tint is kept so the lit side lands at dE00 = --aim (3.0), always <= --max (4.0).
# usage:
#   python colorlock.py ref                                  # (re)measure reference bottles -> colorlock_ref.json
#   python colorlock.py fix <in> <out> <aura|bloom> (--mask m.png | --bbox x0,y0,x1,y1) [--keep K | --aim 3.0] [--max 4]
#   python colorlock.py measure <in> <aura|bloom> (--mask m.png | --bbox ...)
# --bbox runs GrabCut inside the box to cut the bottle from its scene; --mask takes a white-on-black PNG.
import sys, os, json, glob, argparse
import numpy as np, cv2
from PIL import Image
from skimage.color import rgb2lab, lab2rgb, deltaE_ciede2000

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
REF_JSON = os.path.join(HERE, 'colorlock_ref.json')

def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lin2srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
YW = np.array([0.2126, 0.7152, 0.0722])

def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float64) / 255

def lit_side(img, mask, ink_drop=4.0):
    """Lit-side sample of the plastic: inside the eroded mask, not label ink, not speculars, upper 45% of L."""
    lab = rgb2lab(img)
    L = lab[..., 0]
    k = max(5, int(0.04 * np.sqrt(mask.sum())) | 1)
    inner = cv2.erode(mask.astype(np.uint8), np.ones((k, k), np.uint8)) > 0
    Lb = cv2.medianBlur(np.clip(L * 2.55, 0, 255).astype(np.uint8), 31).astype(np.float64) / 2.55
    sel = inner & (L > Lb - ink_drop)              # drop ink (darker than its neighbourhood)
    if sel.sum() < 200: sel = inner
    lo, hi = np.percentile(L[sel], 55), np.percentile(L[sel], 98)
    lit = sel & (L >= lo) & (L <= hi)
    return lit, lab

def target_at(ref_lab, L):
    """Reference albedo re-exposed to lightness L (same linear chromaticity) -> Lab."""
    rl = srgb2lin(lab2rgb(np.array(ref_lab, float).reshape(1, 1, 3)))[0, 0]
    lo, hi = 0.0, 4.0
    for _ in range(50):
        s = (lo + hi) / 2
        Ls = rgb2lab(lin2srgb(rl * s).reshape(1, 1, 3))[0, 0, 0]
        lo, hi = (s, hi) if Ls < L else (lo, s)
    return rgb2lab(lin2srgb(rl * s).reshape(1, 1, 3))[0, 0]

def de00(a, b): return float(deltaE_ciede2000(np.array(a, float).reshape(1, 3), np.array(b, float).reshape(1, 3))[0])

def grabcut(img, box):
    x0, y0, x1, y1 = box
    m = np.zeros(img.shape[:2], np.uint8)
    bg, fg = np.zeros((1, 65), np.float64), np.zeros((1, 65), np.float64)
    cv2.grabCut((img * 255).astype(np.uint8)[..., ::-1].copy(), m, (x0, y0, x1 - x0, y1 - y0), bg, fg, 6, cv2.GC_INIT_WITH_RECT)
    mm = ((m == 1) | (m == 3)).astype(np.uint8)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(mm, 8)
    if n > 1: mm = (lbl == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
    mm = cv2.morphologyEx(mm, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    return mm > 0

def get_mask(img, a):
    if a.mask:
        m = np.asarray(Image.open(a.mask).convert('L').resize((img.shape[1], img.shape[0]))) > 127
    else:
        m = grabcut(img, [int(v) for v in a.bbox.split(',')])
    return m

def measure(img, mask, ref_lab):
    lit, lab = lit_side(img, mask)
    med = np.median(lab[lit], 0)
    tgt = target_at(ref_lab, med[0])
    return med, tgt, de00(med, tgt), lit

def fix(img, mask, ref_lab, keep=None, dmax=4.0, iters=6, aim=3.0, shadow_min=0.45):
    """Hue/chroma correction of the bottle in LCh, L untouched: every masked pixel gets the same hue rotation
    and the same chroma ratio, solved so the lit-side median lands on the reference albedo (re-exposed to the
    measured L). Pixels with little chroma (clipped highlights) therefore barely move and never turn cyan.
    keep=None: leave just enough of the scene's light tint that the lit side lands at dE00 = aim (< dmax).
    shadow_min: the core shadows get only this fraction of the correction (they keep some scene bounce)."""
    med0, tgt0, d0, _ = measure(img, mask, ref_lab)
    if keep is None:
        if d0 <= aim: keep = 1.0
        else:
            lo, hi = 0.0, 1.0
            for _ in range(30):
                k = (lo + hi) / 2
                lo, hi = (k, hi) if de00(tgt0 + k * (med0 - tgt0), tgt0) < aim else (lo, k)
            keep = lo
    ys, xs = np.where(mask); pad = 20
    y0, y1, x0, x1 = max(ys.min() - pad, 0), ys.max() + pad + 1, max(xs.min() - pad, 0), xs.max() + pad + 1
    sub = img[y0:y1, x0:x1]; msub = mask[y0:y1, x0:x1]
    soft = cv2.GaussianBlur(msub.astype(np.float64), (0, 0), max(1.0, 0.004 * np.sqrt(mask.sum())))
    lab = rgb2lab(sub); Lm = lab[..., 0]
    Ls, Ll = np.percentile(Lm[msub], 20), med0[0]
    w = shadow_min + (1 - shadow_min) * np.clip((Lm - Ls) / max(Ll - Ls, 1e-3), 0, 1)
    C = np.hypot(lab[..., 1], lab[..., 2]); H = np.arctan2(lab[..., 2], lab[..., 1])
    dh, cr = 0.0, 1.0
    out = img.copy()
    for _ in range(iters):
        med, tgt, d, _ = measure(out, mask, ref_lab)
        want = tgt + keep * (med0 - tgt0)
        # update: rotate hue and scale chroma of the current lit median onto `want`
        dh += np.arctan2(want[2], want[1]) - np.arctan2(med[2], med[1])
        dh = (dh + np.pi) % (2 * np.pi) - np.pi
        cr *= np.hypot(want[1], want[2]) / max(np.hypot(med[1], med[2]), 1e-6)
        Cn = C * (1 + (cr - 1) * w); Hn = H + dh * w
        lab2 = np.stack([Lm, Cn * np.cos(Hn), Cn * np.sin(Hn)], -1)
        new = np.clip(lab2rgb(lab2), 0, 1)
        out = img.copy()
        out[y0:y1, x0:x1] = sub * (1 - soft[..., None]) + new * soft[..., None]
        if de00(measure(out, mask, ref_lab)[0], want) < 0.3: break
    med1, tgt1, d1, _ = measure(out, mask, ref_lab)
    if d1 > dmax and keep > 0:
        return fix(img, mask, ref_lab, keep=0.0, dmax=dmax, iters=iters, shadow_min=shadow_min)
    return out, dict(before=dict(Lab=[round(float(v), 2) for v in med0], target=[round(float(v), 2) for v in tgt0], dE00=round(d0, 2)),
                     after=dict(Lab=[round(float(v), 2) for v in med1], target=[round(float(v), 2) for v in tgt1], dE00=round(d1, 2)),
                     hue_rot_deg=round(float(np.degrees(dh)), 2), chroma_ratio=round(float(cr), 3),
                     keep=round(float(keep), 3), shadow_min=shadow_min)

# ---------------------------------------------------------------- reference measurement
REF_SETS = {
    'aura': ['reference/opencap/oc-74%s.jpg' % n for n in ('29', '31', '32', '34', '35', '36', '39', '40')],
    'bloom': ['reference/opencap/oc-74%s.jpg' % n for n in ('21', '22', '24', '25', '27', '28')],
}

def auto_bottle_mask(img):
    L = rgb2lab(img)[..., 0]
    m = (L > 45).astype(np.uint8)
    n, lbl, st, _ = cv2.connectedComponentsWithStats(m, 8)
    i = 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])
    return lbl == i, cv2.dilate(m, np.ones((61, 61), np.uint8)) == 0

def measure_refs():
    """Reference = median over the opencap frames (dark charcoal paper, daylight-balanced studio light) of the
    bottle's lit-side Lab AS SHOT. The backdrop is read too: its cast is small (|a*|,|b*| <= 2.8 at L* 12-16).
    A backdrop-neutralised variant ('wb') is logged for information only and NOT used: the gain needed to
    neutralise an L*14 backdrop is ~5x amplified on an L*65 bottle; it turns Aura pink-peach (a* +3) and
    Bloom nearly grey (C* 2.4), contradicting both the photos and the brief, so the paper itself is a
    slightly cool slate, not a neutral target. The shoot/ and bottle-studio frames sit on a navy backdrop
    (b* -3..-5 at L* 4-10) and Aura is clipped there (L* 88-90), so they are not used as the colour reference."""
    res = {}
    for p, files in REF_SETS.items():
        rows = []
        for f in files:
            img = load(os.path.join(ROOT, f))
            bm, bg = auto_bottle_mask(img)
            lin = srgb2lin(img)
            bgc = np.median(lin[bg], 0)
            wb = bgc.mean() / bgc                                   # grey-world on the backdrop only
            wb = wb / (wb @ YW)
            img_wb = lin2srgb(lin * wb)
            lit, lab = lit_side(img_wb, bm)
            raw_lit, raw_lab = lit_side(img, bm)
            rows.append(dict(file=f, raw=[round(v, 2) for v in np.median(raw_lab[raw_lit], 0)],
                             backdrop_raw=[round(v, 2) for v in np.median(rgb2lab(img)[bg], 0)],
                             wb=[round(v, 2) for v in np.median(lab[lit], 0)]))
        wbs = np.array([r['raw'] for r in rows])
        ref = np.median(wbs, 0)
        spread = max(de00(w, ref) for w in wbs)
        res[p] = dict(ref_Lab=[round(v, 2) for v in ref], max_frame_dE00_to_ref=round(spread, 2), frames=rows)
        print('%s ref Lab = %s  (frames spread up to dE00 %.2f)' % (p, res[p]['ref_Lab'], spread))
        for r in rows: print('   %-34s raw %s  backdrop %s  -> WB %s' % (r['file'], r['raw'], r['backdrop_raw'], r['wb']))
    json.dump(res, open(REF_JSON, 'w'), indent=1)
    return res

def ref_lab(p):
    if not os.path.exists(REF_JSON): measure_refs()
    return json.load(open(REF_JSON))[p]['ref_Lab']

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd'); ap.add_argument('args', nargs='*')
    ap.add_argument('--mask'); ap.add_argument('--bbox')
    ap.add_argument('--keep', type=float, default=None); ap.add_argument('--aim', type=float, default=3.0); ap.add_argument('--shadow-min', type=float, default=0.45); ap.add_argument('--max', type=float, default=4.0)
    ap.add_argument('--save-mask')
    a = ap.parse_args()
    if a.cmd == 'ref':
        measure_refs()
    elif a.cmd == 'measure':
        src, p = a.args; img = load(src); m = get_mask(img, a)
        med, tgt, d, _ = measure(img, m, ref_lab(p))
        print('%s %s: lit Lab %s  target %s  dE00 %.2f' % (src, p, np.round(med, 2), np.round(tgt, 2), d))
        if a.save_mask: Image.fromarray((m * 255).astype(np.uint8)).save(a.save_mask)
    elif a.cmd == 'fix':
        src, dst, p = a.args; img = load(src); m = get_mask(img, a)
        if a.save_mask: Image.fromarray((m * 255).astype(np.uint8)).save(a.save_mask)
        out, log = fix(img, m, ref_lab(p), keep=a.keep, dmax=a.max, aim=a.aim, shadow_min=a.shadow_min)
        Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst, quality=95)
        print('%s [%s] dE00 before %.2f -> after %.2f | hue %+.1f deg, chroma x%.2f | lit Lab %s -> %s' % (
            os.path.basename(dst), p, log['before']['dE00'], log['after']['dE00'], log['hue_rot_deg'], log['chroma_ratio'], log['before']['Lab'], log['after']['Lab']))
        print(json.dumps(log))
    else:
        raise SystemExit(__doc__)
