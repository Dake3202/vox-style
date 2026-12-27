"""One-off: python3 cutout.py source.jpg name [x0 y0 x1 y1 as fractions | poly=x,y;x,y;... in source pixels]. Removes the background (rembg, ISNet) and writes img/name.png in greyscale."""
import sys,os
from PIL import Image,ImageOps,ImageEnhance,ImageFilter,ImageDraw
import numpy as np
from rembg import remove,new_session
im=ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB');n=sys.argv[2]
poly=len(sys.argv)>3 and sys.argv[3].startswith('poly=') and [tuple(map(float,p.split(','))) for p in sys.argv[3][5:].split(';')]
if len(sys.argv)>3 and not poly: f=list(map(float,sys.argv[3:7]));w,h=im.size;im=im.crop((int(f[0]*w),int(f[1]*h),int(f[2]*w),int(f[3]*h)))
k=min(1400/im.width,1600/im.height,2.6);im=im.resize((int(im.width*k),int(im.height*k)),3)
if poly:
  m=Image.new('L',(im.width*2,im.height*2));ImageDraw.Draw(m).polygon([(x*k*2,y*k*2) for x,y in poly],fill=255);m=m.resize(im.size,1)
else: m=remove(im,session=new_session('isnet-general-use'),only_mask=True).convert('L')
m=Image.fromarray((np.clip((np.asarray(m)/255.-.25)/.6,0,1)*255).astype('uint8'))
g=ImageEnhance.Contrast(ImageOps.autocontrast(ImageOps.grayscale(im),cutoff=1)).enhance(1.2)
# soft shadow under the cutout
P=50;W,H=im.size;sh=Image.new('L',(W+2*P,H+2*P));sh.paste(m,(P+10,P+16));sh=sh.filter(ImageFilter.GaussianBlur(18)).point(lambda v:int(v*.45))
o=Image.new('RGBA',sh.size);o.putalpha(sh);c=Image.merge('LA',(g,m)).convert('RGBA');t=Image.new('RGBA',sh.size);t.paste(c,(P,P));o=Image.alpha_composite(o,t)
b=o.getchannel('A').getbbox();o=o.crop(b);o.convert('LA').save(f'img/{n}.png',optimize=True);print(n,o.size)
