import sys
from PIL import Image, ImageFilter
# usage: fin.py raw out shape [focus_x 0-1] [focus_y 0-1]
raw,out,shape=sys.argv[1:4]
fx=float(sys.argv[4]) if len(sys.argv)>4 else .5
fy=float(sys.argv[5]) if len(sys.argv)>5 else .5
W,H=(2400,1350) if shape=='wide' else (1200,1500)
im=Image.open(raw).convert('RGB'); w,h=im.size
r=W/H
if w/h>r: cw,ch=int(h*r),h
else: cw,ch=w,int(w/r)
x=int(max(0,min(w-cw,fx*w-cw/2))); y=int(max(0,min(h-ch,fy*h-ch/2)))
im=im.crop((x,y,x+cw,y+ch))
scale=W/cw
im=im.resize((W,H),Image.LANCZOS)
if scale>1.05: im=im.filter(ImageFilter.UnsharpMask(radius=1.2,percent=40,threshold=2))
im.save(out,quality=92,subsampling=0)
print(out,(cw,ch),'scale %.2f'%scale)
