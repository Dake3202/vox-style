import numpy as np, json, math
from PIL import Image,ImageDraw,ImageFilter,ImageOps
rng=np.random.default_rng(3)
def paper(w,h,c,name,amp=7):
  n=rng.normal(0,1,(h,w)); b=np.asarray(Image.fromarray((rng.random((h//6,w//6))*255).astype('uint8')).resize((w,h),3)).astype(float)/255-.5
  a=np.array(c)[None,None]+(n*amp*.5+b*amp*1.6)[...,None]; Image.fromarray(a.clip(0,255).astype('uint8')).save(f'img/{name}.jpg',quality=90)
paper(1920,1080,(240,233,218),'paper'); paper(1920,1080,(255,214,10),'yellow',5); paper(1920,1080,(28,62,110),'blue',6)
def halftone(im,cell=6,dark=(24,22,26),light=(246,241,230)):
  g=np.asarray(ImageOps.autocontrast(im.convert('L'),1)).astype(float)/255; h,w=g.shape
  y,x=np.mgrid[0:h,0:w]; a=math.radians(45); u=(x*math.cos(a)+y*math.sin(a))*math.pi/cell; v=(-x*math.sin(a)+y*math.cos(a))*math.pi/cell
  s=(np.cos(u)*np.cos(v)+1)/2; m=1/(1+np.exp(-(g*1.15-.08-s*.75-.12+.0)*9)); m=.65*m+.35*g
  return Image.fromarray((np.array(dark)*(1-m[...,None])+np.array(light)*m[...,None]).astype('uint8'))
def cut(im,poly,name,border=12):
  S=2;M=Image.new('L',(im.width*S,im.height*S));ImageDraw.Draw(M).polygon([(x*S,y*S) for x,y in poly],fill=255);M=M.resize(im.size,1)
  p=40;W=Image.new('L',(im.width+2*p,im.height+2*p));W.paste(M,(p,p));B=W.filter(ImageFilter.MaxFilter(border*2+1)).filter(ImageFilter.GaussianBlur(1.2))
  o=Image.new('RGBA',W.size,(255,255,255,0));o.paste((253,251,245,255),(0,0,*W.size),B);t=Image.new('RGBA',W.size);t.paste(im,(p,p));o.paste(t,(0,0),W);o.crop(B.getbbox()).save(f'img/{name}.png')
k=Image.open('img/khan1.jpg').convert('RGB');f=2.4
P=[(394,0),(400,0),(402,80),(430,95),(444,132),(478,205),(535,272),(615,330),(700,372),(799,405),(799,532),(0,532),(0,405),(90,372),(188,325),(268,265),(322,200),(352,132),(366,92),(393,80)]
cut(halftone(k),[(x*f,y*f) for x,y in P],'khan_cut')
n=Image.open('img/night.jpg').convert('RGB'); bx=(575,155,670,330); z=5
b=n.crop([int(v*f) for v in bx]);b=b.resize((95*z*2,175*z*2),1).resize((95*z,175*z),1)
Q=[(622,166),(640,176),(655,183),(649,210),(637,235),(631,270),(634,325),(606,325),(611,270),(606,235),(594,210),(588,183),(604,176)]
cut(halftone(b,5),[((x-575)*z,(y-155)*z) for x,y in Q],'bay_cut',10)
halftone(n.crop((0,360,1920,1440)),6).save('img/night_ht.jpg',quality=92)
Image.open('img/metro.jpg').convert('RGB').crop((0,180,1920,1260)).save('img/metro_c.jpg',quality=93)
# map
KX,KY,LON,LAT=34,34/math.cos(math.radians(48)),46,56
pr=lambda c:((c[0]-LON)*KX,(LAT-c[1])*KY)
def path(g,close):
  polys=g['coordinates'] if g['type'].startswith('Multi') else [g['coordinates']]
  rings=[r for p in polys for r in p] if close else polys
  return ''.join('M'+'L'.join('%.1f,%.1f'%pr(c) for c in r)+('Z' if close else '') for r in rings)
out={'kz':'','nb':'','lakes':'','esil':[]}
for F in json.load(open('data/ne_50m_admin_0_countries.geojson'))['features']:
  p=F['properties']
  if p['ADMIN']=='Kazakhstan': out['kz']=path(F['geometry'],1)
  elif p['ADMIN'] in('Russia','China','Uzbekistan','Turkmenistan','Kyrgyzstan','Mongolia','Tajikistan'): out['nb']+=path(F['geometry'],1)
for F in json.load(open('data/ne_50m_lakes.geojson'))['features']:
  if any(s in str(F['properties'].get('name')) for s in('Balkhash','Aral','Zaysan','Balqash','Alakol')): out['lakes']+=path(F['geometry'],1)
for F in json.load(open('data/ne_10m_rivers_lake_centerlines.geojson'))['features']:
  if str(F['properties'].get('name_en') or F['properties'].get('name')) in('Ishim','Esil'):
    g=F['geometry']; out['esil']+=[[pr(c) for c in l] for l in(g['coordinates'] if g['type'][0]=='M' else [g['coordinates']])]
out['ast']=pr((71.43,51.15)); out['alm']=pr((76.92,43.25))
open('map.js','w').write('window.MAP='+json.dumps(out))
R=6371;la,lo,la2,lo2=map(math.radians,(51.15,71.43,43.25,76.92));print('km',R*math.acos(math.sin(la)*math.sin(la2)+math.cos(la)*math.cos(la2)*math.cos(lo-lo2)),out['ast'],out['alm'],[ (len(l),l[0],l[-1]) for l in out['esil']])
