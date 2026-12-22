# QA sheet: every final bottle crop beside the reference crop, with lit-side Lab, target and dE00 before/after.
import sys, os, json, numpy as np, cv2
sys.path.insert(0, 'out/_work')
from colorlock import load, measure, ref_lab, auto_bottle_mask, lit_side
from PIL import Image, ImageDraw, ImageFont
from skimage.color import lab2rgb
V = 'out21-direction/_variants/'; O = 'out21-direction/'
items = [  # label, product, final, before(upscaled raw), mask
 ('aura-01-hero', 'aura', O + 'aura-01-hero.jpg', V + 'up/aura-01-hero-v2.png', V + 'proc/aura-01-hero-mask.png'),
 ('aura-03-texture', 'aura', O + 'aura-03-texture.jpg', V + 'up/aura-03-texture-v5.png', V + 'proc/aura-03-texture-mask.png'),
 ('pair-10 (Aura)', 'aura', O + 'pair-10-ritual.jpg', V + 'up/pair-10-ritual-v5.png', V + 'proc/pair-10-aura-mask.png'),
 ('bloom-01-hero', 'bloom', O + 'bloom-01-hero.jpg', V + 'up/bloom-01-hero-v2.png', V + 'proc/bloom-01-hero-mask.png'),
 ('bloom-03-texture', 'bloom', O + 'bloom-03-texture.jpg', V + 'up/bloom-03-texture-v4.png', V + 'proc/bloom-03-texture-mask.png'),
 ('pair-10 (Bloom)', 'bloom', O + 'pair-10-ritual.jpg', V + 'up/pair-10-ritual-v5.png', V + 'proc/pair-10-bloom-mask.png'),
]
refs = {'aura': 'reference/opencap/oc-7440.jpg', 'bloom': 'reference/opencap/oc-7421.jpg'}
try: F = ImageFont.truetype('arial.ttf', 20); Fs = ImageFont.truetype('arial.ttf', 18); Fb = ImageFont.truetype('arialbd.ttf', 26)
except Exception: F = Fs = Fb = ImageFont.load_default()
CW, CH = 360, 560
rows = []
for p in ('aura', 'bloom'):
    img = load(refs[p]); bm, _ = auto_bottle_mask(img)
    crop = img[130:1410, 460:1030]          # whole bottle, cap included
    lit, lab = lit_side(img, bm); med = np.median(lab[lit], 0)
    rows.append(dict(name='REFERENCE ' + os.path.basename(refs[p]), p=p, crop=crop, after=med, tgt=np.array(ref_lab(p)), d0=None, d1=0.0, ref=True))
    for (n, pp, fin, bef, mk) in items:
        if pp != p: continue
        m = np.asarray(Image.open(mk).convert('L')) > 127
        f = load(fin); b = load(bef)
        mb, tb, db, _ = measure(b, m, ref_lab(p)); ma, ta, da, _ = measure(f, m, ref_lab(p))
        ys, xs = np.where(m); pad = 10
        crop = f[max(ys.min() - pad, 0):ys.max() + pad, max(xs.min() - pad, 0):xs.max() + pad]
        rows.append(dict(name=n, p=p, crop=crop, before=mb, after=ma, tgt=ta, d0=db, d1=da, ref=False))
W = CW * 4 + 40; H = 2 * (CH + 230) + 120
sheet = Image.new('RGB', (W, H), (246, 243, 238)); d = ImageDraw.Draw(sheet)
d.text((20, 14), 'OjasNoor colour lock QA (21 Dec direction round)', fill=(30, 30, 30), font=Fb)
d.text((20, 46), 'Lit-side median Lab of each bottle vs the reference albedo re-exposed to the same L* (hue/chroma only). Limit dE00 <= 4.0. Reference = median of the opencap studio frames.', fill=(60, 60, 60), font=Fs)
ref_txt = {p: 'ref Lab %s' % np.round(ref_lab(p), 2).tolist() for p in ('aura', 'bloom')}
log = []
for r_i, p in enumerate(('aura', 'bloom')):
    y0 = 80 + r_i * (CH + 230)
    for c_i, r in enumerate([r for r in rows if r['p'] == p]):
        x0 = 20 + c_i * CW
        cr = Image.fromarray((np.clip(r['crop'], 0, 1) * 255).astype(np.uint8)); cr.thumbnail((CW - 20, CH - 20))
        sheet.paste(cr, (x0 + (CW - cr.size[0]) // 2, y0 + (CH - cr.size[1]) // 2))
        # swatches: measured lit colour (after) vs target
        sw = lambda lab: tuple(int(v) for v in np.clip(lab2rgb(np.array(lab, float).reshape(1, 1, 3))[0, 0] * 255, 0, 255))
        d.rectangle([x0 + 10, y0 + CH + 5, x0 + 165, y0 + CH + 55], fill=sw(r['after']))
        d.rectangle([x0 + 175, y0 + CH + 5, x0 + 330, y0 + CH + 55], fill=sw(r['tgt']))
        d.text((x0 + 10, y0 + CH + 58), 'lit side', fill=(60, 60, 60), font=Fs); d.text((x0 + 175, y0 + CH + 58), 'ref albedo', fill=(60, 60, 60), font=Fs)
        d.text((x0 + 10, y0 + CH + 82), r['name'], fill=(20, 20, 20), font=F)
        if r['ref']:
            d.text((x0 + 10, y0 + CH + 110), ref_txt[p], fill=(60, 60, 60), font=Fs)
            d.text((x0 + 10, y0 + CH + 134), 'this frame: %s' % np.round(r['after'], 1).tolist(), fill=(60, 60, 60), font=Fs)
        else:
            d.text((x0 + 10, y0 + CH + 110), 'dE00 before %.2f -> after %.2f' % (r['d0'], r['d1']), fill=(20, 20, 20) if r['d1'] <= 4 else (190, 0, 0), font=F)
            d.text((x0 + 10, y0 + CH + 138), 'Lab %s' % np.round(r['after'], 1).tolist(), fill=(60, 60, 60), font=Fs)
            log.append(dict(frame=r['name'], product=p, before_Lab=np.round(r['before'], 2).tolist(), after_Lab=np.round(r['after'], 2).tolist(),
                            target_Lab=np.round(r['tgt'], 2).tolist(), dE00_before=round(r['d0'], 2), dE00_after=round(r['d1'], 2)))
sheet.save(O + 'qa-bottles.jpg', quality=92)
json.dump(log, open(O + '_work/qa-bottles.json', 'w'), indent=1)
for l in log: print('%-18s %-5s dE00 %.2f -> %.2f   after Lab %s  target %s' % (l['frame'], l['product'], l['dE00_before'], l['dE00_after'], l['after_Lab'], l['target_Lab']))
