# Rebuild a bottle's water reflection from the FIXED bottle (colour lock + real label), so the reflected print
# is the real label, vertically mirrored, and the model's own reflected lettering is gone.
# Reflection = flip(fixed bottle) x (low-frequency gain map measured from the generated reflection), which keeps the
# water's own darkening/blue falloff while all detail (the real print) comes from the fixed bottle.
# usage: python reflfix21.py <raw_upscaled> <fixed> <bottle_mask.png> <out> --at X,Y [--dbg d.png]
#   --at: top-left of the mirrored bottle box in the frame (find it with a template match of the flipped label rows)
import sys, argparse, numpy as np, cv2
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('raw'); ap.add_argument('fixed'); ap.add_argument('mask'); ap.add_argument('out')
ap.add_argument('--at', required=True); ap.add_argument('--dbg'); ap.add_argument('--soften', type=float, default=1.0)
a = ap.parse_args()
A = np.asarray(Image.open(a.raw).convert('RGB')).astype(np.float32) / 255
F = np.asarray(Image.open(a.fixed).convert('RGB')).astype(np.float32) / 255
M = np.asarray(Image.open(a.mask).convert('L')) > 127
H, W = M.shape
ys, xs = np.where(M); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
rx, ry = [int(v) for v in a.at.split(',')]
th = min(y1 - y0, H - ry); tw = x1 - x0
Bf = F[y0:y1, x0:x1][::-1][:th]; Ba = A[y0:y1, x0:x1][::-1][:th]
fm = M[y0:y1, x0:x1][::-1][:th].astype(np.float32)
R = A[ry:ry + th, rx:rx + tw]
# low-frequency gain: generated reflection / mirrored generated bottle (both blurred well past the print scale)
sig = 8
num = cv2.GaussianBlur(R * fm[..., None], (0, 0), sig); den = cv2.GaussianBlur(Ba * fm[..., None], (0, 0), sig)
gmap = np.clip(num / np.maximum(den, 1e-3), 0, 2)
new = cv2.GaussianBlur(Bf, (0, 0), a.soften) * gmap
soft = cv2.GaussianBlur(cv2.erode(fm, np.ones((3, 3), np.uint8)), (0, 0), 2.5)[..., None]
O = F.copy()
O[ry:ry + th, rx:rx + tw] = R * (1 - soft) + np.clip(new, 0, 1) * soft
Image.fromarray((O * 255 + 0.5).astype(np.uint8)).save(a.out)
print('reflection rebuilt at (%d,%d), %dx%d px, median gain %s' % (rx, ry, tw, th, np.round(np.median(gmap[fm > 0.5], 0), 3)))
if a.dbg:
    Image.fromarray((np.concatenate([R, O[ry:ry + th, rx:rx + tw]], 1) * 255).astype(np.uint8)).save(a.dbg)
