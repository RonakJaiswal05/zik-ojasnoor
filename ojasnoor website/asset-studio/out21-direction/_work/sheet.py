import sys,glob
from PIL import Image, ImageDraw
pat,out=sys.argv[1],sys.argv[2]
fs=sorted(glob.glob(pat)); ims=[]
for f in fs:
    im=Image.open(f).convert('RGB'); im.thumbnail((560,700)); ims.append((f,im))
s=Image.new('RGB',(560*len(ims),730),'white'); d=ImageDraw.Draw(s)
for i,(f,im) in enumerate(ims): s.paste(im,(i*560,30)); d.text((i*560+8,8),f.split('\\')[-1].split('/')[-1],fill='black')
s.save(out,quality=88)
