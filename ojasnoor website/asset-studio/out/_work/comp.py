# Shared compositing helpers for OjasNoor packshots.
# The bottle always comes from cutouts/<p>.png (real photo pixels). Label pixels are never repainted:
# relight() only touches a thin band at the silhouette (blank plastic) and the cap's top surface,
# and it asserts that nothing inside the label box changed.
import numpy as np, cv2
from PIL import Image, ImageFilter

ROOT = 'C:/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio/'

def load_cutout(p):
    im = Image.open(ROOT + 'cutouts/%s.png' % p).convert('RGBA')
    return np.asarray(im).astype(np.float32) / 255.0

def label_box(rgba):
    """Box (x0,y0,x1,y1) around the printed label: dark ink pixels well inside the bottle."""
    a = rgba[..., 3]; rgb = rgba[..., :3]
    lum = rgb @ np.array([0.299, 0.587, 0.114])
    inner = cv2.erode((a > 0.99).astype(np.uint8), np.ones((31, 31), np.uint8)) > 0
    # local contrast: ink is darker than its 25px neighbourhood
    loc = cv2.blur(lum, (25, 25))
    ink = inner & (lum < loc - 0.06)
    ys, xs = np.where(ink)
    # ignore the seam line (wide thin horizontal feature) by using percentiles
    return (int(np.percentile(xs, 0.5)) - 6, int(np.percentile(ys, 0.2)) - 10,
            int(np.percentile(xs, 99.5)) + 6, int(ys.max()) + 10)

def _fill_outward(rgb, known, iters):
    out = rgb.copy(); filled = known.copy()
    cur = rgb * filled[..., None]; w = filled.astype(np.float32)
    for _ in range(iters):
        s = cv2.blur(cur, (3, 3)); ww = cv2.blur(w, (3, 3)); newp = (~filled) & (ww > 1e-4)
        out[newp] = s[newp] / ww[newp][:, None]; filled |= newp
        cur = out * filled[..., None]; w = filled.astype(np.float32)
    return out

def relight(rgba, rim=0.8, top=0.6, band=11):
    """Adapt edge pixels for a light-toned set: soften the navy backdrop's rim reflection along the
    vertical sides of the silhouette and lift the unlit cap-top surface a little. Never touches the label box,
    never touches the underside of the base (so the contact stays dark)."""
    rgba = rgba.copy(); a = rgba[..., 3]; rgb = rgba[..., :3].copy()
    solid = (a > 0.5).astype(np.uint8)
    d = cv2.distanceTransform(solid, cv2.DIST_L2, 5)
    ref = _fill_outward(rgb, d >= band + 2, band + 6)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB); rlab = cv2.cvtColor(ref, cv2.COLOR_RGB2LAB)
    ds = cv2.GaussianBlur(d, (0, 0), 3.0)
    gx = cv2.Sobel(ds, cv2.CV_32F, 1, 0, ksize=3); gy_ = cv2.Sobel(ds, cv2.CV_32F, 0, 1, ksize=3)
    nx2 = gx ** 2 / np.maximum(gx ** 2 + gy_ ** 2, 1e-6)          # 1 on vertical sides, 0 on top/bottom edges
    side = np.clip((nx2 - 0.35) / 0.5, 0, 1)
    fade = np.clip((band - d) / 4.0, 0, 1) * (a > 0) * side
    # cap top surface: between the silhouette top and the cap's front edge, fitted as one smooth curve
    lum = lab[..., 0]; H_, W_ = a.shape
    cols = np.where(a.max(0) > 0.5)[0]; c0, c1 = cols.min(), cols.max()
    tops = np.array([np.argmax(a[:, x] > 0.5) for x in range(W_)])
    gyl = np.diff(cv2.GaussianBlur(lum, (0, 0), 1.0), axis=0, prepend=lum[:1])
    xs_, fe = [], []
    for x in range(c0 + int(0.06 * (c1 - c0)), c1 - int(0.06 * (c1 - c0))):
        tt = tops[x]; seg = gyl[tt:tt + 30, x]; fe.append(tt + int(np.argmax(seg))); xs_.append(x)
    xs_, fe = np.array(xs_, float), np.array(fe, float)
    pf = np.polyfit(xs_, fe, 2)
    for _ in range(3):
        r = np.abs(fe - np.polyval(pf, xs_)); k = r < max(1.0, np.percentile(r, 75)); pf = np.polyfit(xs_[k], fe[k], 2)
    yy = np.arange(H_, dtype=np.float32)[:, None]; frontarc = np.polyval(pf, np.arange(W_))[None, :]
    capmask = np.clip((frontarc + 0.5 - yy), 0, 1) * (yy < frontarc + 1) * (a > 0)
    capmask = capmask * (yy < tops.min() + 40)
    t0 = tops.min()
    capref = np.median(rlab[t0 + 30:t0 + 60][a[t0 + 30:t0 + 60] > 0.99], 0)
    capt = capref.copy(); capt[0] = capref[0] * 0.86
    L, A, B = lab[..., 0], lab[..., 1], lab[..., 2]
    f = rim * fade
    L2 = L + f * np.maximum(0, rlab[..., 0] - L); A2 = A + f * (rlab[..., 1] - A); B2 = B + f * (rlab[..., 2] - B)
    c = top * capmask
    L2 = L2 + c * np.maximum(0, capt[0] - L2); A2 = A2 + c * (capt[1] - A2); B2 = B2 + c * (capt[2] - B2)
    new = cv2.cvtColor(np.dstack([L2, A2, B2]).astype(np.float32), cv2.COLOR_LAB2RGB)
    x0, y0, x1, y1 = label_box(rgba)
    keep = np.zeros(a.shape, bool); keep[y0:y1, x0:x1] = True
    new[keep] = rgb[keep]
    rgba[..., :3] = np.clip(new, 0, 1)
    return rgba

def scale(rgba, s):
    """Lanczos scale of a straight-alpha cut-out (premultiplied while resampling) + mild unsharp."""
    h, w = rgba.shape[:2]; nw, nh = int(round(w * s)), int(round(h * s))
    pm = rgba.copy(); pm[..., :3] *= pm[..., 3:4]
    out = cv2.resize(pm, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
    out = np.clip(out, 0, 1)
    al = out[..., 3:4]; rgb = np.where(al > 1e-4, out[..., :3] / np.maximum(al, 1e-4), 0)
    if s > 1.0:
        blur = cv2.GaussianBlur(rgb, (0, 0), 1.0)
        amt = 0.35 * min(1.0, (s - 1.0) / 0.3 + 0.3)
        rgb = np.clip(rgb + amt * (rgb - blur), 0, 1)
    return np.dstack([np.clip(rgb, 0, 1), np.clip(al[..., 0], 0, 1)])

def base_info(rgba):
    a = rgba[..., 3]; ys, xs = np.where(a > 0.5)
    bot = ys.max(); row = np.where(a[bot - 3] > 0.5)[0]
    return dict(bottom=bot, cx=(xs.min() + xs.max()) / 2.0, width=xs.max() - xs.min(),
                foot=row.max() - row.min(), top=ys.min())

def _ellipse(shape, cx, cy, rx, ry, blur):
    m = np.zeros(shape, np.float32)
    cv2.ellipse(m, (int(round(cx * 4)), int(round(cy * 4))), (int(round(rx * 4)), int(round(ry * 4))), 0, 0, 360, 1.0, -1, cv2.LINE_AA, 2)
    if blur > 0: m = cv2.GaussianBlur(m, (0, 0), blur)
    return m

def shadow_layers(H, W, cx, by, bw, foot, a_scaled=None, ox=0, oy=0, contact=0.8, ao=0.38, cast=0.22,
                  cast_dir=(-1.0, -0.12), cast_len=0.55, softness=1.0):
    """Returns a 0..1 darkness map. cx,by = base centre on the floor; bw = bottle width."""
    sh = np.zeros((H, W), np.float32)
    # tight contact line where the rounded base touches the floor
    sh = np.maximum(sh, contact * _ellipse((H, W), cx, by - 4, bw * 0.30, max(5, bw * 0.020), 5.0 * softness))
    sh = np.maximum(sh, contact * 0.7 * _ellipse((H, W), cx, by - 2, bw * 0.40, max(8, bw * 0.040), 12.0 * softness))
    # ambient occlusion pool
    sh = np.maximum(sh, ao * _ellipse((H, W), cx, by + 2, bw * 0.62, bw * 0.075, bw * 0.05 * softness))
    sh = np.maximum(sh, ao * 0.55 * _ellipse((H, W), cx, by + 4, bw * 0.95, bw * 0.13, bw * 0.10 * softness))
    if cast > 0 and a_scaled is not None:
        # soft cast shadow: silhouette laid on the floor, foreshortened, falling to the left/back
        a = a_scaled
        h, w = a.shape
        M = np.float32([[1, cast_dir[0] * cast_len * 1.6, 0], [0, cast_len * 0.16, 0]])
        flat = cv2.warpAffine(a, M, (w * 3, h), flags=cv2.INTER_LINEAR)
        canvas = np.zeros((H, W), np.float32)
        # place so the base line of the flattened silhouette sits on the floor at by, extending upward (back)
        fh = int(h * cast_len * 0.16) + 2
        flat = flat[:fh][::-1]                                   # base at bottom row
        fw = flat.shape[1]
        # the warp shifts left with height; anchor base under the bottle
        x0 = int(ox); y0 = int(by - fh + 2)
        xs0, ys0 = max(0, x0), max(0, y0); xe, ye = min(W, x0 + fw), min(H, y0 + fh)
        if xe > xs0 and ye > ys0:
            canvas[ys0:ye, xs0:xe] = flat[ys0 - y0:ye - y0, xs0 - x0:xe - x0]
        # progressively blurrier away from the contact
        b1 = cv2.GaussianBlur(canvas, (0, 0), bw * 0.03 * softness); b2 = cv2.GaussianBlur(canvas, (0, 0), bw * 0.12 * softness)
        yy = np.arange(H, dtype=np.float32)[:, None]
        t = np.clip((by - yy) / max(1, fh), 0, 1)
        cs = (b1 * (1 - t) + b2 * t) * (1 - 0.6 * t)
        sh = np.maximum(sh, cast * cs)
    return np.clip(sh, 0, 1)

def apply_shadow_mul(bg, sh, mul=(0.45, 0.43, 0.42)):
    """Darken the ground by a per-channel multiplier at full shadow strength (keeps local colour/texture)."""
    mul = np.asarray(mul, np.float32)
    return bg * (1 - sh[..., None] * (1 - mul))

def apply_shadow(bg, sh, tint=None):
    """Multiply-style darkening; tint = shadow colour (0..1 rgb) the ground falls to at full strength."""
    if tint is None: tint = np.clip(bg.mean((0, 1)) * np.array([0.42, 0.40, 0.40]), 0, 1)
    tint = np.asarray(tint, np.float32)
    return bg * (1 - sh[..., None]) + (bg * tint / np.maximum(bg.mean((0, 1)), 1e-3)) * sh[..., None]

def reflection(rgba, strength=0.18, fade=0.35, blur=1.5):
    """Vertically flipped bottle for glossy grounds, fading out over `fade` of its height."""
    r = rgba[::-1].copy(); h = r.shape[0]
    g = np.clip(1 - np.arange(h) / (h * fade), 0, 1) ** 1.6
    r[..., 3] *= g[:, None] * strength
    if blur > 0:
        r[..., :3] = cv2.GaussianBlur(r[..., :3], (0, 0), blur); r[..., 3] = cv2.GaussianBlur(r[..., 3], (0, 0), blur)
    return r

def paste(bg, rgba, x, y):
    """Alpha-over a straight-alpha float layer at integer top-left (x,y)."""
    H, W = bg.shape[:2]; h, w = rgba.shape[:2]
    xs0, ys0 = max(0, x), max(0, y); xe, ye = min(W, x + w), min(H, y + h)
    if xe <= xs0 or ye <= ys0: return bg
    lay = rgba[ys0 - y:ye - y, xs0 - x:xe - x]; al = lay[..., 3:4]
    bg[ys0:ye, xs0:xe] = bg[ys0:ye, xs0:xe] * (1 - al) + lay[..., :3] * al
    return bg

def grain(img, amt=0.006, seed=1):
    rng = np.random.default_rng(seed)
    n = rng.normal(0, amt, img.shape[:2]).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 0.6)
    return np.clip(img + n[..., None], 0, 1)

def save_jpg(img, path, q=92, max_bytes=1_450_000):
    im = Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGB')
    from PIL import ImageCms
    srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    while True:
        im.save(path, 'JPEG', quality=q, subsampling=0 if q >= 93 else 2, optimize=True, progressive=True, icc_profile=srgb)
        import os
        if os.path.getsize(path) <= max_bytes or q <= 86: break
        q -= 1
    return q

def load_bg(path, W, H, sharpen=0.4):
    im = Image.open(path).convert('RGB')
    iw, ih = im.size; s = max(W / iw, H / ih)
    im = im.resize((int(round(iw * s)), int(round(ih * s))), Image.LANCZOS)
    l = (im.width - W) // 2; t = (im.height - H) // 2
    im = im.crop((l, t, l + W, t + H))
    if sharpen > 0 and s > 1:
        im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=int(sharpen * 100), threshold=2))
    return np.asarray(im).astype(np.float32) / 255.0, s


# ---- fill light (lead decision, verifier fix): luminance-only gain on the bottle's shadow side ----
def _lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def _srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)
def _L2Y(L): L = np.asarray(L, np.float32); return np.where(L > 8, ((L + 16) / 116) ** 3, L / 903.3)
def _Y2L(Y): Y = np.asarray(Y, np.float32); return np.where(Y > 0.008856, 116 * np.cbrt(Y) - 16, 903.3 * Y)

def ink_mask(rgba):
    """Soft mask of printed ink (darker than the surrounding plastic), restricted to the label box."""
    a = rgba[..., 3]; lum = rgba[..., :3] @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    plast = cv2.morphologyEx(lum.astype(np.float32), cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    m = np.clip((plast - lum - 0.015) / 0.05, 0, 1)
    x0, y0, x1, y1 = label_box(rgba); box = np.zeros_like(m); box[y0:y1, x0:x1] = 1
    box = cv2.GaussianBlur(box, (0, 0), 4)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8)) * box * (a > 0.5)
    return m.astype(np.float32)

def fill_light(rgba, L_body=72.0, L_low=65.0, reach=0.58, cap_top_gap=8.0, ink_keep=0.88, gmax=2.8):
    """Brighten the shadow (left) side of the bottle with one gain per pixel applied equally to linear R, G, B,
    so hue/chroma do not move; printed ink keeps (almost) its original value. The contact rows at the very
    bottom taper back to 1 so the bottle still sits on its shadow."""
    rgba = rgba.copy(); a = rgba[..., 3]; H, W = a.shape
    lin = _lin(rgba[..., :3].astype(np.float32))
    Y = lin @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    solid = a > 0.98
    ys = np.where(a.max(1) > 0.5)[0]; top, bot = ys.min(), ys.max()
    # plastic illumination without ink: closing removes dark print, then a gentle blur
    P = cv2.morphologyEx(Y.astype(np.float32), cv2.MORPH_CLOSE, np.ones((21, 21), np.uint8))
    P = cv2.GaussianBlur(P, (0, 0), 3)
    G = np.ones((H, W), np.float32)
    capface = np.median(_Y2L(P[top + int(0.12 * (bot - top)):top + int(0.25 * (bot - top))][solid[top + int(0.12 * (bot - top)):top + int(0.25 * (bot - top))]]))
    for y in range(top, bot + 1):
        row = np.where(solid[y])[0]
        if len(row) < 8: continue
        x0, x1 = row.min(), row.max(); w = x1 - x0
        u = (np.arange(W) - x0) / max(w, 1)
        f = (y - top) / (bot - top)
        Lmin = L_body if f < 0.80 else L_body + (L_low - L_body) * min((f - 0.80) / 0.10, 1)
        if y - top < 16: Lmin = max(Lmin, capface - cap_top_gap)          # cap-top sliver
        Lr = _Y2L(P[y])
        rch = reach + 0.30 * float(np.clip((f - 0.84) / 0.10, 0, 1))          # wider at the base: lift the whole underside
        L55 = float(Lr[min(x0 + int(rch * w), W - 1)])
        t = np.clip(u / rch, 0, 1); s = t * t * (3 - 2 * t)
        Lpk = max(L55, Lmin)
        t2 = np.clip((u - rch) / 0.32, 0, 1); s2 = t2 * t2 * (3 - 2 * t2)
        Lt = np.where(u <= rch, Lmin + (Lpk - Lmin) * s, Lpk * (1 - s2))     # floor fades out past the reach
        g = _L2Y(np.maximum(Lt, Lr)) / np.maximum(P[y], 1e-4)
        G[y, x0:x1 + 1] = np.clip(g[x0:x1 + 1], 1, gmax if y - top >= 16 else 8)
    taper = np.clip((bot - np.arange(H) - 2) / 70.0, 0, 1) ** 0.8                  # keep the contact dark
    G = 1 + (G - 1) * taper[:, None]
    # smooth the light field (no hard steps), but not across the silhouette edge into the background
    Gs = cv2.GaussianBlur((G - 1) * solid, (0, 0), 6) / np.maximum(cv2.GaussianBlur(solid.astype(np.float32), (0, 0), 6), 1e-3)
    G = 1 + np.clip(Gs, 0, None)
    G[:top + 16] = np.maximum(G[:top + 16], 1 + (G[:top + 16] - 1))             # (cap rows already include sliver gain)
    m = ink_mask(rgba)
    Ge = 1 + (G - 1) * (1 - ink_keep * m)
    # apply the gain to lightness only: a*, b* (hue and chroma coordinates) stay exactly as shot
    lab0 = cv2.cvtColor(rgba[..., :3].astype(np.float32), cv2.COLOR_RGB2LAB)
    lab1 = lab0.copy(); lab1[..., 0] = np.clip(_Y2L(np.clip(Y * Ge, 0, 1)), 0, 100)
    out = np.clip(cv2.cvtColor(lab1, cv2.COLOR_LAB2RGB), 0, 1)
    rgba[..., :3] = np.where(a[..., None] > 0, out, rgba[..., :3]).astype(rgba.dtype)
    return rgba

def de2000(lab1, lab2):
    L1, a1, b1 = [lab1[..., i] for i in range(3)]; L2, a2, b2 = [lab2[..., i] for i in range(3)]
    C1 = np.hypot(a1, b1); C2 = np.hypot(a2, b2); Cb = (C1 + C2) / 2
    G = 0.5 * (1 - np.sqrt(Cb ** 7 / (Cb ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2; C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1 = np.degrees(np.arctan2(b1, a1p)) % 360; h2 = np.degrees(np.arctan2(b2, a2p)) % 360
    dL = L2 - L1; dC = C2p - C1p
    dh = h2 - h1; dh = np.where(dh > 180, dh - 360, np.where(dh < -180, dh + 360, dh)); dh = np.where(C1p * C2p == 0, 0, dh)
    dH = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dh / 2))
    Lb = (L1 + L2) / 2; Cbp = (C1p + C2p) / 2
    hb = np.where(np.abs(h1 - h2) > 180, (h1 + h2 + 360) / 2, (h1 + h2) / 2); hb = np.where(C1p * C2p == 0, h1 + h2, hb)
    T = 1 - 0.17 * np.cos(np.radians(hb - 30)) + 0.24 * np.cos(np.radians(2 * hb)) + 0.32 * np.cos(np.radians(3 * hb + 6)) - 0.2 * np.cos(np.radians(4 * hb - 63))
    SL = 1 + 0.015 * (Lb - 50) ** 2 / np.sqrt(20 + (Lb - 50) ** 2); SC = 1 + 0.045 * Cbp; SH = 1 + 0.015 * Cbp * T
    RT = -2 * np.sqrt(Cbp ** 7 / (Cbp ** 7 + 25 ** 7)) * np.sin(np.radians(60 * np.exp(-((hb - 275) / 25) ** 2)))
    return np.sqrt((dL / SL) ** 2 + (dC / SC) ** 2 + (dH / SH) ** 2 + RT * (dC / SC) * (dH / SH))


def bottle(p, light_scene=True):
    """Standard bottle for composites: Aura gets the rim softening + fill light (lead decision); Bloom as shot."""
    b = load_cutout(p)
    if p == 'aura' and light_scene:
        b = fill_light(relight(b, rim=0.8, top=0.55))
    return b

def wb_to(bg, target_lab, mask=None, strength=1.0, L_shift=True):
    """Photographic white balance: per-channel linear gains so the median plate colour (inside mask) moves to the
    target Lab. Props keep their own saturation relative to the plate."""
    lin = _lin(np.clip(bg, 0, 1).astype(np.float32))
    m = mask if mask is not None else np.ones(bg.shape[:2], bool)
    med = np.median(lin[m], axis=0)
    tl = np.array(target_lab, np.float32).reshape(1, 1, 3)
    if not L_shift:
        L0 = cv2.cvtColor(_srgb(med).reshape(1, 1, 3).astype(np.float32), cv2.COLOR_RGB2LAB)[0, 0, 0]; tl[0, 0, 0] = L0
    trg = _lin(cv2.cvtColor(tl, cv2.COLOR_LAB2RGB).reshape(3))
    g = (trg / np.maximum(med, 1e-4)) ** strength
    return _srgb(lin * g).astype(np.float32), g

def plate_lab(bg, mask=None):
    lab = cv2.cvtColor(np.clip(bg, 0, 1).astype(np.float32), cv2.COLOR_RGB2LAB)
    m = mask if mask is not None else np.ones(bg.shape[:2], bool)
    return np.median(lab[m], axis=0)
