"""Pacific-centred flat map for the New Year facts video; textures and cut-outs come from ../tungi/prep.py."""
import os,sys,json
D=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D+'/../tungi')
import prep   # writes ../tungi/gen
os.chdir(D); os.makedirs('gen',exist_ok=True)
K=6.5   # px per degree; x = 0 at 53 E, y = 0 at 75 N (same formula as XY in index.html)
def path(g):
  o=[]
  for poly in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
    r=[((((a+30)%360)-83)*K,(75-b)*K) for a,b in poly[0]]
    if max(abs(p[0]-q[0]) for p,q in zip(r,r[1:]))>900 or max(p[0] for p in r)<0 or min(p[0] for p in r)>1080 or min(p[1] for p in r)>830: continue
    o.append('M'+'L'.join('%.0f %.0f'%p for p in r)+'Z')
  return ''.join(o)
W=[];KZ=''
for f in json.load(open('../data/ne_50m_admin_0_countries.geojson'))['features']:
  p=path(f['geometry'])
  if f['properties'].get('ADM0_A3')=='KAZ': KZ=p
  else: W.append(p)
assert KZ
open('gen/map.js','w').write('const MAPW=%s,MAPK=%s;'%(json.dumps(''.join(W)),json.dumps(KZ)))
