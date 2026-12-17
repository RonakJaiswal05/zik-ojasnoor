import sys, numpy as np, cv2
from PIL import Image
src, dst, x0,y0,x1,y1 = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7])
im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)
reg = im[y0:y1, x0:x1].copy()
lab = cv2.cvtColor(reg/255., cv2.COLOR_RGB2LAB)
L = lab[...,0]
bg = cv2.medianBlur((L*2.55).astype(np.uint8), 15).astype(np.float32)/2.55
ink = np.clip((bg - L - 4)/10, 0, 1)            # darker than local plastic = ink
ink = cv2.GaussianBlur(ink, (0,0), 0.6)
# maroon-brown ink target chroma (a*,b*) ~ (+22, +10); keep lightness
tgt = lab.copy(); tgt[...,1] = 20; tgt[...,2] = 15
out = lab*(1-ink[...,None]) + tgt*ink[...,None]
reg2 = np.clip(cv2.cvtColor(out.astype(np.float32), cv2.COLOR_LAB2RGB)*255, 0, 255)
im[y0:y1, x0:x1] = reg2
Image.fromarray(im.astype(np.uint8)).save(dst)
