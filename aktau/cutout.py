"""One-off: python3 cutout.py source.jpg name [scale] [poly=x,y;...] [crop=x0,y0,x1,y1]. Pixel coordinates of the source. Writes a grainy greyscale img/name.png. Needs rembg unless poly is given."""
import sys
from PIL import Image,ImageOps,ImageEnhance,ImageFilter,ImageDraw
import numpy as np
im=Image.open(sys.argv[1]).convert('RGB');n=sys.argv[2];o=dict(a.split('=') for a in sys.argv[3:]);k=float(o.get('scale',1))
P=[tuple(map(float,p.split(','))) for p in o['poly'].split(';')] if 'poly' in o else None
if P: b=(int(min(p[0] for p in P))-4,int(min(p[1] for p in P))-4,int(max(p[0] for p in P))+4,int(max(p[1] for p in P))+4)
else: b=tuple(map(int,o['crop'].split(','))) if 'crop' in o else (0,0,*im.size)
im=im.crop(b);W,H=int(im.width*k),int(im.height*k);im=im.resize((W,H),1)
if P: m=Image.new('L',(W*2,H*2));ImageDraw.Draw(m).polygon([((x-b[0])*k*2,(y-b[1])*k*2) for x,y in P],fill=255);m=m.resize((W,H),1)
else:
  from rembg import remove,new_session
  m=remove(im,session=new_session('isnet-general-use'),only_mask=True).convert('L');m=Image.fromarray((np.clip((np.asarray(m)/255.-.25)/.6,0,1)*255).astype('uint8'))
hist=ImageOps.grayscale(im);g=ImageOps.autocontrast(hist,cutoff=1,mask=m.point(lambda v:255 if v>128 else 0));g=ImageEnhance.Contrast(g).enhance(1.15).filter(ImageFilter.UnsharpMask(2,90,2))
r=np.random.default_rng(1);z=np.asarray(Image.fromarray(r.normal(128,60,(int(H/1.6)+1,int(W/1.6)+1)).clip(0,255).astype('uint8')).resize((W,H),2)).astype('f4')-128
g=Image.fromarray((np.asarray(g)*.92+14+z*.42).clip(0,255).astype('uint8'));c=Image.merge('LA',(g,m));c=c.crop(m.getbbox());c.save(f'img/{n}.png',optimize=True);print(n,c.size)
