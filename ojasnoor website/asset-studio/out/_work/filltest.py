import sys; sys.path.insert(0, '.')
from comp import *
def lab(x): return cv2.cvtColor(x[..., :3].astype(np.float32), cv2.COLOR_RGB2LAB)
p = sys.argv[1] if len(sys.argv) > 1 else 'aura'
c0 = load_cutout(p); c1 = fill_light(c0); a = c0[..., 3]
l0, l1 = lab(c0), lab(c1)
ys = np.where(a.max(1) > 0.5)[0]; top, bot = ys.min(), ys.max()
for name, y in [('cap', top + int(.2 * (bot - top))), ('body', top + int(.62 * (bot - top))), ('low', bot - 120), ('base', bot - 60), ('base2', bot - 15)]:
    row = np.where(a[y] > 0.99)[0]; x0, x1 = row.min(), row.max(); w = x1 - x0
    print('%-5s L* before %s' % (name, [round(float(l0[y, x0 + int(f * w), 0])) for f in (.03, .1, .2, .3, .45, .6, .8, .97)]))
    print('      L* after  %s' % [round(float(l1[y, x0 + int(f * w), 0])) for f in (.03, .1, .2, .3, .45, .6, .8, .97)])
mid = (np.where(a[top + 5] > .9)[0].mean()).astype(int)
print('cap-top sliver L* after', [round(float(l1[y, mid, 0])) for y in range(top + 2, top + 16, 2)], 'cap face', round(float(np.median(l1[top + 140:top + 280, mid, 0]))))
solid = a > 0.99
da = np.abs(l1[..., 1] - l0[..., 1])[solid]; db = np.abs(l1[..., 2] - l0[..., 2])[solid]
print('bottle |da*| p99 %.2f max %.2f   |db*| p99 %.2f max %.2f' % (np.percentile(da, 99), da.max(), np.percentile(db, 99), db.max()))
x0_, y0_, x1_, y1_ = label_box(c0); bx = np.zeros(a.shape, bool); bx[y0_:y1_, x0_:x1_] = 1
mar = bx & (l0[..., 1] > 8) & (l0[..., 0] < 60); dm = de2000(l0[mar], l1[mar]); print('maroon ink px', mar.sum(), 'dE00 mean %.2f p99 %.2f max %.2f' % (dm.mean(), np.percentile(dm, 99), dm.max()))
m = ink_mask(c0) > 0.9
de = de2000(l0[m], l1[m]); print('ink px', m.sum(), 'dE00 mean %.2f p95 %.2f p99 %.2f max %.2f' % (de.mean(), np.percentile(de, 95), np.percentile(de, 99), de.max()))
Image.fromarray((np.concatenate([c0, c1], 1)[..., :3] * 255).clip(0, 255).astype(np.uint8)).save(sys.argv[2] if len(sys.argv) > 2 else 'fill.png')
