# usage: lf.py <aura|bloom> in.png out.png x0 y0 x1 y1 [dbg.png]   (bbox of the bottle incl. cap, in in.png pixels)
import sys, numpy as np
sys.path.insert(0, r'C:/Users/HP/OneDrive/Desktop/ZIK/Ojasnoor/ojasnoor website/asset-studio/out/_work')
import labelfix, comp
p, src, dst = sys.argv[1:4]; x0, y0, x1, y1 = map(float, sys.argv[4:8])
cut = comp.load_cutout(p); a = cut[..., 3] > 0.5
ys, xs = np.where(a); cx0, cy0, cx1, cy1 = xs.min(), ys.min(), xs.max(), ys.max()
s = ((x1 - x0) / (cx1 - cx0) + (y1 - y0) / (cy1 - cy0)) / 2
tx = (x0 + x1) / 2 - s * (cx0 + cx1) / 2; ty = (y0 + y1) / 2 - s * (cy0 + cy1) / 2
M = np.array([[s, 0, tx], [0, s, ty]], np.float32)
print('scale', s, 'aspect cut', (cy1-cy0)/(cx1-cx0), 'aspect box', (y1-y0)/(x1-x0))
labelfix.fix(p, src, dst, sys.argv[8] if len(sys.argv) > 8 else None, M=M, max_dab=40)
