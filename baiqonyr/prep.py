"""Map of Kazakhstan and the cut-outs for the Baikonur video; textures come from ../tungi/prep.py."""
import os,sys,json
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/../tungi')
import prep as T   # writes ../tungi/gen
from PIL import Image
os.chdir(D); os.makedirs('gen',exist_ok=True)
X=lambda a:(a-46)*24; Y=lambda b:(56-b)*36   # same formula as XY in index.html
def path(g):
  o=[]
  for p in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
    r=[(X(a),Y(b)) for a,b in p[0]]
    if max(q[0] for q in r)<-200 or min(q[0] for q in r)>1300 or max(q[1] for q in r)<-400 or min(q[1] for q in r)>1100: continue
    o.append('M'+'L'.join('%.1f %.1f'%q for q in r)+'Z')
  return ''.join(o)
load=lambda n:json.load(open('../data/'+n))['features']
kz=next(path(f['geometry']) for f in load('ne_50m_admin_0_countries.geojson') if f['properties'].get('ADM0_A3')=='KAZ')
lk=''.join(path(f['geometry']) for f in load('ne_50m_lakes.geojson'))
open('gen/map.js','w').write('const MAPK=%s,LAKE=%s;'%(json.dumps(kz),json.dumps(lk)))
g=Image.open('img/gagarin.jpg').convert('RGB')
T.cut(T.halftone(g,5,mix=.3),T.poly(g.size,T.P('383,540 398,520 395,440 397,340 420,275 470,232 520,212 540,200 556,214 640,216 720,228 800,262 850,310 872,370 874,430 868,510 882,520 882,570 862,640 838,690 830,735 900,760 1000,790 1100,835 1185,880 1210,940 1228,1040 1245,1150 1262,1280 1280,1340 1280,1600 0,1600 0,1400 18,1290 45,1120 62,960 90,905 200,850 330,790 440,742 470,735 455,685 432,672 405,630 386,580')),'gagarin')
u=Image.open('img/u2.jpg').convert('RGB')
T.cut(T.halftone(u,4,mix=.3).point(lambda v:min(255,int(v*1.35+14))),T.poly(u.size,T.P('44,440 62,426 110,418 195,412 235,388 275,383 320,386 480,394 650,400 700,388 838,347 887,348 850,402 900,404 1040,392 1080,366 1115,290 1172,183 1230,183 1232,402 1252,412 1246,425 1208,434 1205,494 1060,506 900,513 750,505 690,502 548,548 400,592 250,634 207,642 206,662 120,662 96,655 85,627 180,586 384,487 200,476 90,466 52,455')),'u2')
