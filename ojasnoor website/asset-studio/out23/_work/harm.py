"""Put the EXACT bottle back into an AI-relit image.
bottle pixels = our real cut-out * low-frequency lighting ratio taken from the AI image (shape+label untouched);
everything outside the bottle = AI image (shadows, reflections, bounce, mood). Things the AI put IN FRONT of the
bottle (satin, splash, cream) are kept only where they are clearly not bottle-coloured."""
import sys, os, cv2, numpy as np
from PIL import Image
from kit import s2l, l2s
W, H = 1600, 2000
def rd(p): return np.array(Image.open(p).convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)
def nblur(x, m, s):
    num = cv2.GaussianBlur(x * m[..., None], (0, 0), s); den = cv2.GaussianBlur(m, (0, 0), s)[..., None]
    return num / np.maximum(den, 1e-4)
def align(ref, mov):
    a = cv2.cvtColor(cv2.resize(ref, (400, 500)).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    b = cv2.cvtColor(cv2.resize(mov, (400, 500)).astype(np.uint8), cv2.COLOR_RGB2GRAY).astype(np.float32)
    M = np.eye(2, 3, dtype=np.float32)
    try: _, M = cv2.findTransformECC(a, b, M, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
    except cv2.error: return mov, None
    M[:, 2] *= 4
    return cv2.warpAffine(mov, M, (W, H), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REFLECT), M
def run(comp, mask, ai, out, occl=True, sigma=22, debug=None):
    C = rd(comp); G = rd(ai); M = np.array(Image.open(mask).convert('L')).astype(np.float32) / 255
    G, T = align(C, G)
    Cl, Gl = s2l(C), s2l(G)
    core = cv2.erode((M > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8)).astype(np.float32)
    ratio = nblur(Gl, core, sigma) / np.maximum(nblur(Cl, core, sigma), 1e-4)
    ratio = np.clip(ratio, 0.35, 2.2)
    B = Cl * ratio                                     # exact bottle, AI lighting
    keep = M.copy()
    if occl:
        d = np.abs(cv2.GaussianBlur(B, (0, 0), 4) - cv2.GaussianBlur(Gl, (0, 0), 4)).sum(2) / np.maximum(cv2.GaussianBlur(B, (0, 0), 4).sum(2), 1e-3)
        oc = ((d > 0.30) & (M > 0.5)).astype(np.uint8)
        oc = cv2.morphologyEx(oc, cv2.MORPH_OPEN, np.ones((7, 7), np.uint8))
        n, lab, st, _ = cv2.connectedComponentsWithStats(oc)
        big = np.zeros_like(oc)
        for i in range(1, n):
            if st[i, cv2.CC_STAT_AREA] > 1500: big[lab == i] = 1
        big = cv2.GaussianBlur(big.astype(np.float32), (0, 0), 3)
        keep = M * (1 - big)
    out_l = Gl * (1 - keep[..., None]) + B * keep[..., None]
    Image.fromarray(l2s(out_l).astype(np.uint8)).save(out, quality=93, subsampling=0)
    if debug:
        dbg = l2s(out_l).astype(np.uint8).copy(); dbg[(M > 0.5) & (keep < 0.5)] = [255, 0, 0]
        Image.fromarray(dbg).resize((400, 500)).save(debug)
    return out
if __name__ == '__main__':
    n = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else 'scenes'
    os.makedirs('../final', exist_ok=True)
    run(f'../{src}/{n}.jpg', f'../_masks/{n}.png', f'../_harm/h1-{n}.png', f'../final/{n}.jpg', debug=f'../test/dbg-{n}.jpg'); print('ok', n)
