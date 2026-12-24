"""out23 composite kit. Every bottle pixel comes from the real opencap cut-outs.
Linear-light maths; sRGB in/out. Canvas is float32 linear RGB, HxWx3."""
import cv2, numpy as np, os, math
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # asset-studio
CUT22 = os.path.join(ROOT, 'out22-real', '_work', 'cut')
CUT23 = os.path.join(ROOT, 'out23', '_work', 'cut')
W, H = 1600, 2000

def s2l(x): x = np.asarray(x, np.float32) / 255.0; return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)
def l2s(x): x = np.clip(x, 0, 1); return np.where(x <= 0.0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - 0.055) * 255
def hexl(h): h = h.lstrip('#'); return s2l([int(h[i:i + 2], 16) for i in (0, 2, 4)])

# colour lock (from out22 LOG, re-exposed for light fields)
BOTTLE = {
    'aura_cap':   dict(f=CUT22 + '/aura_cap.png',   gain=1.30, wb=(1.010, 0.992, 1.035)),
    'aura_open':  dict(f=CUT22 + '/aura_open.png',  gain=1.30, wb=(1.050*1.116, 0.990*1.017, 0.950*0.872)),
    'bloom_cap':  dict(f=CUT22 + '/bloom_cap.png',  gain=1.30, wb=(0.985, 1.000, 1.020)),
    'bloom_open': dict(f=CUT22 + '/bloom_open.png', gain=1.30, wb=(0.985*1.09, 1.000*1.079, 1.020*1.063)),
    'aura_capface':  dict(f=CUT23 + '/aura_capface.png',  gain=1.30, wb=(1.010*1.457, 0.992*1.284, 1.035*1.069)),
    'bloom_capface': dict(f=CUT23 + '/bloom_capface.png', gain=1.30, wb=(0.985*1.353, 1.000*1.266, 1.020*1.175)),
}
_cache = {}
def load(name, gain=None):
    key = (name, gain)
    if key in _cache: return _cache[key]
    b = BOTTLE[name]
    im = np.array(Image.open(b['f']).convert('RGBA'))
    fam = 'aura' if name.startswith('aura') else 'bloom'
    exp, wbm = ({'aura': (1.85 / 1.62, (1.035, 1.0, 0.965)), 'bloom': (1.80 / 1.62, (0.975, 0.995, 1.035))})[fam]
    rgb = s2l(im[..., :3]) * (gain or b['gain']) * exp * np.array(b['wb'], np.float32) * np.array(wbm, np.float32)
    a = im[..., 3].astype(np.float32) / 255
    _cache[key] = (rgb.astype(np.float32), a.astype(np.float32))
    return _cache[key]

def canvas(color='#FBF8F4'):
    c = np.empty((H, W, 3), np.float32); c[:] = hexl(color); return c

# ---------- backgrounds ----------
def seamless(top, bottom, horizon=0.68, soft=0.10, floor_far=None):
    """eye-level infinity sweep: wall colour `top` -> floor colour `bottom`."""
    y = np.linspace(0, 1, H)[:, None]
    t = np.clip((y - horizon + soft) / (2 * soft), 0, 1); t = t * t * (3 - 2 * t)
    c = hexl(top)[None, None] * (1 - t[..., None]) + hexl(bottom)[None, None] * t[..., None]
    return np.repeat(c, W, 1).astype(np.float32)

def vgrad(top, bottom, gamma=1.0):
    y = (np.linspace(0, 1, H)[:, None] ** gamma)
    c = hexl(top)[None, None] * (1 - y[..., None]) + hexl(bottom)[None, None] * y[..., None]
    return np.repeat(c, W, 1).astype(np.float32)

def pool(c, cx, cy, r, gain=1.18, tint=None):
    """soft light pool (multiplicative) centred at cx,cy (fractions)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - cx * W) / (r * W)) ** 2 + ((yy - cy * H) / (r * W)) ** 2)
    m = np.exp(-d ** 2)[..., None]
    g = 1 + (gain - 1) * m
    if tint is not None: g = g * (1 - m * 0.5) + m * 0.5 * hexl(tint) / max(hexl(tint).max(), 1e-3) * gain
    return c * g

def vignette(c, k=0.12):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.75)) ** 2)
    return c * (1 - k * np.clip(d, 0, 1.4) ** 2)[..., None]

def paper(c, amt=0.018, seed=3):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 1.2) + 0.5 * cv2.GaussianBlur(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 6)
    n = cv2.resize(n, (W, H)); n /= n.std() + 1e-6
    return c * (1 + amt * n)[..., None]

def disc(c, cx, cy, r, color, soft=2.0, alpha=1.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    m = np.clip((r - d) / soft + 0.5, 0, 1)[..., None] * alpha
    return c * (1 - m) + hexl(color) * m

def load_bg(path, fit='cover', gain=1.0, sat=1.0, flip=False):
    im = Image.open(path).convert('RGB')
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    s = max(W / im.width, H / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    l, t = (im.width - W) // 2, (im.height - H) // 2
    a = np.array(im.crop((l, t, l + W, t + H)))
    a = cv2.addWeighted(a, 1.35, cv2.GaussianBlur(a, (0, 0), 1.2), -0.35, 0)
    c = s2l(a) * gain
    if sat != 1.0:
        lum = (c * np.array([0.2126, 0.7152, 0.0722])).sum(-1, keepdims=True); c = lum + (c - lum) * sat
    return c.astype(np.float32)

# ---------- bottle placement ----------
def _xform(rgb, a, height, angle, flip=False):
    """scale so un-rotated bottle is `height` px tall, rotate CCW by angle deg."""
    h0 = a.shape[0]; s = height / h0
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4
    rgb = cv2.resize(rgb, None, fx=s, fy=s, interpolation=interp)
    a = cv2.resize(a, None, fx=s, fy=s, interpolation=interp)
    if s > 1.02:  # mild re-sharpen after upscale
        rgb = np.clip(cv2.addWeighted(rgb, 1.25, cv2.GaussianBlur(rgb, (0, 0), 1.0), -0.25, 0), 0, None)
    if flip: rgb, a = rgb[:, ::-1].copy(), a[:, ::-1].copy()
    if angle:
        h, w = a.shape; c = (w / 2, h / 2)
        M = cv2.getRotationMatrix2D(c, angle, 1.0)
        cos, sin = abs(M[0, 0]), abs(M[0, 1]); nw, nh = int(h * sin + w * cos) + 4, int(h * cos + w * sin) + 4
        M[0, 2] += nw / 2 - c[0]; M[1, 2] += nh / 2 - c[1]
        prem = rgb * a[..., None]
        prem = cv2.warpAffine(prem, M, (nw, nh), flags=cv2.INTER_CUBIC, borderValue=0)
        a = np.clip(cv2.warpAffine(a, M, (nw, nh), flags=cv2.INTER_CUBIC, borderValue=0), 0, 1)
        rgb = prem / np.maximum(a[..., None], 1e-4)
    return rgb.astype(np.float32), a.astype(np.float32)

MASK = None
LAYERS = []
def layer(name, cx, cy, height, angle=0, gain=None, flip=False, blur=0.0, soften=0.35):
    """returns full-canvas (rgb, alpha) for a bottle centred at cx,cy (px)."""
    rgb, a = load(name, gain)
    rgb, a = _xform(rgb, a, height, angle, flip)
    if soften: rgb = cv2.GaussianBlur(rgb, (0, 0), soften)
    h, w = a.shape; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    R = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
    sx0, sy0 = max(0, -x0), max(0, -y0); dx0, dy0 = max(0, x0), max(0, y0)
    ww, hh = min(w - sx0, W - dx0), min(h - sy0, H - dy0)
    if ww > 0 and hh > 0:
        R[dy0:dy0 + hh, dx0:dx0 + ww] = rgb[sy0:sy0 + hh, sx0:sx0 + ww]
        A[dy0:dy0 + hh, dx0:dx0 + ww] = a[sy0:sy0 + hh, sx0:sx0 + ww]
    global MASK
    if MASK is None: MASK = np.zeros((H, W), np.float32)
    MASK = np.maximum(MASK, A)
    ys, xs = np.nonzero(A > 0.01)
    if len(ys): y0b, y1b, x0b, x1b = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; LAYERS.append(((y0b, x0b), R[y0b:y1b, x0b:x1b].astype(np.float16), (A[y0b:y1b, x0b:x1b] * 255).astype(np.uint8)))
    if blur > 0:
        prem = cv2.GaussianBlur(R * A[..., None], (0, 0), blur); A = cv2.GaussianBlur(A, (0, 0), blur)
        R = prem / np.maximum(A[..., None], 1e-4)
    return R, A

def integrate(c, R, A, env=None, wrap=0.10, amb=0.05):
    """light-wrap + ambient tint from surroundings, then over-composite."""
    if env is None: env = cv2.GaussianBlur(c, (0, 0), 40)
    edge = np.clip(A - cv2.erode(A, np.ones((5, 5), np.uint8)), 0, 1)
    edge = cv2.GaussianBlur(edge, (0, 0), 2)[..., None]
    R2 = R * (1 - amb) + R * env / np.maximum(env.mean((0, 1)), 1e-4) * amb
    R2 = R2 * (1 - wrap * edge) + env * wrap * edge
    return c * (1 - A[..., None]) + R2 * A[..., None]

def shade(c, mask, opacity, tint=(1, 1, 1)):
    """multiply a shadow mask (0..1) into the canvas."""
    m = np.clip(mask * opacity, 0, 0.95)[..., None]
    return c * (1 - m * (1 - np.array(tint, np.float32) * 0.0)) * (1 - 0) if False else c * (1 - m) + c * m * (1 - np.array([1, 1, 1]) + np.array(tint, np.float32) * 0.0)

def mul_shadow(c, mask, opacity, tint='#000000'):
    m = np.clip(mask * opacity, 0, 0.95)[..., None]
    col = hexl(tint) if isinstance(tint, str) else np.array(tint, np.float32)
    return c * (1 - m) + c * m * col * 0 + c * m * 0 if False else c * (1 - m * (1 - col * 0))

def drop(c, A, dx, dy, blur, opacity, tight=None):
    """top-down drop shadow of an object lying on the surface."""
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    s = cv2.warpAffine(A, M, (W, H)); s = cv2.GaussianBlur(s, (0, 0), blur)
    c = c * (1 - np.clip(s * opacity, 0, .9))[..., None]
    if tight:
        M = np.float32([[1, 0, dx * 0.25], [0, 1, dy * 0.25]])
        s2 = cv2.GaussianBlur(cv2.warpAffine(A, M, (W, H)), (0, 0), tight[0])
        c = c * (1 - np.clip(s2 * tight[1], 0, .9))[..., None]
    return c

def ellipse_shadow(c, cx, cy, rx, ry, blur, opacity):
    m = np.zeros((H, W), np.float32)
    cv2.ellipse(m, (int(cx), int(cy)), (max(1, int(rx)), max(1, int(ry))), 0, 0, 360, 1, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), blur)
    return c * (1 - np.clip(m * opacity, 0, .9))[..., None]

def cast(c, A, base_y, kx=0.55, ky=0.10, near=4, far=50, opacity=0.35):
    """eye-level cast shadow: silhouette sheared back/left from the base line, blur grows with distance."""
    ys, xs = np.nonzero(A > 0.5)
    if len(ys) == 0: return c
    top = ys.min(); hgt = base_y - top
    s = np.zeros((H, W), np.float32)
    # squash vertically about base, shear left
    M = np.float32([[1, kx * 1.0, -kx * base_y], [0, ky, base_y * (1 - ky)]])
    s = cv2.warpAffine(A, M, (W, H))
    out = np.zeros_like(s)
    for i, b in enumerate(np.linspace(near, far, 4)):
        out = np.maximum(out, cv2.GaussianBlur(s, (0, 0), b) * (1 - i * 0.18))
    yy = np.arange(H)[:, None]
    fade = np.clip(1 - (base_y - yy) / (hgt * ky * 1.2 + 1), 0, 1)
    out = out * fade
    out[A > 0.02] *= 0.0
    return c * (1 - np.clip(out * opacity, 0, .9))[..., None]

def standing(c, name, cx, base_y, height, angle=0, shadow=0.45, contact=0.55, flip=False, blur=0, gain=None, kx=0.55, ky=0.10, env=None):
    """bottle standing on a floor whose base touches base_y (eye-level)."""
    rgb, a = load(name, gain)
    w0 = a.shape[1] * height / a.shape[0]
    R, A = layer(name, cx, base_y - height / 2, height, angle, gain, flip, blur)
    c = cast(c, A, base_y, kx=kx, ky=ky, opacity=shadow)
    c = ellipse_shadow(c, cx, base_y - 2, w0 * 0.47, max(6, height * 0.014), 6 + blur, contact)
    c = ellipse_shadow(c, cx, base_y - 4, w0 * 0.58, height * 0.03, 22 + blur, contact * 0.45)
    # bounce: lift lower 14% a little with floor colour
    return integrate(c, R, A, env)

def floating(c, name, cx, cy, height, angle, floor_y=None, shadow=0.25, gain=None, flip=False, blur=0, env=None):
    R, A = layer(name, cx, cy, height, angle, gain, flip, blur)
    if floor_y:
        w0 = height * 0.55; dist = max(0, floor_y - (cy + height / 2))
        c = ellipse_shadow(c, cx - dist * 0.15, floor_y, w0 * (0.55 + dist / 2500), 14 + dist * 0.02, 18 + dist * 0.06, shadow * max(0.25, 1 - dist / 1500))
    return integrate(c, R, A, env)

def lying_td(c, name, cx, cy, height, angle, shadow=(26, -26, 22, 0.42), tight=(5, 0.5), gain=None, flip=False, env=None):
    """top-down: object lying flat on the surface, light from upper-right."""
    R, A = layer(name, cx, cy, height, angle, gain, flip)
    dx, dy, b, o = shadow
    c = drop(c, A, -abs(dx) if dx < 0 else -dx, abs(dy), b, o, tight)
    return integrate(c, R, A, env, wrap=0.06, amb=0.04)

def grain(c, amt=0.010, seed=7):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amt, (H, W)).astype(np.float32)
    ch = rng.normal(0, amt * 0.3, (H, W, 3)).astype(np.float32)
    return np.clip(c * (1 + n[..., None] + ch), 0, None)

def save(c, path, q=92):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray(l2s(grain(c)).astype(np.uint8)).save(path, quality=q, subsampling=0)
    global MASK
    if MASK is not None:
        md = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(path))), '_masks'); os.makedirs(md, exist_ok=True)
        Image.fromarray((np.clip(MASK, 0, 1) * 255).astype(np.uint8)).save(os.path.join(md, os.path.basename(path).replace('.jpg', '.png')))
        import pickle; pickle.dump(LAYERS, open(os.path.join(md, os.path.basename(path).replace('.jpg', '.pkl')), 'wb'))
    MASK = None; LAYERS.clear()
    return path

# ---------- procedural props ----------
def cylinder(c, cx, top_y, rx, ry, height, top='#F3EADF', side_l='#D9C8B2', side_r='#F1E6D8', env_floor=None):
    """matte plinth seen from slightly above. returns canvas, top-surface centre y."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # side
    inside = (np.abs(xx - cx) <= rx) & (yy >= top_y) & (yy <= top_y + height + ry * np.sqrt(np.clip(1 - ((xx - cx) / rx) ** 2, 0, 1)))
    t = np.clip((xx - (cx - rx)) / (2 * rx), 0, 1)[..., None]
    t = t ** 0.8
    side = hexl(side_l) * (1 - t) + hexl(side_r) * t
    m = inside.astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 0.8)[..., None]
    # floor contact shadow
    c = ellipse_shadow(c, cx - rx * 0.1, top_y + height + ry * 0.6, rx * 1.05, ry * 0.9, 18, 0.35)
    c = c * (1 - m) + side * m
    # top ellipse
    e = np.zeros((H, W), np.float32); cv2.ellipse(e, (int(cx), int(top_y)), (int(rx), int(ry)), 0, 0, 360, 1, -1, cv2.LINE_AA)
    e = cv2.GaussianBlur(e, (0, 0), 0.8)[..., None]
    tg = np.clip((xx - (cx - rx)) / (2 * rx), 0, 1)[..., None]
    topc = hexl(top) * (0.93 + 0.09 * tg)
    c = c * (1 - e) + topc * e
    return c

def drop_bead(c, cx, cy, r, color='#F7F2EA', squash=0.82, opacity=0.95, light=(0.55, -0.6)):
    """a small domed bead of milky serum seen from above, lit from upper-right."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (xx - cx) / r, (yy - cy) / (r * squash)
    d2 = dx * dx + dy * dy
    m = np.clip((1 - np.sqrt(d2)) * r / 1.5, 0, 1)
    # shadow
    c = ellipse_shadow(c, cx - r * 0.25, cy + r * 0.25, r * 1.02, r * squash, max(2, r * 0.25), 0.28 * opacity)
    z = np.sqrt(np.clip(1 - d2, 0, 1))
    nl = np.clip(dx * light[0] + dy * light[1] + z * 0.6, 0, 1)
    base = hexl(color)
    col = base[None, None] * (0.80 + 0.28 * nl[..., None])
    spec = np.exp(-(((dx - 0.35) ** 2 + (dy + 0.38) ** 2) / 0.018))[..., None] * 0.9
    col = col + spec
    mm = (m * opacity)[..., None]
    return c * (1 - mm) + col * mm

def smear(c, pts, width, color='#F7F2EA', opacity=0.97, seed=1, gloss=0.5):
    """thick cream stroke along a polyline (top-down), height-shaded, lit from upper-right."""
    hm = np.zeros((H, W), np.float32)
    pts = np.array(pts, np.float32)
    # densify
    P = []
    for i in range(len(pts) - 1):
        for t in np.linspace(0, 1, 60, endpoint=False): P.append(pts[i] * (1 - t) + pts[i + 1] * t)
    P.append(pts[-1]); P = np.array(P)
    n = len(P)
    for i, p in enumerate(P):
        tt = i / (n - 1)
        w = width * (0.35 + 0.65 * np.sin(np.pi * min(1, tt * 1.15)) ** 0.6)
        cv2.circle(hm, (int(p[0]), int(p[1])), int(max(2, w / 2)), 1.0, -1, cv2.LINE_AA)
    rng = np.random.default_rng(seed)
    ridge = cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), 9)
    ridge /= ridge.std() + 1e-6
    mask = cv2.GaussianBlur(hm, (0, 0), 1.2)
    h = cv2.GaussianBlur(hm, (0, 0), width * 0.12) * (1 + 0.10 * ridge)
    gy, gx = np.gradient(h * width * 0.5)
    nz = 1 / np.sqrt(gx * gx + gy * gy + 1)
    nx, ny = -gx * nz, -gy * nz
    L = np.array([0.5, -0.55, 0.67]); L /= np.linalg.norm(L)
    diff = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    hv = np.array([0.25, -0.3, 1.0]); hv = (L + hv / np.linalg.norm(hv)); hv /= np.linalg.norm(hv)
    spec = np.clip(nx * hv[0] + ny * hv[1] + nz * hv[2], 0, 1) ** 60 * gloss
    col = hexl(color)[None, None] * (0.72 + 0.34 * diff[..., None]) + spec[..., None]
    c = drop(c, mask, -10, 10, 10, 0.22)
    m = (mask * opacity)[..., None]
    return c * (1 - m) + col * m

# ---------- d'you glossy floor ----------
def reflect(c, R, A, base_y, strength=0.30, fade=320, blur=2.5):
    """mirror the placed layer about the floor line base_y (glossy floor)."""
    Rf = np.zeros_like(R); Af = np.zeros_like(A)
    by = int(base_y); n = min(by, H - by)
    Rf[by:by + n] = R[by - n:by][::-1]; Af[by:by + n] = A[by - n:by][::-1]
    yy = np.arange(H, dtype=np.float32)[:, None]
    g = np.clip(1 - (yy - by) / fade, 0, 1) ** 1.6; g[:by] = 0
    Af = Af * g
    prem = cv2.GaussianBlur(Rf * Af[..., None], (0, 0), blur); Af = cv2.GaussianBlur(Af, (0, 0), blur)
    Rf = prem / np.maximum(Af[..., None], 1e-4)
    m = (Af * strength)[..., None]
    return c * (1 - m) + Rf * m

def studio(top, bottom, floor, horizon=0.66, soft=0.06, glow=(0.55, 0.38, 0.6, 1.12)):
    """saturated d'you sweep: gradient wall, glossy floor of its own tone."""
    y = np.linspace(0, 1, H)[:, None]
    wall = hexl(top)[None, None] * (1 - y[..., None] / horizon) + hexl(bottom)[None, None] * (y[..., None] / horizon)
    t = np.clip((y - horizon + soft) / (2 * soft), 0, 1); t = (t * t * (3 - 2 * t))[..., None]
    fl = hexl(floor)[None, None] * (0.96 + 0.08 * np.clip((y[..., None] - horizon) / (1 - horizon), 0, 1))
    c = np.repeat(wall * (1 - t) + fl * t, W, 1).astype(np.float32)
    c = pool(c, *glow)
    return vignette(c, 0.08)

def stand_gloss(c, name, cx, base_y, height, angle=0, gain=None, blur=0, refl=0.30, contact=0.5):
    R, A = layer(name, cx, base_y - height / 2, height, angle, gain, False, blur)
    w0 = load(name, gain)[1].shape[1] * height / load(name, gain)[1].shape[0]
    c = reflect(c, R, A, base_y, refl, fade=height * 0.32, blur=2 + blur)
    c = ellipse_shadow(c, cx, base_y, w0 * 0.46, max(5, height * 0.01), 4 + blur, contact)
    c = ellipse_shadow(c, cx, base_y + 2, w0 * 0.6, height * 0.025, 18 + blur, contact * 0.4)
    return integrate(c, R, A, None, wrap=0.08, amb=0.07)
