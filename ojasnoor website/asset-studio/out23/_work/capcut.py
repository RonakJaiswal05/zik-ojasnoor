import cv2, numpy as np
from PIL import Image
OUT='out23/_work/cut/'
import os; os.makedirs(OUT,exist_ok=True)
def cut(src, xmax, name):
    im=cv2.imread('reference/opencap/'+src)
    h,w=im.shape[:2]
    crop=im[:, :xmax].copy()
    g=cv2.cvtColor(crop,cv2.COLOR_BGR2GRAY)
    m=(g>70).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); blob=(lab==k).astype(np.uint8)
    gc=np.where(cv2.erode(blob,np.ones((15,15)))>0,cv2.GC_FGD,np.where(cv2.dilate(blob,np.ones((25,25)))>0,cv2.GC_PR_FGD,cv2.GC_BGD)).astype(np.uint8)
    bg=np.zeros((1,65));fg=np.zeros((1,65))
    cv2.grabCut(crop,gc,None,bg,fg,4,cv2.GC_INIT_WITH_MASK)
    a=np.where((gc==1)|(gc==3),255,0).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(a)
    k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); a=np.where(lab==k,255,0).astype(np.uint8)
    a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((9,9)))
    a=cv2.GaussianBlur(a,(0,0),1.0)
    a=np.clip((a.astype(float)-20)*1.1,0,255).astype(np.uint8)
    x,y,ww,hh=cv2.boundingRect((a>10).astype(np.uint8))
    rgb=cv2.cvtColor(crop,cv2.COLOR_BGR2RGB)
    # decontaminate edges: push interior colour outward
    inner=cv2.erode((a>250).astype(np.uint8),np.ones((5,5)))
    fill=rgb.copy().astype(np.float32)
    msk=inner.astype(np.float32)
    num=cv2.GaussianBlur(fill*msk[...,None],(0,0),4); den=cv2.GaussianBlur(msk,(0,0),4)[...,None]+1e-6
    ext=num/den; band=(a<250)&(a>0)
    rgb2=rgb.astype(np.float32); rgb2[band]=ext[band]
    rgba=np.dstack([np.clip(rgb2,0,255).astype(np.uint8),a])[max(0,y-6):y+hh+6, max(0,x-6):x+ww+6]
    Image.fromarray(rgba).save(OUT+name+'.png'); print(name, rgba.shape, 'touches-left' if x<=1 else '')
cut('oc-7427.jpg',640,'bloom_capside')
cut('oc-7435.jpg',560,'aura_capside')
