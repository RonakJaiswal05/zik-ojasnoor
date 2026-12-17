# Label check: locate the shoot's label region (scaled to the asset's bottle scale) in each output by
# template matching; report NCC, mean/max abs difference, and save a side-by-side 200% crop to the scratch dir.
import sys, os, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from comp import *
S = sys.argv[1]
SHOOT = {'aura': ('aura-3', (431, 454)), 'bloom': ('bloom-1', (416, 452))}
files = [('cards/%s-card.jpg', 1.2), ('gallery/%s-1-front.jpg', 1.15), ('gallery/%s-2-dark.jpg', 1.15),
         ('gallery/%s-3-props.jpg', 1.15), ('gallery/%s-4-texture.jpg', 1.15)]
BATCH2 = len(sys.argv) > 2 and sys.argv[2] == 'b2'
if BATCH2:
    files = [('showcase/%s-desktop.jpg', 0.58), ('showcase/%s-mobile.jpg', 0.63), ('aplus/%s-1-ritual.jpg', 0.84),
             ('aplus/%s-3-ingredients.jpg', 0.95), ('aplus/%s-4-howto.jpg', 0.86), ('aplus/%s-5-texture.jpg', 0.72),
             ('aplus/aura-6-pair.jpg', 0.86), ('aplus/bloom-6-pair.jpg', 0.86)]
for p in ['aura', 'bloom']:
    name, (ox, oy) = SHOOT[p]
    shoot = np.asarray(Image.open(ROOT + 'shoot/%s.jpg' % name).convert('RGB')).astype(np.float32)
    x0, y0, x1, y1 = label_box(load_cutout(p))
    lab = shoot[oy + y0:oy + y1, ox + x0:ox + x1]
    for f, s in files:
        fn = f % p if '%s' in f else f
        out = np.asarray(Image.open(ROOT + 'out/' + fn).convert('RGB')).astype(np.float32)
        t = cv2.resize(lab, (int(round(lab.shape[1] * s)), int(round(lab.shape[0] * s))), interpolation=cv2.INTER_LANCZOS4)
        r = cv2.matchTemplate(out, t, cv2.TM_CCOEFF_NORMED); _, mx, _, loc = cv2.minMaxLoc(r)
        crop = out[loc[1]:loc[1] + t.shape[0], loc[0]:loc[0] + t.shape[1]]
        dif = np.abs(crop - t)
        print('%-6s %-26s NCC %.4f  mean|d| %.2f  p99|d| %.1f  (0-255)' % (p, fn, mx, dif.mean(), np.percentile(dif, 99)))
        sb = np.concatenate([t, np.full((t.shape[0], 12, 3), 255, np.float32), crop], 1)
        Image.fromarray(np.clip(sb, 0, 255).astype(np.uint8)).save(S + '/lab_%s_%s.png' % (p, os.path.basename(fn)[:-4]))
    if BATCH2: continue
    # dark-shot seam check: column-mean steps around the extension joins
    im = np.asarray(Image.open(ROOT + 'out/gallery/%s-2-dark.jpg' % p).convert('L')).astype(np.float32)
    cm = im[:1500].mean(0); d = np.abs(np.diff(cm))
    w0 = int(round(1333 * 1.15)); pl = (2000 - w0) // 2
    print(p, 'dark seam col-mean steps at joins:', round(float(d[pl - 3:pl + 3].max()), 2), round(float(d[pl + w0 - 3:pl + w0 + 3].max()), 2),
          '| typical step', round(float(np.median(d)), 2))
