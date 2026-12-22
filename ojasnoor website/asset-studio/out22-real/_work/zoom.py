# usage: python zoom.py <img(with alpha or rgb)> <out> x,y x,y ...   -> 200% crops (200x200 source px -> 400x400), over beige+navy if RGBA
import sys
from PIL import Image
im=Image.open(sys.argv[1]); pts=[tuple(map(int,p.split(','))) for p in sys.argv[3:]]
S=100; tiles=[]
for (x,y) in pts:
    c=(x-S,y-S,x+S,y+S)
    if im.mode=='RGBA':
        for col in ((236,228,214),(38,48,68)):
            b=Image.new('RGBA',im.size,col+(255,)); b.alpha_composite(im); tiles.append(b.crop(c).convert('RGB'))
    else: tiles.append(im.convert('RGB').crop(c))
out=Image.new('RGB',(400*len(tiles),400))
for i,t in enumerate(tiles): out.paste(t.resize((400,400),Image.NEAREST),(400*i,0))
out.save(sys.argv[2])
