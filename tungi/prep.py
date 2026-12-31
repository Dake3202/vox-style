"""Paper textures and halftone cut-outs for the collage. Reads img/*.jpg, writes gen/."""
import os,math
os.chdir(os.path.dirname(os.path.abspath(__file__))); os.makedirs('gen',exist_ok=True)
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageOps
rng=np.random.default_rng(3); W,H=1080,1920
def paper(c,name,amp=7):
  n=rng.normal(0,1,(H,W)); b=np.asarray(Image.fromarray((rng.random((H//6,W//6))*255).astype('uint8')).resize((W,H),3)).astype(float)/255-.5
  Image.fromarray((np.array(c)[None,None]+(n*amp*.5+b*amp*1.6)[...,None]).clip(0,255).astype('uint8')).save(f'gen/{name}.jpg',quality=90)
for c,n in (((240,233,218),'paper'),((255,214,10),'yellow'),((28,62,110),'blue'),((215,38,61),'red'),((24,22,26),'black')): paper(c,n,6)
def halftone(im,cell=5,dark=(24,22,26),light=(250,246,236),mix=.0):
  g=np.asarray(ImageOps.autocontrast(im.convert('L'),1)).astype(float)/255; h,w=g.shape
  y,x=np.mgrid[0:h,0:w]; a=math.radians(45); u=(x*math.cos(a)+y*math.sin(a))*math.pi/cell; v=(-x*math.sin(a)+y*math.cos(a))*math.pi/cell
  s=(np.cos(u)*np.cos(v)+1)/2; m=1/(1+np.exp(-(g*1.15-.08-s*.75-.12)*9)); m=(.6*m+.4*g)[...,None]
  o=np.array(dark)*(1-m)+np.array(light)*m
  return Image.fromarray((o*(1-mix)+np.asarray(im.convert('RGB'))*mix).clip(0,255).astype('uint8'))
def cut(im,M,name,border=11):
  p=40;w=Image.new('L',(im.width+2*p,im.height+2*p));w.paste(M,(p,p));b=w.filter(ImageFilter.MaxFilter(border*2+1)).filter(ImageFilter.GaussianBlur(1.2))
  o=Image.new('RGBA',w.size,(255,255,255,0));o.paste((253,251,245,255),(0,0,*w.size),b);t=Image.new('RGBA',w.size);t.paste(im,(p,p));o.paste(t,(0,0),w);o.crop(b.getbbox()).save(f'gen/{name}.png')
def poly(size,q):
  m=Image.new('L',(size[0]*2,size[1]*2));ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in q],fill=255);return m.resize(size,1).filter(ImageFilter.GaussianBlur(1))
def P(s): return [tuple(map(float,a.split(','))) for a in s.split()]
d=Image.open('img/dance.jpg').convert('RGB').crop((400,330,1420,1080)).resize((2040,1500),1)
A='678,88 700,100 790,118 835,150 852,200 848,300 845,420 848,600 848,700 862,790 845,860 810,940 770,1020 700,1090 660,1130 625,1165 612,1165 605,1290 690,1305 790,1310 820,1355 760,1365 680,1340 560,1335 470,1340 410,1395 330,1400 315,1380 350,1330 358,1200 322,1185 318,1140 90,1155 95,1130 270,1040 215,970 110,900 35,815 35,780 110,800 220,855 260,790 310,710 400,670 545,620 580,530 600,420 605,250 605,180 640,120 672,108'
B='1872,78 1850,180 1800,310 1790,440 1800,570 1822,680 1810,800 1760,910 1640,980 1560,1000 1425,1002 1400,1050 1393,1180 1540,1178 1600,1200 1625,1235 1500,1250 1380,1230 1300,1222 1262,1205 1340,1175 1358,1040 1335,985 1180,930 1060,870 1005,820 1012,910 985,950 940,980 880,945 845,905 870,890 872,850 915,910 960,880 968,800 900,775 862,780 850,650 1080,580 1260,540 1550,590 1570,450 1605,360 1650,310 1760,220'
hd=halftone(d,6,mix=.35)
mA=poly(d.size,P(A));mA.paste(0,(0,0),poly(d.size,P('404,1190 470,1150 565,1145 570,1200 550,1290 480,1305 440,1320 402,1310')))
cut(hd,mA,'birdA');cut(hd,poly(d.size,P(B)),'birdB')
c=Image.open('img/cat2.jpg').convert('RGB');cut(halftone(c,5,mix=.25),poly(c.size,P('32,26 60,24 157,152 267,227 392,247 509,207 690,193 891,201 1032,185 1143,161 1153,136 1213,100 1221,161 1246,237 1242,338 1183,352 1103,322 1066,408 1072,448 1197,615 1197,656 1149,664 1143,700 1093,696 1072,640 901,503 871,448 750,454 589,489 549,549 408,603 414,750 368,756 344,660 340,724 291,730 283,670 303,519 332,479 344,307 207,237 66,126 26,56')),'cat')
Image.open('gen/cat.png').transpose(Image.FLIP_TOP_BOTTOM).save('gen/cat.png')   # legs up
h=Image.open('img/cheeks.jpg').convert('RGB');cut(halftone(h,6,mix=.5),poly(h.size,P('841,103 974,44 1122,29 1299,132 1565,206 1713,310 1778,428 1742,723 1683,900 1506,1004 1453,930 1344,906 1240,945 1205,1054 1004,1019 974,1078 862,1054 708,1113 531,1107 496,1048 546,900 590,723 546,516 531,413 590,236 708,147')),'hamster')
g=Image.open('img/h2.jpg').convert('RGB');cut(halftone(g,5,mix=.45),poly(g.size,P('338,139 380,140 415,165 438,186 462,218 481,251 532,245 627,248 680,257 791,246 944,248 1027,267 1085,307 1127,351 1144,386 1150,445 1097,439 1088,480 1062,515 1062,610 1071,657 1062,733 1032,792 985,818 903,826 844,815 797,757 768,686 759,636 680,651 632,657 585,648 556,633 485,610 474,574 432,574 403,614 368,610 321,586 282,551 253,474 251,415 227,368 206,339 221,274 241,210 262,168 297,151')),'hug')
s=Image.open('img/salad.jpg').convert('RGB')
t=np.linspace(0,2*math.pi,90);ex,ey,ea,eb,er=640,492,540,405,math.radians(-9)
cut(halftone(s,5,mix=.45),poly(s.size,[(ex+ea*math.cos(k)*math.cos(er)-eb*math.sin(k)*math.sin(er),ey+ea*math.cos(k)*math.sin(er)+eb*math.sin(k)*math.cos(er)) for k in t]),'salad')
n=Image.open('../img/night.jpg').convert('RGB');n.crop((300,0,1110,1440)).resize((W,H),1).save('gen/night.jpg',quality=90)
