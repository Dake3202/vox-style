// Real photos, large type, hard cuts. Times come from timing.json (timing.js is built from it).
const C=[...TIMING.cuts,TIMING.dur],S=[];
const cl=x=>Math.max(0,Math.min(1,x)),out=k=>1-Math.pow(1-cl(k),4);
// lines: [[word,time],...] per line; '*word' gets the yellow marker
const H=(y,z,lines)=>`<div class="h" style="top:${y}px;font-size:${z}px">${lines.map(l=>`<div>${l.map(([w,t])=>`<span data-t="${t}">${w[0]=='*'?`<b>${w.slice(1)}</b>`:w}</span>`).join('')}</div>`).join('')}</div>`;
const P=(n,pos='50% 50%',c='')=>`<div class="p ${c}"><img src="img/${n}.jpg" style="object-position:${pos}"></div>`;
const N='<div class="n">Көрнекі фото</div>';
function sc(html,cls='',fn){const i=S.length,d=document.createElement('div');d.className='s '+cls;d.innerHTML=html;document.body.appendChild(d);
S.push({d,fn,a:C[i],b:C[i+1],im:[...d.querySelectorAll('.p img')],ts:[...d.querySelectorAll('[data-t]')],q:c=>d.querySelector(c)})}
const photo=(n,pos,z,lines,y=110)=>sc(P(n,pos)+H(y,z,lines)+N);
photo('old_kitchen','45% 50%',215,[[['Үйіңіз',-1]],[['*ескірді',.72],['ме?',1.1]]],80);
photo('old_wall','50% 60%',215,[[['Қабырға',1.7]],[['*түсіп',2.1]]],80);
photo('old_floor','50% 50%',215,[[['еден',2.72],['*сықырлап',3.05]],[['тұр ма?',3.5]]],80);
sc(H(760,186,[[['Уайымдамаңыз!',4.42]]]),'y');
photo('old_kitchen','45% 50%',215,[[['Ескі',5.66]],[['пәтерді',6.05]]],80);
sc(P('old_kitchen','45% 50%')+P('new_kitchen','70% 50%','nw')+H(80,215,[[['*жап-жаңа',6.75]],[['үйге',7.25]]])+N,'',(s,t)=>{s.q('.nw').style.clipPath=`inset(0 ${100*(1-out((t-6.8)/.9))}% 0 0)`});
photo('wall','75% 50%',330,[[['Қабырға',8.85]]],130);
photo('floor','50% 100%',330,[[['Еден',9.6]]],130);
photo('ceiling','55% 0%',330,[[['Төбе',10.35]]],130);
photo('light','40% 50%',330,[[['Жарық',10.9]]],130);
sc(H(80,215,[[['Бәрін',11.6],['*өзіміз',12.1]],[['жасаймыз',12.5]]])+[['wall','Қабырға','75%'],['floor','Еден','50%'],['ceiling','Төбе','55%'],['light','Жарық','40%']].map(([n,t,x],i)=>`<div class="g" style="left:${i%2*546}px;top:${640+(i>>1)*646}px"><img src="img/${n}.jpg" style="object-position:${x} 50%"><i>${t}</i></div>`).join('')+N);
photo('final','50% 70%',215,[[['Сізге де',13.55],['*осылай',14.05]],[['жасау керек пе?',14.35]]],80);
sc(H(300,215,[[['Маған',15.3]]])+H(545,330,[[['Ремонт',16]]])+`<div class="box"><span class="ty"></span><u></u><em><svg width="60" height="60" viewBox="0 0 24 24" fill="none" stroke="#ffc51b" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 20V4M5 11l7-7 7 7"/></svg></em></div>`
+H(1180,130,[[['деп директке жазыңыз',16.45]]])+`<div style="position:absolute;left:72px;top:1440px;width:936px;font:500 19px/1.45 Int">Көрнекі фотолар: K. Benfante, D. Crowley, M. Hutchinson, G. Newcomb, W. Burns, T. Suna, the_robio, T. Byrne, K. Marsh / Flickr, CC BY 2.0, қиылған</div>`,'y',
(s,t)=>{s.q('.ty').textContent='Ремонт'.slice(0,Math.max(0,Math.floor((t-15.98)/.06)+1));s.q('u').style.opacity=t>16.4&&t%1>.5?0:1;const k=cl((t-16.9)/.35);s.q('em').style.transform=`scale(${1-.14*Math.sin(k*Math.PI)})`});
// Shrink each headline to the 936px text width; headlines above a photo sit on it, the others keep their top
let fitted=0;const fit=()=>{fitted=1;for(const s of S){s.d.style.display='block';for(const h of s.d.querySelectorAll('.h')){const w=h.offsetWidth+0,z=parseFloat(h.style.fontSize);if(w>936)h.style.fontSize=z*936/w+'px';if(!s.d.classList.contains('y'))h.style.top=600-h.offsetHeight+'px'}}};
window.render=t=>{fitted||fit();for(const s of S){const on=t>=s.a&&t<s.b;s.d.style.display=on?'block':'none';if(!on)continue;
s.im.forEach(i=>i.style.transform=`scale(${1+.02*(t-s.a)})`);
s.ts.forEach(e=>{const k=out((t-e.dataset.t+.03)/.28);e.style.transform=`translateY(${(1-k)*110}%)`});s.fn&&s.fn(s,t)}};
