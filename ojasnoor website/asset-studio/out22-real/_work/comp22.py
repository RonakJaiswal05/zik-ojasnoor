# Composite the REAL bottle cutouts (cut/*.png, from cut22.py) onto empty sets (sets/*.png, Codex).
# Set: Lanczos upscale to 1600x2000 + mild unsharp, optional mirror, grade (gain, tint, light falloff).
# Bottle: INTER_AREA downscale, global exposure gain + small WB only (colour checked with colorlock.py), surface
# bounce on the base, light wrap. Shadows: contact + occlusion + soft sheared cast shadow away from the key (right).
# Finish: one grain layer over everything.  usage: python comp22.py [frame ...]
import os, sys, json, numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUTD = os.path.abspath(os.path.join(HERE, '..')); MASKD = os.path.join(HERE, 'masks'); os.makedirs(MASKD, exist_ok=True)
W, H = 1600, 2000

def s2l(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def l2s(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)

def load_set(name, mirror):
    im = Image.open(os.path.join(HERE, 'sets', name + '.png')).convert('RGB')
    if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    bl = cv2.GaussianBlur(a, (0, 0), 1.2)
    return np.clip(a + 0.35 * (a - bl), 0, 1)

def ellipse(cx, cy, rx, ry, sig):
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, (int(cx), int(cy)), (max(int(rx), 1), max(int(ry), 1)), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
    return cv2.GaussianBlur(m, (0, 0), sig)

def place(p):
    cut = np.asarray(Image.open(os.path.join(HERE, 'cut', p['bottle'] + '.png'))).astype(np.float32) / 255
    ys = np.where(cut[..., 3].max(1) > 0.5)[0]; xs = np.where(cut[..., 3].max(0) > 0.5)[0]
    hb = ys.max() - ys.min(); s = p['height'] / hb
    nw, nh = int(round(cut.shape[1] * s)), int(round(cut.shape[0] * s))
    rgb = cv2.resize(cut[..., :3], (nw, nh), interpolation=cv2.INTER_AREA)
    a = cv2.resize(cut[..., 3], (nw, nh), interpolation=cv2.INTER_AREA)
    rgb = cv2.GaussianBlur(rgb, (0, 0), p.get('soften', 0.35))
    # canvas position: bottom of the solid silhouette at base_y, centre of silhouette at cx
    by = ys.max() * s; cxs = (xs.min() + xs.max()) / 2 * s
    ox, oy = int(round(p['cx'] - cxs)), int(round(p['base_y'] - by))
    C = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
    C[oy:oy + nh, ox:ox + nw] = rgb; A[oy:oy + nh, ox:ox + nw] = a
    bw = (xs.max() - xs.min()) * s
    return C, A, bw, p['height']

def cast_shadow(A, cx, by, bh, kx, ky, op, near_sig, far_sig):
    M = np.float32([[1, kx, -kx * by], [0, ky, by * (1 - ky)]])
    sh = cv2.warpAffine(A, M, (W, H), flags=cv2.INTER_LINEAR)
    sh[int(by) + 2:] = 0
    sigs = [near_sig, (near_sig + far_sig) / 2, far_sig]
    bl = [cv2.GaussianBlur(sh, (0, 0), s) for s in sigs]
    yy = np.arange(H, dtype=np.float32)[:, None]
    d = np.clip((by - yy) / max(ky * bh, 1), 0, 1)                # 0 at the base, 1 at the shadow's far end
    w0 = np.clip(1 - 2 * d, 0, 1); w2 = np.clip(2 * d - 1, 0, 1); w1 = 1 - w0 - w2
    s = bl[0] * w0 + bl[1] * w1 + bl[2] * w2
    return s * op * (1 - 0.65 * d)

def render(name, p):
    S = load_set(p['set'], p.get('mirror', False))
    lin = s2l(S)
    # set grade: gain, tint, horizontal light falloff (key from the right), vignette
    lin *= np.array(p.get('set_gain', [1, 1, 1]), np.float32)
    Yl = (lin @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
    lin = np.clip(Yl + p.get('set_sat', 1.0) * (lin - Yl), 0, None)
    xx = np.linspace(0, 1, W, dtype=np.float32)[None, :]; yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    lin *= (1 - p.get('falloff_l', 0.0) * (1 - xx) ** 1.5)[..., None]
    r = np.sqrt(((xx - 0.55) / 0.75) ** 2 + ((yy - 0.55) / 0.85) ** 2)
    lin *= (1 - p.get('vignette', 0.15) * np.clip(r, 0, 1.4) ** 2)[..., None]
    bottles = p['bottles']
    placed = [place(b) for b in bottles]
    # shadows first (all bottles), on the set
    shade = np.zeros((H, W), np.float32)
    for b, (C, A, bw, bh) in zip(bottles, placed):
        cx, by = b['cx'], b['base_y']
        sh = p.get('shadow', {})
        shade = 1 - (1 - shade) * (1 - cast_shadow(A, cx, by, bh, sh.get('kx', 0.35), sh.get('ky', 0.12), sh.get('op', 0.38),
                                                 sh.get('near', 4), sh.get('far', 45)))
        ao = ellipse(cx - 0.03 * bw, by - 0.01 * bw, 0.55 * bw, 0.075 * bw, 0.045 * bw) * sh.get('ao', 0.50)
        ct = ellipse(cx + 0.01 * bw, by - 0.004 * bw, 0.38 * bw, 0.03 * bw, 0.014 * bw) * sh.get('contact', 0.92)
        shade = 1 - (1 - shade) * (1 - ao) * (1 - ct)
    tint = np.array(p.get('shadow_tint', [1.0, 1.0, 1.0]), np.float32)
    lin *= 1 - np.clip(shade, 0, 0.92)[..., None] * tint
    # bottles
    masks = []
    for b, (C, A, bw, bh) in zip(bottles, placed):
        cl = s2l(C) * b.get('gain', 1.0) * np.array(b.get('wb', [1, 1, 1]), np.float32)
        # surface bounce into the base (warm/cool from the stone): rises over the lower 16%, falls off again in the
        # last 2% so the very bottom stays dark where it meets the surface (occlusion)
        by = b['base_y']; Y_ = yy * H
        t = np.clip((Y_ - (by - 0.16 * bh)) / (0.11 * bh), 0, 1) ** 1.5 * np.clip((by - Y_) / (0.025 * bh), 0, 1)
        surf = np.median(lin[int(by) + 10:int(by) + 40, int(b['cx'] - bw):int(b['cx'] + bw)].reshape(-1, 3), 0)
        surf = surf / max(surf.mean(), 1e-4)
        cl *= (1 + t[..., None] * (b.get('bounce', 0.12) * (surf - 1) + b.get('base_lift', 0.0)))
        # light wrap: the background bleeds a hair over the outer edge
        bgb = cv2.GaussianBlur(lin, (0, 0), 6)
        edge = np.clip(A - cv2.erode(A, np.ones((5, 5), np.uint8)), 0, 1) * (A > 0.02)
        cl = cl * (1 - 0.18 * edge[..., None]) + bgb * 0.18 * edge[..., None]
        lin = lin * (1 - A[..., None]) + cl * A[..., None]
        masks.append(A)
    out = l2s(lin)
    # one grain layer over everything (luma + a little chroma), slightly soft like film/sensor grain
    rng = np.random.default_rng(22)
    g = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 0.6) * p.get('grain', 0.010)
    gc = cv2.GaussianBlur(rng.normal(0, 1, (H, W, 3)).astype(np.float32), (0, 0), 0.9) * p.get('grain', 0.010) * 0.35
    out = np.clip(out + g[..., None] + gc, 0, 1)
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(os.path.join(OUTD, name + '.jpg'), quality=92, subsampling=0)
    for i, A in enumerate(masks):
        Image.fromarray(((A > 0.5) * 255).astype(np.uint8)).save(os.path.join(MASKD, '%s_%d.png' % (name, i)))
    print('wrote', name)

if __name__ == '__main__':
    P = json.load(open(os.path.join(HERE, 'frames22.json')))
    for k, v in P.items():
        if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
        render(k, v)
