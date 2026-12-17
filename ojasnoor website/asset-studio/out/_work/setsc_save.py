import sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
im.save(dst, quality=93, subsampling=0)
print(dst, im.size)
