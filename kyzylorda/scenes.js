// Monochrome poster style: vignette or black ground, one red shape, greyscale cutouts, words fading in on the voice.
const CUTS=[0,5.7,10.9,16.0,19.1,23.1,27.6,32.3,37.5],S=[],RED='#d50d0d';
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),L=(a,b,k)=>a+(b-a)*k,out=k=>1-Math.pow(1-cl(k),4),io=k=>{k=cl(k);return k*k*(3-2*k)},inn=k=>Math.pow(cl(k),3);
// W(x,y,size,[[word,time],...],weight): a line of words
const W=(x,y,z,ws,c='',f=400)=>`<div class="t" style="left:${x}px;top:${y}px;font-size:${z}px;font-weight:${f};${c}">${ws.map(w=>`<span data-t="${w[1]}">${w[0]}</span>`).join('')}</div>`;
const img=(n,x,y,w,c='')=>`<img class="a ${n}" src="img/${n}.png" style="left:${x}px;top:${y}px;width:${w}px;${c}">`;
const M=(x,y,s,c='')=>`<div class="m" style="left:${x}px;top:${y}px;${c}">${s}</div>`;
const bars=(x,y,w,h,c='#0b0b0c')=>{let o='';for(let i=0,p=0;p<w;i++){const b=2+(i*7%5)*1.5;o+=`<rect x="${x+p}" y="${y}" width="${b}" height="${h}" fill="${c}"/>`;p+=b+3+(i*3%4)*2}return o};
const cross=(x,y,r,c)=>`<path d="M${x-r} ${y}H${x+r}M${x} ${y-r}V${y+r}" stroke="${c}" stroke-width="2.5"/>`;
const ring=(x,y,r,n,sz,c)=>{let o='';for(let i=0;i<n;i++){const a=i/n*6.2832;o+=`<circle cx="${x+Math.cos(a)*r}" cy="${y+Math.sin(a)*r}" r="${sz}" fill="${c}"/>`}return o};
// sc(ground, html, fn): layers .l carry data-p (parallax). from/to = camera [x,y,zoom]
function sc(bg,cam,html,fn){const i=S.length,d=document.createElement('div');d.className='s '+bg;d.innerHTML='<div class="w">'+html+'</div>';document.body.appendChild(d);S.push({d,cam,fn,a:CUTS[i],b:CUTS[i+1],w:d.firstChild,ls:[...d.querySelectorAll('.l')],ts:[...d.querySelectorAll('.t span')],q:c=>d.querySelector(c)})}
const op=(e,k)=>{e.style.opacity=k};
// 1 name
sc('g',[0,300,1.0, 0,-20,1.05],`<div class="l" data-p=".5"><svg><circle class="c" cx="540" cy="800" r="350" fill="${RED}"/><g class="r">${ring(540,800,455,90,4,RED)}</g></svg></div>
<div class="l" data-p="1"><svg>${bars(690,1500,230,64)}<circle cx="905" cy="1330" r="52" fill="${RED}"/></svg>${M(80,120,'<b style="font-size:46px;letter-spacing:-.03em;line-height:1">ҚЫЗЫЛ\nОРДА</b>')}${M(80,245,'қала туралы қысқа фильм')}${M(850,120,'44°51′ N\n65°30′ E')}${M(80,1520,'СЫРДАРИЯ\nбойы')}</div>
<div class="l" data-p="1.25">${img('tower',95,640,890)}</div>
<div class="l" data-p="1.5">${W(265,600,150,[['қызыл',.62]],'color:#fff',500)}${W(300,725,210,[['орда',1.92]],'color:#fff',600)}${W(150,1235,84,[['екі',3.25],['сөз',3.6]])}${W(144,1315,150,[['бір',4.3],['тағдыр',4.55]],'',600)}</div>`,
(s,t)=>{s.q('.c').setAttribute('r',350*out(t/1.1));s.q('.r').setAttribute('transform',`rotate(${t*7} 540 800)`);op(s.q('.tower'),io((t-1.75)/.5))});
// 2 capital
sc('g',[-170,40,1.02, 40,-70,1.12],`<div class="l" data-p=".45"><svg><path d="M-60 470A600 600 0 0 0 1140 470M-60 1500A600 600 0 0 1 1140 1500M60 150V1770M1020 150V1770" fill="none" stroke="#0b0b0c" stroke-width="2" opacity=".55"/><rect x="250" y="440" width="580" height="760" fill="${RED}"/><rect class="o" x="195" y="385" width="690" height="870" fill="none" stroke="${RED}" stroke-width="5"/><path d="M0 1330H1080M0 1372H1080" stroke="#0b0b0c" stroke-width="2"/></svg>${M(110,1336,'АҚМЕШІТ      ПЕРОВСК      ҚЫЗЫЛОРДА      АҚМЕШІТ      ПЕРОВСК')}</div>
<div class="l" data-p="1">${img('akmeshit',30,1080,1020)}<svg><rect class="sq" width="78" height="78" fill="#fff"/></svg></div>
<div class="l" data-p="1.45">${W(272,550,252,[['1925',6.05]],'color:#fff',600)}${W(285,810,84,[['бұл',7.95],['қала',8.15]],'color:#fff')}${W(285,885,84,[['Қазақстанның',8.47]],'color:#fff')}${W(283,965,114,[['астанасы',9.27]],'color:#fff',600)}</div>
<div class="l" data-p="2.2"><div class="big b" style="left:-60px;top:1580px;font-size:420px;filter:blur(13px)">АСТАНА</div></div>`,
(s,t)=>{const k=((t-5.7)/2.6)%1,P=[[195,385],[885,385],[885,1255],[195,1255],[195,385]],j=Math.floor(k*4),f=io(k*4-j);s.q('.sq').setAttribute('x',L(P[j][0],P[j+1][0],f)-39);s.q('.sq').setAttribute('y',L(P[j][1],P[j+1][1],f)-39);s.q('.b').style.transform=`translateX(${-(t-5.7)*55}px)`});
// 3 Korkyt
sc('k',[0,170,1.0, 0,-60,1.1],`<div class="l" data-p=".5"><svg><circle class="c" cx="560" cy="980" r="330" fill="${RED}"/><path d="M60 330V120H330M1020 1500V1780H760" fill="none" stroke="#fff" stroke-width="3"/>${cross(960,170,22,'#fff')}</svg></div>
<div class="l" data-p="1.1">${img('kauz',130,640,820)}</div>
<div class="l" data-p="1.2"><svg><g class="str"></g></svg>${M(80,1790,'Фото: қобызшы, 1865–1872 жж.\nТүркістан альбомы')}</div>
<div class="l" data-p="1.5">${W(110,240,80,[['аңыз',11.3],['бойынша',11.62]],'color:#bbb')}${W(110,325,150,[['Қорқыт',12.14],['ата',12.5]],'',600)}${W(110,1420,96,[['ажал',13.86],['да',14.26]],'')}${W(110,1505,140,[['жақындай',14.42]],'',600)}${W(110,1625,96,[['алмаған',14.82]],'')}</div>`,
(s,t)=>{const u=t-10.9;let h='';for(let i=0;i<5;i++){let p='';const A=(26-i*3)*Math.exp(-Math.pow((u-2.2)/1.3,2));for(let x=-60;x<=1140;x+=15){p+=(x<-50?'M':'L')+x+' '+(560+i*17+Math.sin((x+60)/1200*Math.PI*(3+i))*A*Math.cos(t*(22+i*5))).toFixed(1)}h+=`<path d="${p}" fill="none" stroke="#fff" stroke-width="1.6" opacity=".55"/>`}s.q('.str').innerHTML=h;s.q('.c').setAttribute('r',330*(1+.03*Math.sin(t*2.6)))});
// 4 rice
sc('g',[150,60,1.05, -30,-60,1.13],`<div class="l" data-p=".45"><svg><circle cx="560" cy="780" r="370" fill="${RED}"/><g class="r">${ring(560,780,440,70,4,'#0b0b0c')}</g><path d="M60 1650H1020" stroke="#0b0b0c" stroke-width="2"/></svg>${M(80,200,'<b style="font-size:46px;letter-spacing:-.03em;line-height:1">КҮРІШ\nӨЛКЕСІ</b>')}${M(840,200,'ORYZA\nSATIVA')}</div>
<div class="l" data-p="1.15"><img class="a r4" src="img/rice.png" style="left:335px;top:475px;width:205px"><img class="a r5" src="img/rice.png" style="left:525px;top:493px;width:200px"><img class="a r1" src="img/rice.png" style="left:360px;top:345px;width:240px"><img class="a r3" src="img/rice.png" style="left:480px;top:364px;width:235px"><img class="a r2" src="img/rice.png" style="left:415px;top:215px;width:275px"></div>
<div class="l" data-p="1.5">${W(150,1285,92,[['шөлдің',16.66],['ортасында',17.1]],'')}${W(144,1368,230,[['күріш',17.66]],'',600)}${W(470,1560,110,[['өседі',17.98]],'')}</div>`,
(s,t)=>{s.q('.r').setAttribute('transform',`rotate(${-t*8} 560 780)`);[['.r1',-13,.3],['.r2',1,0],['.r3',15,.7],['.r4',-27,1],['.r5',29,1.4]].forEach(([c,a,p])=>{const e=s.q(c);e.style.transformOrigin='50% 100%';e.style.transform=`rotate(${a*out((t-15.9)/1.2)+Math.sin(t*1.5+p)*1.6}deg)`})});
// 5 space
sc('k',[0,-120,1.0, 0,90,1.1],`<div class="l" data-p=".4"><div class="big b" style="left:-40px;top:760px;font-size:470px;color:#343434;line-height:.8">ҒАРЫШ<br>ҒАРЫШ</div></div>
<div class="l" data-p=".7">${img('earth',-330,1180,1240)}</div>
<div class="l" data-p="1.2">${img('rocket',775,560,225)}<svg><circle class="d" r="17" fill="${RED}"/><path d="M700 130H1010" stroke="#fff" stroke-width="3"/><circle cx="960" cy="200" r="34" fill="#fff" opacity=".55"/><circle cx="960" cy="232" r="34" fill="#fff" opacity=".8"/></svg>${M(80,120,'БАЙҚОҢЫР\nҚызылорда облысы')}${M(80,190,'12.04.1961')}${M(80,1790,'Фото: «Союз ТМА-9», 2006')}</div>
<div class="l" data-p="1.5">${W(80,330,90,[['адамзат',19.48],['ғарышқа',20.04]],'')}${W(74,415,190,[['алғаш',20.68],['рет',21.08]],'',600)}${W(80,620,90,[['осы',21.36],['өңірден',21.68]],'')}${W(80,705,130,[['ұшты',22.12]],'',600)}</div>`,
(s,t)=>{const u=t-19.1;s.q('.rocket').style.transform=`translate(${Math.sin(t*47)*1.5}px,${360-560*io(u/3.6)-1500*inn((t-22.1)/1)}px)`;s.q('.b').style.transform=`translateX(${-u*50}px)`;s.q('.earth').style.transform=`rotate(${u*3}deg)`;const a=-2.3+u*.62;s.q('.d').setAttribute('cx',290+Math.cos(a)*720);s.q('.d').setAttribute('cy',1800+Math.sin(a)*720)});
// 6 Aral
sc('g',[-120,0,1.04, 60,-20,1.12],`<div class="l" data-p=".45"><svg><circle cx="700" cy="760" r="300" fill="${RED}"/><path d="M60 150V1000M1020 900V1770" stroke="#0b0b0c" stroke-width="2"/></svg>${M(90,150,'АРАЛ ТЕҢІЗІ')}${M(90,185,'Көкарал бөгеті, 2005')}</div>
<div class="l" data-p="1">${img('ship',40,900,1010)}</div><div class="l" data-p="1.35">${img('man',430,1170,130)}</div>
<div class="l" data-p="1.2"><svg><path class="wa" fill="#0b0b0c"/><path class="wb" fill="none" stroke="${RED}" stroke-width="5"/></svg></div>
<div class="l" data-p="1.5">${W(100,320,120,[['Арал',23.46]],'')}${W(94,430,185,[['тартылды',23.82]],'',600)}${W(110,1390,84,[['бірақ',25.03],['Кіші',25.36],['Аралға',25.6]],'color:#fff')}${W(104,1470,180,[['су',26.04],['қайтып',26.24]],'color:#fff',600)}${W(110,1650,120,[['келеді',26.56]],'color:#fff')}</div>`,
(s,t)=>{const y=L(2050,1185,io((t-24.1)/1.15)),fl=cl((t-25)/.7),u=t-23.1;s.q('.man').style.transform=`translate(${-Math.max(0,u-.05)*430}px,${-Math.abs(Math.sin(u*7))*9}px)`;s.q('.ship').style.transform=`translateY(${(-18+Math.sin(t*2.1)*12)*fl}px) rotate(${Math.sin(t*1.7)*1.6*fl}deg)`;let p='';for(let x=-100;x<=1180;x+=20)p+=(x==-100?'M':'L')+x+' '+(y+Math.sin(x/95+t*2.4)*13+Math.sin(x/41-t*1.7)*5).toFixed(1);s.q('.wa').setAttribute('d',p+'V2300H-100Z');s.q('.wb').setAttribute('d',p)});
// 7 close
sc('k',[0,0,1.12, 0,0,1.0],`<div class="l" data-p=".5"><svg><defs><clipPath id="cp"><circle class="cc" cx="540" cy="860" r="430"/></clipPath></defs><circle class="c" cx="540" cy="860" r="430" fill="${RED}"/><image class="ak" href="img/station.jpg" x="-173" y="400" width="1472" height="1052" clip-path="url(#cp)"/><circle class="dk" cx="540" cy="860" r="430" fill="#000"/><g class="r">${ring(540,860,500,100,4,RED)}</g></svg></div>
<div class="l" data-p="1">${M(80,120,'44°51′ N')}${M(900,120,'65°30′ E')}</div>
<div class="l" data-p="1.4">${W(92,785,176,[['Қызылорда',28.02]],'',700)}${W(150,1420,84,[['үлкен',29.35],['жол',29.79]],'color:#bbb')}${W(150,1505,84,[['осы',30.27],['жерден',30.55]],'color:#bbb')}${W(144,1590,150,[['басталады',30.87]],'',600)}</div>`,
(s,t)=>{const k=io((t-28.9)/.9);op(s.q('.ak'),k);op(s.q('.dk'),k*.42);s.q('.c').setAttribute('r',430*out((t-27.6)/.8));s.q('.r').setAttribute('transform',`rotate(${t*6} 540 860)`)});
// 8 call to action
sc('k',[0,0,1.0, 0,0,1.05],`<div class="l" data-p="1">${W(130,640,84,[['осындай',32.64],['видео',33.09]],'color:#bbb')}${W(126,725,150,[['керек',33.36],['пе?',33.6]],'',600)}<div class="t h" style="left:130px;top:960px;font-size:128px;font-weight:600"></div><div class="a bt" style="left:130px;top:1160px;width:480px;height:150px;border-radius:75px;color:#fff;font-size:76px;font-weight:600;letter-spacing:-.05em;line-height:142px;text-align:center"></div><svg><g class="cu"><path d="M0 0V74L19 57L32 88L47 81L34 52L60 50Z" fill="#fff" stroke="#000" stroke-width="5" stroke-linejoin="round"/></g></svg>${M(130,1560,'Фото: Nikolai Bulykin (CC BY-SA 4.0), Jeevan Jose (CC BY-SA 4.0),\nStaecker, NASA / Apollo 17, NASA / Bill Ingalls,\nТүркістан альбомы (public domain). Wikimedia Commons, өңделген','font-size:19px;letter-spacing:0;color:#8d8d8d')}</div>`,
(s,t)=>{const h='@lifeofdake',n=Math.floor((t-33)/.08);s.q('.h').textContent=n<0?'':h.slice(0,n)+(n<=h.length||Math.floor(t*2)%2?'|':'');const b=s.q('.bt'),k=out((t-34.2)/.4),on=t>=34.95,q=on?Math.max(0,1-(t-34.95)/.25):0;op(b,k);b.style.background=on?'transparent':RED;b.style.border=on?'4px solid #fff':'4px solid '+RED;b.textContent=on?'жазылдың':'жазыл';b.style.transform=`scale(${1-q*.08})`;const c=out((t-34.3)/.6);s.q('.cu').setAttribute('transform',`translate(${L(1000,500,c)} ${L(1700,1240,c)}) scale(${1.2-q*.2})`);op(s.q('.cu'),t<34.2?0:1-cl((t-35.8)/.4))});
window.render=t=>{S.forEach(s=>{const on=t>=s.a&&t<s.b;s.d.style.display=on?'block':'none';if(!on)return;
const u=t-s.a,D=s.b-s.a,c=s.cam,last=s.b>=37.5,e=s.a?out(u/1.0):out(u/1.6),x=inn((u-D+.32)/.32)*(last?0:1);
// drift in, long slow push, accelerate out
const k=.72*e+.28*u/D,X=L(c[0],c[3],k),Y=L(c[1],c[4],k)-x*190,Z=L(c[2],c[5],k)*(1+x*.1);
s.w.style.transform=`scale(${Z})`;s.ls.forEach(l=>{l.style.transform=`translate(${X*l.dataset.p}px,${Y*l.dataset.p}px)`});
s.ts.forEach(w=>{const v=io((t-w.dataset.t+.05)/.32);w.style.opacity=v;w.style.transform=`translateY(${(1-out((t-w.dataset.t+.05)/.5))*26}px)`});
s.fn&&s.fn(s,t)})};
