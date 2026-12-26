import re
src=open('prep.py').read(); exec(src[:src.index("paper(1920")]); exec(src[src.index("def halftone"):src.index("def cut")])
n=Image.open('img/night.jpg').convert('RGB'); halftone(n.crop((960,0,1770,1440)).resize((1080,1920),1),7).save('img/night_htv.jpg',quality=92)
for c,m,a in(((240,233,218),'paper',7),((255,214,10),'yellow',5),((28,62,110),'blue',6)): paper(1080,1920,c,m+'v',a)
s=open('index.html').read()
def r(a,b):
  global s
  assert a in s,a
  s=s.replace(a,b)
r('width:1920px;height:1080px','width:1080px;height:1920px')
for m in('paper','yellow','blue'): r(f'url(img/{m}.jpg)',f'url(img/{m}v.jpg)')
r('bottom:44px;text-align:center;font:700 62px','top:1400px;text-align:center;font:700 66px')
r('night_ht.jpg','night_htv.jpg'); r('metro_c.jpg','metro.jpg')
r('viewBox="0 0 1920 1080"','viewBox="0 0 1080 1920"'); r('translate(960 480)','translate(540 780)')
r("for(let i=0;i<17;i++)for(let j=0;j<4;j++)dots+=`<g class=\"d\" transform=\"translate(${118+i*105} ${600+j*82})\">","for(let k=0;k<68;k++)dots+=`<g class=\"d\" transform=\"translate(${134+k%8*116} ${570+(k>>3)*90}) scale(1.15)\">")
r('M740 660L1700 280M750 290L1690 670','M80 500L985 220M90 230L975 490')
# map scene 6
r('z=lerp(1.3,3.4,k)','z=lerp(.75,2.4,k)')
r('x=850;y=440;z=1.25','x=850;y=440;z=.75'); r('z=lerp(2.6,2.1,p)','z=lerp(1.9,1.7,p)'); r('z=lerp(1.25,z,k)','z=lerp(.75,z,k)'); r('z=lerp(z,1.35,k)','z=lerp(z,.75,k)')
r('scale(${B(k)})"><circle r="8"','scale(${B(k)*1.5/z})"><circle r="8"')
r('M250 850H1050Q1500 850 1500 560V230','M150 1250H650Q900 1250 900 1000V500'); r('M1360 270L1500 80L1640 270Z','M770 540L900 360L1030 540Z')
r('i<9;i++)g+=`<path class="l" d="M${300+i*165} 560V900"/>`','i<7;i++)g+=`<path class="l" d="M${150+i*130} 720V1220"/>`'); r('i<4;i++)g+=`<path class="l" d="M200 ${590+i*95}H1720"/>`','i<5;i++)g+=`<path class="l" d="M90 ${760+i*105}H990"/>`')
r('M1920 330Q1500 220 1200 380T500 360T0 300','M1080 480Q820 370 620 520T250 500T0 440'); r('M260 732H1660','M120 970H960'); r('cx="960" cy="732"','cx="540" cy="970"')
r('M0 470Q400 560 800 440T1920 420V1080H0Z','M0 600Q300 690 600 580T1080 560V1920H0Z'); r('M0 450Q400 540 800 420T1920 400','M0 600Q300 690 600 580T1080 560')
r('800-v','1300-v');r('800-a','1300-a');r('800-b','1300-b');r('b=560*k','b=800*k');r('a=104.7*','a=149.5*')
r('ЦЕЛИНОГРАД\',','ЦЕЛИНО-<br>ГРАД\',');r('НҰР-СҰЛТАН\',','НҰР-<br>СҰЛТАН\',');r('СОЛ ЖАҒАЛАУ</div>','СОЛ<br>ЖАҒАЛАУ</div>')
# overrides: scene -> child index -> css
OV={0:{1:'left:90px;top:300px;font-size:190px',2:'left:90px;top:570px;font-size:160px'},
1:{0:'height:1300px;left:253px;top:560px',1:'left:95px;top:235px;font-size:190px'},
2:{0:'left:90px;top:170px',1:'top:225px;font-size:215px'},
3:{0:'object-position:32% 0',1:'left:100px;top:260px'},
4:{0:'top:250px;font-size:290px',1:'top:590px;font-size:290px',2:'top:980px;font-size:195px'},
5:{0:'top:420px;font-size:460px',1:'top:1040px;font-size:60px'},
6:{1:'left:430px;top:340px;font-size:120px',2:'left:430px;top:220px;font-size:80px',3:'left:300px;top:600px'},
7:{0:'left:90px;top:400px;width:900px;height:680px'},
12:{0:'top:330px;font-size:92px',1:'top:560px;font-size:260px'},
13:{1:'left:90px;top:660px;font-size:150px'},
14:{0:'left:90px;top:380px;width:900px'},
15:{1:'left:100px;top:210px',2:'left:100px;top:390px'},
16:{1:'left:100px;top:210px;font-size:125px',2:'right:90px;top:1260px'},
17:{0:'left:290px;top:210px;width:500px;height:500px',1:'left:100px;top:750px;font-size:165px',2:'left:100px;top:940px;font-size:165px',3:'left:100px;top:1190px;font-size:49px'},
18:{1:'left:430px;top:570px',2:'left:100px;top:300px',3:'left:100px;top:780px;font-size:200px'},
19:{0:'height:1250px;left:50px;top:640px',1:'left:480px;top:240px;font-size:230px',2:'left:560px;top:560px;font-size:36px'},
20:{0:'width:1060px;left:-40px;top:640px',1:'left:210px;top:290px',2:'height:1000px;left:640px;top:340px'},
21:{0:'left:90px;top:170px;font-size:26px',1:'left:120px;width:340px',2:'left:560px;width:340px',3:'left:120px;width:340px;font-size:72px',4:'left:540px;width:380px;font-size:72px',5:'left:120px;width:340px;top:1300px',6:'left:560px;width:340px;top:1300px',7:'left:80px;top:560px;font-size:170px'},
22:{0:'object-position:82% 0',1:'left:100px;top:260px;font-size:220px'},24:{0:'object-position:30% 0',1:'left:100px;top:260px;font-size:220px'},25:{0:'object-position:32% 0',1:'left:80px;top:260px;font-size:175px'},
26:{0:'width:760px;left:-50px;top:790px',1:'height:610px;left:760px;top:690px',2:'top:230px;font-size:260px',3:'top:560px;font-size:72px',4:'left:0;right:0;bottom:auto;top:1300px;padding:22px 70px;font-size:25px;line-height:1.45;white-space:normal'}}
for i in(8,10): OV[i]={0:'top:260px',1:'top:560px;font-size:245px',2:'top:1130px;font-size:40px'}
for i in(9,11): OV[i]={0:'top:240px',1:'top:480px;font-size:250px',2:'top:1150px;font-size:40px'}
import json
s=s.replace("sc(42.65,45.1,","sc(42.65,44.7,").replace("(t,43.2,1)},[42.7,43.2,44.0]","(t,43.2,1)},[42.7,43.2,44.0]")
cta='''
let conf='';for(let i=0;i<46;i++)conf+=`<rect class="cf" x="-14" y="-9" width="${22+i%3*10}" height="${14+i%4*5}" fill="${['#d7263d','#18161a','#fdfbf5','#1f6f9f'][i%4]}"/>`;
sc(44.7,99,'y','<div class="a o c w1" style="top:215px;font-size:150px">ТАҒЫ КЕРЕК</div><div class="a o c w2" style="top:425px;font-size:170px"><span class="red">ПЕ?</span></div><div class="a h" style="left:70px;top:690px;width:940px;height:210px;background:#fdfbf5;border:12px solid #18161a;border-radius:105px;text-align:center;font:700 128px/176px Osw"></div><svg>'+conf+'</svg><div class="a o btn" style="left:190px;top:980px;width:700px;height:230px;border-radius:40px;text-align:center;font-size:150px;line-height:215px;color:#fff"></div><svg class="cu" viewBox="0 0 1080 1920"><path class="cp" d="M0 0V150L36 118L62 178L92 165L66 107H114Z" fill="#fff" stroke="#18161a" stroke-width="9" stroke-linejoin="round"/></svg>',(s,t)=>{const T=CTA.click;pop(s.q('.w1'),t,44.72,-3);pop(s.q('.w2'),t,CTA.pe,3);const h='@lifeofdake',n=Math.floor((t-45.1)/.055);s.q('.h').textContent=n<0?'':h.slice(0,n)+(n<h.length||Math.floor(t*2)%2?'|':'');pop(s.q('.h'),t,44.95,0);const b=s.q('.btn');pop(b,t,CTA.btn,-2);const on=t>=T;b.style.background=on?'#1d8a4e':'#d7263d';b.textContent=on?'ЖАЗЫЛДЫҢ ✓':'ЖАЗЫЛ!';b.style.fontSize=on?'92px':'150px';if(t>CTA.btn+.2)b.style.transform=`rotate(-2deg) scale(${1-.12*Math.max(0,1-Math.abs(t-T)/.1)+(on?.05*Math.sin((t-T)*7):.03*Math.sin(t*14))})`;
const k=E((t-CTA.btn-.1)/(T-CTA.btn-.15));s.q('.cp').setAttribute('transform',`translate(${lerp(1150,690,k)} ${lerp(1750,1110,k)}) scale(${1.2-.2*Math.max(0,1-Math.abs(t-T)/.1)})`);
s.d.querySelectorAll('.cf').forEach((c,i)=>{const u=t-T;if(u<0){c.style.opacity=0;return}c.style.opacity=1;const a=i*2.4,v=500+i*37%600;c.setAttribute('transform',`translate(${540+Math.cos(a)*v*u*1.1} ${1090+Math.sin(a)*v*u*.9-620*u+900*u*u}) rotate(${i*40+u*300})`)})},[CTA.pe,CTA.btn,CTA.click]);
const OV='''+json.dumps(OV,ensure_ascii=False)+''';for(const i in OV)for(const j in OV[i])S[i].d.children[j].style.cssText+=';'+OV[i][j];
'''
i=s.index("const cap=document"); s=s[:i]+cta+s[i:]
s=s.replace('<script src="words.js"></script>','<script src="words.js"></script><script src="cta.js"></script>').replace('t<42.65&&!','t<42.65&&!')
open('v.html','w').write(s)
