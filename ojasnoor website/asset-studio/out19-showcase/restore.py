"""Put foreground flowers that stood in front of the AI bottle back on top of the real bottle (petal mask: bright, low-chroma)."""
import numpy as np, cv2
from PIL import Image
R = {'aura-desktop': [((268, 763), (55, 50)), ((540, 760), (62, 56))]}
for j, ells in R.items():
    g = np.asarray(Image.open(f'gen/{j}.png').convert('RGB')).astype(np.float32)
    c = np.asarray(Image.open(f'comp/{j}.png').convert('RGB')).astype(np.float32)
    e = np.zeros(g.shape[:2], np.uint8)
    for (cx, cy), (rx, ry) in ells: cv2.ellipse(e, (cx, cy), (rx, ry), 0, 0, 360, 1, -1)
    mn, mx = g.min(2), g.max(2)
    pet = ((mn > 150) & (mx - mn < 70)) | ((g[..., 1] > g[..., 2] + 60) & (g[..., 0] < g[..., 1] + 40) & (mn < 120))  # white petals | yellow-green centres
    pet = (pet & (e > 0)).astype(np.uint8)
    pet = cv2.morphologyEx(pet, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(pet)
    keep = np.zeros_like(pet)
    for k in range(1, n):
        if st[k, cv2.CC_STAT_AREA] > 300: keep[lab == k] = 1
    m = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.2)[..., None]
    out = (g * m + c * (1 - m)).clip(0, 255).astype(np.uint8)
    Image.fromarray(out).save(f'comp/{j}.png')
    x0, y0 = 150, 600; Image.fromarray(out[y0:y0+260, x0:x0+520]).resize((1040, 520)).save(f'_v/{j}-zoom.png')
