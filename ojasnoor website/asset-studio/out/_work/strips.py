import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; n = int(sys.argv[3]) if len(sys.argv) > 3 else 5; sc = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4
im = Image.open(src).convert('RGB'); W, H = im.size; h = H // n
o = Image.new('RGB', (int(W * sc) * n + 8 * (n - 1), int(h * sc)), (255, 0, 0))
for i in range(n):
    o.paste(im.crop((0, i * h, W, (i + 1) * h)).resize((int(W * sc), int(h * sc)), Image.LANCZOS), (i * (int(W * sc) + 8), 0))
o.save(dst, quality=88)
