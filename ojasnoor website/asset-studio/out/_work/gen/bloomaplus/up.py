import sys
from PIL import Image, ImageFilter
for n in sys.argv[1:]:
    im=Image.open(n+'.png').convert('RGB')
    s=2000/min(im.size); im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,40,2))
    im.save(n+'-up.png'); print(n,im.size)
