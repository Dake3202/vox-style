"""Crumpled grid paper and the Caspian map paths. Run from any directory."""
import os,json
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
W,H=1080,1920
def paper(seed,name):
  r=np.random.default_rng(seed);y,x=np.mgrid[0:H//2,0:W//2].astype('f4')*2;s=np.zeros_like(x)
  for i in range(330):
    cx,cy,a=r.uniform(0,W),r.uniform(0,H),r.uniform(0,np.pi);l=r.uniform(60,520);d=(x-cx)*np.sin(a)-(y-cy)*np.cos(a);u=(x-cx)*np.cos(a)+(y-cy)*np.sin(a)
    d=d+14*np.sin(u/r.uniform(40,130)+r.uniform(0,6));s+=r.normal(0,1)*np.sign(d)*np.exp(-np.abs(d)/r.uniform(12,90))*np.exp(-(u/l)**4)
  s=s/s.std();im=Image.fromarray((np.clip(232+s*7.5,0,255)).astype('uint8')).resize((W,H),3).filter(ImageFilter.GaussianBlur(.8))
  g=Image.new('L',(W,H),0);d=ImageDraw.Draw(g)
  for k in range(0,H,105): d.line([(0,k+20+r.normal(0,2)),(W,k+20+r.normal(0,2))],fill=46,width=4)
  for k in range(0,W,105): d.line([(k+30+r.normal(0,2),0),(k+30+r.normal(0,2),H)],fill=34,width=4)
  a=np.asarray(im).astype('f4')-np.asarray(g.filter(ImageFilter.GaussianBlur(1.6))).astype('f4')*.75+r.normal(0,2.2,(H,W));a=np.clip(a,0,250)
  Image.fromarray(np.stack([a,a,np.clip(a+1.5,0,255)],-1).astype('uint8')).save(f'img/{name}.jpg',quality=90)
for i in range(3): paper(10+i,f'pap{i}')
# countries around the Caspian, drawn so the sea is the gap
def pr(c): return (c[0]-51.2)*58*.74+540,(42.3-c[1])*58+1130
o=[]
for f in json.load(open('../data/ne_50m_admin_0_countries.geojson'))['features']:
  n=f['properties']['ADMIN']
  g=f['geometry']
  for p in(g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
    if any(38<c[0]<64 and 28<c[1]<50 for c in p[0]): o.append(('k' if n=='Kazakhstan' else 'o',''.join('M'+'L'.join('%.0f,%.0f'%pr(c) for c in q)+'Z' for q in p)))
open('map.js','w').write('window.MAP='+json.dumps(o)+';window.AK='+json.dumps(pr((51.17,43.65))))
