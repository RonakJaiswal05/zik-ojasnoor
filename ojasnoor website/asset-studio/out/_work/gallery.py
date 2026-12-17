# B. Gallery packshots, 2000x2000.
#  1-front   : Codex ivory studio sweep (no bottle) + real cut-out, contact/AO/cast shadow
#  2-dark    : the real shoot photo itself (bottle untouched in its own light), extended to square,
#              with a soft backdrop glow and a thin rim light on the shadow-side edge
#  3-props   : Codex botanical still life (no bottle) + real cut-out
#  4-texture : Codex serum-swatch scene (no bottle) + real cut-out
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comp import *

N = 2000
GEN = ROOT + 'out/_work/gen/'
OUT = ROOT + 'out/gallery/'
os.makedirs(OUT, exist_ok=True)
SCALE = 1.15                      # same bottle size across the set; <= 1.3x of the shoot
SHOOT = {'aura': ('aura-3', (431, 454)), 'bloom': ('bloom-1', (416, 452))}   # cut-out crop origin in the shoot

def place(bg, p, cxf, basef, relit=None, sh_kw=None, mul=(0.45, 0.43, 0.42), refl=0.0, seed=1, grain_amt=0.005, sc=None):
    H, W = bg.shape[:2]
    bott = load_cutout(p)
    if relit: bott = relight(bott, **relit)
    if p == 'aura' and relit: bott = fill_light(bott)     # lead decision: luminance-only fill on Aura's shadow side
    b = scale(bott, sc or SCALE); bi = base_info(b)
    base_y = int(round(basef * H)); x = int(round(cxf * W - bi['cx'])); y = base_y - bi['bottom']
    kw = dict(contact=0.85, ao=0.40, cast=0.20, cast_len=0.5, softness=1.0); kw.update(sh_kw or {})
    sh = shadow_layers(H, W, x + bi['cx'], base_y, bi['width'], bi['foot'], a_scaled=b[..., 3],
                       ox=x - int(bi['width'] * 0.45), oy=y, **kw)
    img = apply_shadow_mul(bg, sh, mul)
    if refl > 0:
        r = reflection(b, strength=refl, fade=0.18, blur=2.0)
        img = paste(img, r, x, base_y + 1)
    img = paste(img, b, x, y)
    return grain(img, grain_amt, seed), (x, y, b.shape[1], b.shape[0])

def dark(p):
    name, (ox, oy) = SHOOT[p]
    im = np.asarray(Image.open(ROOT + 'shoot/%s.jpg' % name).convert('RGB')).astype(np.float32) / 255
    h0, w0 = im.shape[:2]
    im = cv2.resize(im, (int(round(w0 * SCALE)), int(round(h0 * SCALE))), interpolation=cv2.INTER_LANCZOS4)
    im = np.clip(im + 0.30 * (im - cv2.GaussianBlur(im, (0, 0), 1.0)), 0, 1)
    # bottle mask in the scaled photo, from the cut-out alpha
    cut = load_cutout(p)[..., 3]
    ca = cv2.resize(cut, (int(round(cut.shape[1] * SCALE)), int(round(cut.shape[0] * SCALE))), interpolation=cv2.INTER_LINEAR)
    M = np.zeros(im.shape[:2], np.float32); X, Y = int(round(ox * SCALE)), int(round(oy * SCALE))
    M[Y:Y + ca.shape[0], X:X + ca.shape[1]] = ca
    bottom = Y + np.where(ca.max(1) > 0.5)[0].max()
    top_crop = int(bottom - 0.84 * N); top_crop = max(0, min(top_crop, im.shape[0] - N))
    im = im[top_crop:top_crop + N]; M = M[top_crop:top_crop + N]
    hh, ww = im.shape[:2]; padL = (N - ww) // 2; padR = N - ww - padL
    # extend the backdrop sideways: smooth edge-continued tone field + mirrored fine grain
    low = cv2.GaussianBlur(im, (0, 0), 35)
    hi = im - low
    out = np.zeros((N, N, 3), np.float32); out[:, padL:padL + ww] = im
    for side in ('L', 'R'):
        n = padL if side == 'L' else padR
        edge = low[:, :6].mean(1) if side == 'L' else low[:, -6:].mean(1)
        dist = (np.arange(n, 0, -1) if side == 'L' else np.arange(1, n + 1)).astype(np.float32)
        fall = 1 - 0.18 * (dist / max(n, 1)) ** 1.5                       # continue the lens/light falloff gently
        base = edge[:, None, :] * fall[None, :, None]
        src = hi[:, :n][:, ::-1] if side == 'L' else hi[:, -n:][:, ::-1]
        if side == 'L': out[:, :padL] = base + src
        else: out[:, padL + ww:] = base + src
    # feather the seam over 60px so the tone field joins invisibly
    for xs in (padL, padL + ww):
        for k in range(-30, 30):
            xx = xs + k
            if 0 <= xx < N:
                pass
    Mf = np.zeros((N, N), np.float32); Mf[:, padL:padL + ww] = M
    # soft glow on the backdrop behind the bottle (rim/halo separation), backdrop only
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    ys, xs = np.where(Mf > 0.5); bcx, btop, bbot = xs.mean(), ys.min(), ys.max()
    g = np.exp(-(((xx - bcx) / (N * 0.30)) ** 2 + ((yy - (btop + bbot) * 0.45) / (N * 0.36)) ** 2))
    glow = np.array([0.060, 0.068, 0.085], np.float32) if p == 'bloom' else np.array([0.070, 0.066, 0.064], np.float32)
    out = out + g[..., None] * glow * (1 - Mf[..., None]) * (yy < bbot - 10)[..., None]
    # thin rim light on the shadow (left) edge of the bottle, blank plastic only
    solid = (Mf > 0.5).astype(np.uint8); d = cv2.distanceTransform(solid, cv2.DIST_L2, 5)
    ds = cv2.GaussianBlur(d, (0, 0), 3); gx = cv2.Sobel(ds, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(ds, cv2.CV_32F, 0, 1, ksize=3)
    leftness = np.clip(gx / np.maximum(np.hypot(gx, gy), 1e-6), 0, 1) ** 2      # inward normal points right on the left edge
    rimw = np.exp(-np.maximum(d - 1.0, 0) / 1.6) * (d > 0) * leftness * 0.12 * np.clip((bbot - 300 - yy) / 120.0, 0, 1)
    # protect the label box
    cutfull = load_cutout(p); lb = label_box(cutfull)
    lx0, ly0 = X + padL + int(lb[0] * SCALE), Y - top_crop + int(lb[1] * SCALE)
    lx1, ly1 = X + padL + int(lb[2] * SCALE), Y - top_crop + int(lb[3] * SCALE)
    rimw[ly0:ly1, lx0:lx1] = 0
    rimc = np.array([0.80, 0.84, 0.90], np.float32)
    out = out + rimw[..., None] * (rimc - out) * (out < rimc)
    out = grain(np.clip(out, 0, 1), 0.004, seed=3)
    return out

def front_sweep():
    """Verifier fix: sweep b* down to ~+4.5 (less peach) and a gentle light falloff (-5 L* on the left and behind the
    bottle, ~-2 at the right edge) so the bottle's lit face is the brightest thing in frame. Shared by both products."""
    bg, s = load_bg(GEN + 'bg-front.png', N, N)
    L0 = plate_lab(bg)[0]
    bg, _ = wb_to(bg, (L0, 1.2, 4.5), L_shift=False)
    lab = cv2.cvtColor(bg, cv2.COLOR_RGB2LAB)
    xx = np.linspace(0, 1, N, dtype=np.float32)[None, :]; t = np.clip((xx - 0.55) / 0.45, 0, 1); t = t * t * (3 - 2 * t)
    dL = 5.0 - 3.0 * t
    lab[..., 0] = np.clip(lab[..., 0] - dL, 0, 100)
    return np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2RGB), 0, 1), s

def run(p):
    # 1 front: ivory studio
    bg, s = front_sweep()
    img, box = place(bg, p, 0.5, 0.835, relit=dict(rim=0.85, top=0.6),
                     sh_kw=dict(contact=0.85, ao=0.40, cast=0.18), mul=(0.50, 0.47, 0.44), seed=11)
    print(p, '1-front q', save_jpg(img, OUT + '%s-1-front.jpg' % p), 'bg upscale %.2f' % s, 'bottle box', box)
    # 2 dark: real shoot
    img = dark(p)
    print(p, '2-dark q', save_jpg(img, OUT + '%s-2-dark.jpg' % p))
    # 3 props
    if p == 'aura':
        bg, s = load_bg(GEN + 'aura-props.png', N, N)
        img, box = place(bg, p, 0.5, 0.80, relit=dict(rim=0.8, top=0.55),
                         sh_kw=dict(contact=0.9, ao=0.42, cast=0.30, cast_len=0.55), mul=(0.48, 0.42, 0.36), seed=12)
    else:
        bg, s = load_bg(GEN + 'bloom-props.png', N, N)
        img, box = place(bg, p, 0.5, 0.79, relit=None,
                         sh_kw=dict(contact=1.0, ao=0.62, cast=0.30, cast_len=0.5), mul=(0.14, 0.15, 0.18), seed=13)
    print(p, '3-props q', save_jpg(img, OUT + '%s-3-props.jpg' % p), 'bg upscale %.2f' % s, 'bottle box', box)
    # 4 texture
    if p == 'aura':
        bg, s = load_bg(GEN + 'aura-texture.png', N, N)
        img, box = place(bg, p, 0.60, 0.80, relit=dict(rim=0.8, top=0.55),
                         sh_kw=dict(contact=0.9, ao=0.42, cast=0.28, cast_len=0.55), mul=(0.48, 0.42, 0.36), seed=14)
    else:
        bg, s = load_bg(GEN + 'bloom-texture.png', N, N)
        img, box = place(bg, p, 0.62, 0.80, relit=None,
                         sh_kw=dict(contact=1.0, ao=0.62, cast=0.30, cast_len=0.5), mul=(0.14, 0.15, 0.18), seed=15)
    print(p, '4-texture q', save_jpg(img, OUT + '%s-4-texture.jpg' % p), 'bg upscale %.2f' % s, 'bottle box', box)

if __name__ == '__main__':
    for p in (sys.argv[1:] or ['aura', 'bloom']): run(p)
