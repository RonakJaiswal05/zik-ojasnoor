import cv2, numpy as np, os
from PIL import Image, ImageEnhance
R = '../../reference/ugc-ritu/'
os.makedirs('../model', exist_ok=True)
J = [  # out, src, crop box (x0,y0,x1,y1) in source px (keep 4:5, avoid burned captions)
 ('aura-m01-holding',  'ritu-10.jpg', (0, 140, 1080, 1490)),
 ('aura-m02-applying', 'ritu-15.jpg', (0, 100, 1080, 1450)),
 ('aura-m03-pump',     'p1-00.jpg',   (0, 0, 1080, 1350)),
 ('aura-m04-portrait', 'p3-01.jpg',   (0, 0, 1080, 1350)),
 ('aura-m05-cheek',    'ritu-16.jpg', (0, 60, 1080, 1410)),
 ('aura-m06-hand',     'ritu-09.jpg', (0, 140, 1080, 1490)),
 ('bloom-m01-applying','ritu-14.jpg', (0, 100, 1080, 1450)),
 ('bloom-m02-eyes-closed','ritu-15.jpg', (0, 100, 1080, 1450)),
 ('bloom-m03-cheek',   'ritu-17.jpg', (0, 60, 1080, 1410)),
]
for out, src, box in J:
    im = Image.open(R + src).convert('RGB').crop(box).resize((1600, 2000), Image.LANCZOS)
    a = np.array(im).astype(np.float32)
    a = cv2.addWeighted(a, 1.3, cv2.GaussianBlur(a, (0, 0), 1.4), -0.3, 0)
    if out.startswith('bloom'):  # cool night grade, very gentle
        a = a * np.array([0.97, 1.0, 1.05])
    else:
        a = a * np.array([1.02, 1.0, 0.97])
    a = np.clip(a, 0, 255).astype(np.uint8)
    im = ImageEnhance.Contrast(Image.fromarray(a)).enhance(1.04)
    im.save(f'../model/{out}.jpg', quality=93, subsampling=0); print(out)
