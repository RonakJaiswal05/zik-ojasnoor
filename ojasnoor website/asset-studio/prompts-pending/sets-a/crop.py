import sys
from PIL import Image, ImageFilter
im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size
t=4/5
if w/h>t: nw=int(h*t); x=(w-nw)//2; im=im.crop((x,0,x+nw,h))
else:
    nh=int(w/t); y=int((h-nh)*float(sys.argv[3]) if len(sys.argv)>3 else (h-nh)*0.85); im=im.crop((0,y,w,y+nh))
im.save(sys.argv[2],quality=93)
print(im.size)
