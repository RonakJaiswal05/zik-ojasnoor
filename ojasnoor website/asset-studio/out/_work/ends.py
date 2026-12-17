from PIL import Image
import sys
S=sys.argv[1]
for n in ['aura','bloom']:
    im=Image.open('cutouts/%s.png'%n); w,h=im.size
    bg=Image.new('RGBA',im.size,(251,248,244,255)); bg.alpha_composite(im); bg=bg.convert('RGB')
    t=bg.crop((0,0,w,90)).resize((w*2,180),Image.LANCZOS); b=bg.crop((0,h-200,w,h)).resize((w*2,400),Image.LANCZOS)
    s=bg.crop((0,400,60,620)).resize((120,440),Image.LANCZOS); s2=bg.crop((w-60,400,w,620)).resize((120,440),Image.LANCZOS)
    o=Image.new('RGB',(w*2+260,580),(255,255,255)); o.paste(t,(0,0)); o.paste(b,(0,180)); o.paste(s,(w*2+10,0)); o.paste(s2,(w*2+135,0)); o.save(S+'/ends_%s.png'%n)
