import sys,glob
from PIL import Image,ImageDraw
files=sorted(glob.glob(sys.argv[1])); out=sys.argv[2]; cols=int(sys.argv[3]) if len(sys.argv)>3 else 6; w=int(sys.argv[4]) if len(sys.argv)>4 else 320
h=int(w*1.25); rows=(len(files)+cols-1)//cols
s=Image.new('RGB',(cols*w,rows*(h+24)),'white'); d=ImageDraw.Draw(s)
for k,f in enumerate(files):
    im=Image.open(f).convert('RGB'); im.thumbnail((w,h)); x,y=(k%cols)*w,(k//cols)*(h+24); s.paste(im,(x,y)); d.text((x+4,y+h+5),f.replace('\\','/').split('/')[-1],fill='black')
s.save(out,quality=88)
