"""Textures, halftone photos, cutout and map for the Shymkent video. Run from any directory."""
import os,json,re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src=open('../prep.py').read()
exec(src[:src.index("paper(1920")]); exec(src[src.index("def halftone"):src.index("k=Image.open")])
for c,m,a in(((240,233,218),'paperv',7),((255,214,10),'yellowv',5),((28,62,110),'bluev',6)): paper(1080,1920,c,m,a)
P=lambda n:Image.open(f'img/{n}.jpg').convert('RGB')
c=P('citadel'); halftone(c.crop((1100,0,1820,1280)).resize((1080,1920),1),7).save('img/citadel_ht.jpg',quality=92)
if os.path.exists('img/old.jpg'):
  o=ImageOps.autocontrast(P('old').crop((26,22,934,842)).convert('L'),1); ImageOps.colorize(o,(38,28,20),(250,238,212)).save('img/old_s.jpg',quality=93)
i=src.index('KX,KY'); os.makedirs('data',exist_ok=True)
s=src[i:].replace("open('data/","open('../data/").replace("out['alm']=pr((76.92,43.25))","out['alm']=pr((76.92,43.25)); out['shy']=pr((69.59,42.32)); out['road']=[pr(c) for c in((85,44.0),(80.2,44.2),(76.92,43.25),(74.6,42.87),(71.37,42.9),(69.59,42.32),(69.24,41.3),(66.97,39.65),(64.42,39.77),(60,37.6))]")
exec(s)
os.rmdir('data')
