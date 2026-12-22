# Real-label transfer, 21 Dec round (replaces labelfix.py for in-scene bottles; DIRECTION-21Dec rule 2).
# Why a new one: labelfix.py aligns the whole cut-out (cap included) with one similarity transform, so on a
# generated bottle with slightly different proportions the label lands a few px off; its occlusion test also
# treats jaali shadows as occluders, so the model's own text survives under every shadow (ghost double text),
# and its brightness-only relight turned the ink navy under moonlight.
#
# Method:
#   1. Reference label = the opencap studio photo (oc-7440 Aura, oc-7421 Bloom: same camera family, front-on,
#      label ~420 px wide = the scale of our 1600x2000 frames). Ink layer = ref / ref-plastic (per channel),
#      i.e. the print as a reflectance multiplier (maroon ink < 1, the pale sub-line > 1, plain plastic = 1).
#   2. Align: SIFT on the label only (ref crop vs the bottle ROI), homography + RANSAC, then ECC refinement.
#   3. Remove the model's drawn text: pixels that differ from the local text-free plastic (morphological
#      closing/opening) are replaced by that plastic; everything else (jaali shadows, grain) stays untouched.
#   4. Result = clean plastic x warped real ink layer, feathered inside the label box. The scene's own light and
#      lattice shadows shade the real print because the print is applied as a multiplier.
# usage: python labelfix21.py <aura|bloom> <in> <out> --roi x0,y0,x1,y1 [--mask bottle.png] [--dbg dbg.png] [--clean-pad 0.08] [--sharpen 0.6]
import sys, os, argparse
import numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
REF = {  # file, label box (x0, y0, x1, y1) inside the bottle body, measured on the photo
    'aura': ('reference/opencap/oc-7440.jpg', (548, 728, 978, 1228)),
    'bloom': ('reference/opencap/oc-7421.jpg', (548, 728, 978, 1228)),
}

def load(p): return np.asarray(Image.open(p).convert('RGB')).astype(np.float32) / 255

def plastic(img, k):
    """Text-free plastic: closing removes dark print, opening removes light print; then a light blur."""
    ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    c = np.stack([cv2.morphologyEx(img[..., i], cv2.MORPH_CLOSE, ker) for i in range(3)], -1)
    c = np.stack([cv2.morphologyEx(c[..., i], cv2.MORPH_OPEN, ker) for i in range(3)], -1)
    return cv2.GaussianBlur(c, (0, 0), k / 5)

def ref_layer(p):
    f, (x0, y0, x1, y1) = REF[p]
    ref = load(os.path.join(ROOT, f))
    P = plastic(ref, 25)
    ratio = np.clip(ref / np.maximum(P, 1e-3), 0, 3)
    return ref, ratio, (x0, y0, x1, y1)

def align(ref, box, gen, roi):
    x0, y0, x1, y1 = box; rx0, ry0, rx1, ry1 = roi
    a = cv2.cvtColor((ref[y0:y1, x0:x1] * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    b = cv2.cvtColor((gen[ry0:ry1, rx0:rx1] * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY)
    cl = cv2.createCLAHE(2.0, (8, 8)); a2, b2 = cl.apply(a), cl.apply(b)
    sift = cv2.SIFT_create(nfeatures=8000)
    k1, d1 = sift.detectAndCompute(a2, None); k2, d2 = sift.detectAndCompute(b2, None)
    mt = cv2.BFMatcher().knnMatch(d1, d2, k=2)
    good = [m for m, n in (x for x in mt if len(x) == 2) if m.distance < 0.8 * n.distance]
    if len(good) < 12: raise SystemExit('labelfix21: only %d matches - label not found' % len(good))
    p1 = np.float32([k1[m.queryIdx].pt for m in good]) + [x0, y0]
    p2 = np.float32([k2[m.trainIdx].pt for m in good]) + [rx0, ry0]
    Hm, inl = cv2.findHomography(p1, p2, cv2.RANSAC, 3.0, maxIters=20000)
    ni = int(inl.sum())
    # ECC refinement on the label crop (intensity, homography)
    try:
        H0 = Hm.astype(np.float32)
        tgt = cv2.cvtColor((gen * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
        src = cv2.cvtColor((ref * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
        # ECC wants warp from template(=target coords) to input; use inverse mapping on the target crop
        T = cv2.warpPerspective(src, H0, (gen.shape[1], gen.shape[0]))
        m = np.zeros_like(tgt, np.uint8)
        c = cv2.perspectiveTransform(np.float32([[[x0, y0]], [[x1, y0]], [[x1, y1]], [[x0, y1]]]), H0)
        cv2.fillConvexPoly(m, c.astype(np.int32).reshape(-1, 2), 255)
        W = np.eye(3, dtype=np.float32)
        _, W = cv2.findTransformECC(cv2.GaussianBlur(T, (0, 0), 1), cv2.GaussianBlur(tgt, (0, 0), 1), W,
                                    cv2.MOTION_HOMOGRAPHY, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), m, 5)
        H1 = W @ H0                      # T(x) ~ tgt(W x): ref -> H0 -> W
        # keep ECC only if it is a small correction
        c1 = cv2.perspectiveTransform(np.float32([[[x0, y0]], [[x1, y1]]]), H1)
        c0 = cv2.perspectiveTransform(np.float32([[[x0, y0]], [[x1, y1]]]), H0)
        if np.abs(c1 - c0).max() < 12: Hm = H1
    except cv2.error:
        pass
    return Hm, len(good), ni

def fix(p, src, dst, roi, dbg=None, clean_pad=0.08, body=None, sharpen=0.6):
    gen = load(src); H, W = gen.shape[:2]
    ref, ratio, box = ref_layer(p)
    Hm, ng, ni = align(ref, box, gen, roi)
    x0, y0, x1, y1 = box
    corners = cv2.perspectiveTransform(np.float32([[[x0, y0]], [[x1, y0]], [[x1, y1]], [[x0, y1]]]), Hm).reshape(-1, 2)
    wbox = np.linalg.norm(corners[1] - corners[0]); sc = wbox / (x1 - x0)
    print('%s: matches %d, inliers %d, label scale %.3f, corners %s' % (os.path.basename(src), ng, ni, sc, np.round(corners).astype(int).tolist()))
    # label masks in target space
    box_m = np.zeros(ref.shape[:2], np.float32); box_m[y0:y1, x0:x1] = 1
    box_m = cv2.GaussianBlur(box_m, (0, 0), 6) * box_m
    wm = cv2.warpPerspective(box_m, Hm, (W, H), flags=cv2.INTER_LINEAR)
    wr = cv2.warpPerspective(ratio, Hm, (W, H), flags=cv2.INTER_LANCZOS4, borderValue=(1, 1, 1))
    wr = np.clip(wr + sharpen * (wr - cv2.GaussianBlur(wr, (0, 0), 1.0)), 0, 3)   # the studio photo is a touch soft
    # clean region = label box grown by clean_pad (the model may draw its text a little bigger/offset)
    px, py = clean_pad * (x1 - x0), clean_pad * (y1 - y0)
    cl_m = np.zeros(ref.shape[:2], np.float32)
    cl_m[int(max(y0 - 0.25 * py, 0)):int(y1 + py), int(max(x0 - px, 0)):int(x1 + px)] = 1   # small top pad: never touch the cap seam
    wcl = cv2.warpPerspective(cl_m, Hm, (W, H)) > 0.5
    if body is not None:                    # never clean outside the bottle body (its silhouette edge is not print)
        wcl &= cv2.erode(body.astype(np.uint8), np.ones((13, 13), np.uint8)) > 0
    # 3. remove the model's text: deviations from the local text-free plastic
    k = max(11, int(15 * sc) | 1)          # ~2x the widest stroke: removes print, keeps jaali shadow shapes
    Pg = plastic(gen, k)
    Yw = np.array([0.2126, 0.7152, 0.0722], np.float32)
    rel = (gen @ Yw) / np.maximum(Pg @ Yw, 1e-3)
    chroma = np.abs((gen - Pg)).max(-1)
    txt = ((rel < 0.93) | (rel > 1.05) | (chroma > 0.06)) & wcl
    txt = cv2.dilate(txt.astype(np.uint8), np.ones((5, 5), np.uint8))
    # fill the strokes from their surroundings (Telea inpaint keeps shadow edges better than the closing)
    g8 = (np.clip(gen, 0, 1) * 255 + 0.5).astype(np.uint8)
    inp = cv2.inpaint(g8, txt, 6, cv2.INPAINT_TELEA).astype(np.float32) / 255
    tw = cv2.GaussianBlur(txt.astype(np.float32), (0, 0), 1.0)[..., None]
    clean = gen * (1 - tw) + inp * tw
    # 4. real print as a multiplier, over the clean plastic; keep the generated grain where there is no print
    hf = gen - cv2.GaussianBlur(gen, (0, 0), 1.0)
    inkw = np.clip(np.abs(1 - wr).max(-1) * 5, 0, 1)[..., None]
    lab = clean * wr + hf * (1 - inkw) * (1 - tw)
    res = clean.copy()
    res = res * (1 - wm[..., None]) + np.clip(lab, 0, 1) * wm[..., None]
    Image.fromarray((np.clip(res, 0, 1) * 255 + 0.5).astype(np.uint8)).save(dst, quality=95)
    if dbg:
        xs, ys = corners[:, 0], corners[:, 1]; pad = 40
        c = (slice(int(max(ys.min() - pad, 0)), int(ys.max() + pad)), slice(int(max(xs.min() - pad, 0)), int(xs.max() + pad)))
        sb = np.concatenate([gen[c], np.ones((gen[c].shape[0], 8, 3)), res[c]], 1)
        Image.fromarray((np.clip(sb, 0, 1) * 255).astype(np.uint8)).save(dbg)
    return Hm

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('product'); ap.add_argument('src'); ap.add_argument('dst')
    ap.add_argument('--roi', required=True); ap.add_argument('--dbg'); ap.add_argument('--clean-pad', type=float, default=0.08)
    ap.add_argument('--mask', help='bottle mask PNG (e.g. from colorlock --save-mask); limits text removal to the body')
    ap.add_argument('--sharpen', type=float, default=0.6)
    a = ap.parse_args()
    body = np.asarray(Image.open(a.mask).convert('L')) > 127 if a.mask else None
    fix(a.product, a.src, a.dst, [int(v) for v in a.roi.split(',')], a.dbg, a.clean_pad, body, a.sharpen)
