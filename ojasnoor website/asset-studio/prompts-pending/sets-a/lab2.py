# lab2.py <aura|bloom> in.png out.png bx0 by0 bx1 by1   -- bottle bbox (incl. cap) in in.png px
# Paints out the model-drawn print on the bottle BODY only and lays the real shoot label ink (maroon) on it.
import sys, numpy as np, cv2
sys.path.insert(0, r'C:/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio/out/_work')
import comp
from PIL import Image
p, src, dst = sys.argv[1:4]; bx0, by0, bx1, by1 = map(float, sys.argv[4:8])
cut = comp.load_cutout(p); a = cut[..., 3]; ys, xs = np.where(a > 0.5)
cx0, cy0, cx1, cy1 = xs.min(), ys.min(), xs.max(), ys.max()
s = ((bx1 - bx0) / (cx1 - cx0) + (by1 - by0) / (cy1 - cy0)) / 2
M = np.float32([[s, 0, bx0 - cx0 * s], [0, s, by0 - cy0 * s]])
gen = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) / 255; H, W = gen.shape[:2]
rgb = cut[..., :3]
ker = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
P = cv2.GaussianBlur(np.stack([cv2.morphologyEx(rgb[..., i], cv2.MORPH_CLOSE, ker) for i in range(3)], -1), (0, 0), 8)
Yf = lambda c: c @ np.float32([0.2126, 0.7152, 0.0722])
ink = np.clip((1 - Yf(rgb) / np.maximum(Yf(P), 1e-3)) * 2.2, 0, 1)        # maroon print only (pale sub-line is >1 -> 0)
x0, y0, x1, y1 = comp.label_box(cut)
box = np.zeros_like(ink); box[y0:y1, x0:x1] = 1
inner = cv2.erode((a > 0.99).astype(np.uint8), np.ones((31, 31), np.uint8)).astype(np.float32)
ink = ink * box * inner
# downscale ink with area averaging (big reduction), via warp at 4x then INTER_AREA
k = 4; Mk = M.copy(); Mk[:, :] *= k
ink_w = cv2.resize(cv2.warpAffine(ink, Mk, (W * k, H * k), flags=cv2.INTER_AREA), (W, H), interpolation=cv2.INTER_AREA)
inkcol = np.float32([0.36, 0.17, 0.15])  # deep maroon-brown
# body mask in gen: label area of the bottle, generous, from the cutout
body = np.zeros_like(ink); body[y0 + 15:y1 + 60, :] = 1; body *= inner
body_w = cv2.warpAffine(cv2.GaussianBlur(body, (0, 0), 6), M, (W, H), flags=cv2.INTER_AREA)
body_w = np.clip(body_w * 1.3, 0, 1)
# generated plastic with its own print removed: per-row robust fill using closing at small scale
kk = max(5, int(round(60 * s)) | 1)
g8 = gen.copy()
cl = np.stack([cv2.morphologyEx(g8[..., i], cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kk, kk))) for i in range(3)], -1)
cl = cv2.GaussianBlur(cl, (0, 0), max(1.0, kk / 4))
shade = Yf(cl) / max(float(np.median(Yf(cl)[body_w > 0.9])), 1e-3)
inklayer = np.clip(inkcol[None, None, :] * (0.55 + 0.45 * shade[..., None]) , 0, 1)
ink_w = np.clip(ink_w * 1.6, 0, 1)
newbody = cl * (1 - ink_w[..., None]) + inklayer * ink_w[..., None]
out = gen * (1 - body_w[..., None]) + newbody * body_w[..., None]
Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)).save(dst)
print('scale', s, 'inkcol', inkcol, 'kk', kk)
