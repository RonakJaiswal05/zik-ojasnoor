# Bottle cut-out from a shoot photo (dark backdrop).
# Label/bottle pixels are copied 1:1 from the photo; only the outer ~3px edge band is colour-decontaminated
# so no dark backdrop fringe shows on light grounds.
# Silhouette model (bottle is a symmetric solid):
#   sides  : GrabCut per-row edges -> fitted vertical axis -> tighter-side half-width, median + poly smoothing
#   cap top: per-column threshold crossing (backdrop -> grey top surface), mirrored-average, smoothed
#   base   : radial gradient edge search from a point inside the base, lit right quadrant mirrored to the left
import sys, numpy as np, cv2
from PIL import Image

src, dst, prev = sys.argv[1], sys.argv[2], sys.argv[3]
inset = float(sys.argv[4]) if len(sys.argv) > 4 else 1.2

def median_filter(y, size):
    h = size // 2; yp = np.pad(y, h, mode='edge')
    return np.array([np.median(yp[i:i + size]) for i in range(len(y))])
def poly_smooth(y, win, order=3):
    h = win // 2; x = np.arange(-h, h + 1); coef = np.linalg.pinv(np.vander(x, order + 1, increasing=True))[0]
    return np.convolve(np.pad(y, h, mode='edge'), coef[::-1], 'valid')
def box(y, k):
    return np.convolve(np.pad(y, k // 2, mode='edge'), np.ones(k) / k, 'valid')

pil = Image.open(src); icc = pil.info.get('icc_profile')
img = np.asarray(pil.convert('RGB')); H, W = img.shape[:2]
L = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY).astype(np.float32)
Ls = cv2.GaussianBlur(L, (0, 0), 1.0)

# ---------- GrabCut for the rough body ----------
g = (255 * (img / 255.0) ** 0.5).astype(np.uint8)
bright = L > 80
ys, xs = np.where(bright); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
mask = np.full((H, W), cv2.GC_BGD, np.uint8)
mask[max(0, y0 - 40):y1 + 40, max(0, x0 - 60):x1 + 60] = cv2.GC_PR_BGD
sel = (L > 42) & (mask == cv2.GC_PR_BGD); mask[sel] = cv2.GC_PR_FGD
mask[cv2.erode(bright.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0] = cv2.GC_FGD
cv2.grabCut(cv2.cvtColor(g, cv2.COLOR_RGB2BGR), mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
m = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(m); m = (lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA])).astype(np.uint8)
rows = np.where(m.any(1))[0]; top, bot = rows.min(), rows.max()
xl = np.array([np.where(m[y])[0].min() for y in rows], float)
xr = np.array([np.where(m[y])[0].max() + 1 for y in rows], float)
nR = len(rows); s0, s1 = int(nR * 0.2), int(nR * 0.75)
c = np.polyfit(rows[s0:s1], (xl[s0:s1] + xr[s0:s1]) / 2, 1)
axis = lambda y: np.polyval(c, y)
hw = np.minimum(xr - axis(rows), axis(rows) - xl)
hw_raw = hw.copy()
# seam (cap/body join) = darkest row along the centre columns in the middle third
cxm = int(axis(rows[nR // 2])); prof = L[rows, cxm + 178:cxm + 205].mean(1)   # blank strip right of the label text
lo, hi = int(nR * 0.35), int(nR * 0.6); seam = lo + int(np.argmin(prof[lo:hi]))
def robust_line(i0, i1):
    yy, vv = rows[i0:i1].astype(float), hw_raw[i0:i1]
    p = np.polyfit(yy, vv, 1)
    for _ in range(3):
        r = np.abs(vv - np.polyval(p, yy)); k = r < max(0.6, np.percentile(r, 70)); p = np.polyfit(yy[k], vv[k], 1)
    return p
pc = robust_line(14, seam - 5)
hw = poly_smooth(poly_smooth(median_filter(hw_raw, 21), 81), 41)
hw[14:seam - 5] = np.polyval(pc, rows[14:seam - 5])
hw[seam - 5:seam + 7] = median_filter(hw_raw, 3)[seam - 5:seam + 7]
hw = poly_smooth(hw, 5)
hw_cap = np.polyval(pc, rows[seam // 2])
print('seam row', rows[seam], 'cap half-width', round(hw_cap, 2))

# ---------- cap top: per-column threshold crossing ----------
bg_lvl = np.median(L[max(0, top - 40):top - 15, int(axis(top) - hw_cap):int(axis(top) + hw_cap)])
thr = bg_lvl + 16
D = np.arange(0, hw_cap + 0.01, 1.0)
def first_cross(x):
    xi = int(round(x)); col = Ls[top - 25:top + 30, xi]
    k = np.argmax(col > thr)
    if k == 0: return np.nan
    a, b = col[k - 1], col[k]; return top - 25 + k - 1 + (thr - a) / (b - a)
tr = np.array([first_cross(axis(top) + d) for d in D]); tl = np.array([first_cross(axis(top) - d) for d in D])
ytop = np.nanmean(np.stack([tr, tl]), 0)
good = ~np.isnan(ytop); ytop = np.interp(D, D[good], ytop[good])
ytop = box(median_filter(ytop, 7), 9) + inset * 0.5

# ---------- base: radial edge search ----------
by = bot - 0.62 * hw_cap; bx = axis(by)
th = np.deg2rad(np.arange(-20, 90.01, 0.5))   # 0 = right, 90 = straight down (image coords); <0 reaches up the wall
mf = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0)
rb = []
for t in th:
    rfull = np.arange(0.3 * hw_cap, 1.5 * hw_cap, 0.25)
    mx = bx + rfull * np.cos(t); my = by + rfull * np.sin(t)
    mprof = cv2.remap(mf, mx.astype(np.float32)[None], my.astype(np.float32)[None], cv2.INTER_LINEAR)[0]
    r_mask = rfull[np.where(mprof > 0.5)[0].max()]          # rough boundary from GrabCut
    rr = np.arange(r_mask - 14, r_mask + 14, 0.25)
    px = bx + rr * np.cos(t); py = by + rr * np.sin(t)
    prof = cv2.remap(Ls, px.astype(np.float32)[None], py.astype(np.float32)[None], cv2.INTER_LINEAR)[0]
    gr = np.gradient(np.convolve(prof, np.ones(5) / 5, 'same'))
    k = np.argmin(gr[4:-4]) + 4            # steepest bright->dark
    rb.append(rr[k])
rb = np.array(rb)
rb = box(median_filter(rb, 9), 7) - inset
# convert the radial base curve to a per-row half-width and cross-fade it into the side model
py_ = by + rb * np.sin(th); px_ = rb * np.cos(th)
order = np.argsort(py_); py_, px_ = py_[order], px_[order]
ybot = py_.max()

# ---------- rasterise with supersampling (one per-row half-width + cap-top column bound) ----------
S = 4
X0, X1 = int(axis(top) - hw.max() - 6), int(axis(top) + hw.max() + 8)
Y0, Y1 = top - 4, int(np.ceil(ybot)) + 6
gy = (np.arange((Y1 - Y0) * S) + 0.5) / S + Y0 - 0.5
gx = (np.arange((X1 - X0) * S) + 0.5) / S + X0 - 0.5
hw_side = np.interp(gy, rows, hw) - inset
hw_pol = np.interp(gy, py_, px_, left=np.nan, right=-1.0)
w = np.clip((gy - (by - 60)) / 60.0, 0, 1)
hw_row = np.where(np.isnan(hw_pol), hw_side, (1 - w) * hw_side + w * np.nan_to_num(hw_pol))
hw_row[gy > ybot] = -1
GX, GY = np.meshgrid(gx, gy)
dx = np.abs(GX - axis(GY))
inside = (dx <= hw_row[:, None]) & (GY >= np.interp(dx, D, ytop, right=1e9) - 0.5)
sub = inside.reshape(Y1 - Y0, S, X1 - X0, S).mean((1, 3)).astype(np.float32)
alpha = np.zeros((H, W), np.float32); alpha[Y0:Y1, X0:X1] = sub
alpha = cv2.GaussianBlur(alpha, (0, 0), 0.5)

# ---------- decontaminate the edge band ----------
inner = cv2.erode((alpha > 0.999).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
col = img.astype(np.float32); out = col.copy(); filled = inner.copy()
cur = col * filled[..., None]; curw = filled.astype(np.float32)
for _ in range(14):
    s_ = cv2.blur(cur, (3, 3)); w_ = cv2.blur(curw, (3, 3)); newp = (~filled) & (w_ > 1e-4)
    out[newp] = s_[newp] / w_[newp][:, None]; filled |= newp
    cur = out * filled[..., None]; curw = filled.astype(np.float32)
band = (alpha > 0) & ~inner
dist = cv2.distanceTransform((~inner).astype(np.uint8), cv2.DIST_L2, 3)
wgt = np.clip(dist / 2.0, 0, 1)
res = col.copy(); res[band] = col[band] * (1 - wgt[band][:, None]) + out[band] * wgt[band][:, None]
rgba = np.dstack([np.clip(res, 0, 255).astype(np.uint8), np.clip(alpha * 255 + 0.5, 0, 255).astype(np.uint8)])
ys, xs = np.where(alpha > 0.002); pad = 8
bx0, by0 = xs.min() - pad, ys.min() - pad
crop = rgba[by0:ys.max() + pad + 1, bx0:xs.max() + pad + 1]
o = Image.fromarray(crop, 'RGBA'); (o.save(dst, icc_profile=icc) if icc else o.save(dst))
srcc = img[by0:ys.max() + pad + 1, bx0:xs.max() + pad + 1].astype(int)
deep = cv2.erode((crop[..., 3] == 255).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
print(dst, o.size, 'axis slope %.4f' % c[0], 'crop origin in src', bx0, by0,
      '| max pixel diff vs src >4px inside edge:', np.abs(crop[..., :3].astype(int) - srcc)[deep].max())
tiles = []
for cc in [(255, 255, 255), (251, 248, 244), (20, 20, 20), (232, 205, 196)]:
    bgi = Image.new('RGBA', o.size, cc + (255,)); bgi.alpha_composite(o); tiles.append(bgi.convert('RGB'))
pv = Image.new('RGB', (o.width * 4, o.height)); [pv.paste(t, (i * o.width, 0)) for i, t in enumerate(tiles)]; pv.save(prev)
