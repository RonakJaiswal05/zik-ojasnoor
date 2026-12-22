import sys
from PIL import Image, ImageCms
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB')
assert im.size == (1600, 2000), im.size
icc = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
im.save(dst, 'JPEG', quality=92, icc_profile=icc, subsampling=0, optimize=True)
print(dst, im.size)
