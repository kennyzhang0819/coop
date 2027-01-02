"""Lays pictures of tools/sketch_shot.gd side by side on the darkness of the prepare page, with a soft glow round what shines (teal, or amber with
AMBER=1 before it; the page does not have that glow yet): python3.13 tools/sketch_page.py <out.jpg> <png> ..."""
import os
import sys
import numpy as np
from PIL import Image, ImageFilter
out,*fs=sys.argv[1:]
hue=(60,225,210) if 'AMBER' not in os.environ else (255,176,70)
row=[]
for f in fs:
    i=Image.open(f).convert('RGBA'); i=i.resize((i.width//2,i.height//2),Image.LANCZOS); w,h=i.size
    y,x=np.mgrid[0:h,0:w]; r=np.hypot((x-w*.5)/w,(y-h*.42)/h)
    bg=np.array([62,55,52])*np.clip(1-r*1.25,0,1)[...,None]+np.array([13,11,12])
    a=np.asarray(i,float); al=a[...,3:]/255; c=a[...,:3]*al+bg*(1-al)
    hv=np.array(hue,float); hv/=np.linalg.norm(hv)
    l=a[...,:3]; lum=l.max(-1); sat=(lum-l.min(-1))/np.maximum(lum,1)
    close=(l@hv)/np.maximum(np.linalg.norm(l,axis=-1),1)
    m=np.clip((lum-170)/60,0,1)*np.clip((close-(0.94 if hue[0]>200 else 0.965))/0.03,0,1)*al[...,0]
    M=Image.fromarray((m*255).astype('uint8'))
    g=sum(np.asarray(M.filter(ImageFilter.GaussianBlur(s)),float)/255*k for s,k in ((5,.5),(18,.8),(60,1.4)))
    c=255-(255-c)*(1-np.clip(g[...,None]*np.array(hue)/255*0.75,0,1))
    row.append(np.clip(c,0,255).astype('uint8'))
Image.fromarray(np.concatenate(row,1)).save(out,quality=88)
