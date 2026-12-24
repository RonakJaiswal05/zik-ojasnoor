import cv2, numpy as np
from PIL import Image
def face(src,name,xmax):
    im=cv2.imread('reference/opencap/'+src); crop=im[:,:xmax]
    g=cv2.GaussianBlur(cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY),(0,0),2)
    cs=cv2.HoughCircles(g,cv2.HOUGH_GRADIENT,dp=1,minDist=500,param1=60,param2=30,minRadius=170,maxRadius=260)
    x,y,r=cs[0][0]; print(name,'circle',x,y,r)
    r=r-3
    pad=int(r)+8; H,W=crop.shape[:2]
    big=cv2.copyMakeBorder(crop,pad,pad,pad,pad,cv2.BORDER_REPLICATE)
    cx,cy=int(round(x))+pad,int(round(y))+pad
    sub=big[cy-pad:cy+pad, cx-pad:cx+pad].copy()
    yy,xx=np.mgrid[-pad:pad,-pad:pad]
    d=np.sqrt(xx**2+yy**2)
    # supersampled-ish soft edge
    a=np.clip((r-d)+0.5,0,1)
    # pixels outside original frame -> fill with median face colour near the left
    ox=xx+int(round(x))
    outside=ox<0
    rgb=cv2.cvtColor(sub,cv2.COLOR_BGR2RGB).astype(np.float32)
    ring=(d<r-10)&(d>r-40)&(~outside)&(xx<0)
    med=np.median(rgb[ring],axis=0)
    rgb[outside]=med
    rgb[(xx<0)&(np.abs(ox)<3)]=med
    Image.fromarray(np.dstack([np.clip(rgb,0,255).astype(np.uint8),(a*255).astype(np.uint8)])).save('out23/_work/cut/'+name+'.png')
face('oc-7427.jpg','bloom_capface',640)
face('oc-7435.jpg','aura_capface',560)
