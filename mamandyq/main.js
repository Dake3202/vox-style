import * as T from 'three';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {doll,suitcase,scenery,mat,mesh,box,canvas} from './doll.js';
import {FOLLOW,FAMILY,SET,HOPE,THANKS,JOBS,LEN,OUT,W0,W1} from './data.js';
const W=1080,H=1920,S=+(new URLSearchParams(location.search).get('ss')||1);
const r=new T.WebGLRenderer({canvas:document.getElementById('c'),antialias:true,preserveDrawingBuffer:true});
r.setPixelRatio(S);r.setSize(W,H,false);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.NeutralToneMapping;r.autoClear=false;
const env=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;
const cam=new T.PerspectiveCamera(25.1,W/H,1,60);cam.position.set(0,1.93,15);
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),sm=(t,a,b)=>{t=cl((t-a)/(b-a));return t*t*(3-2*t)},mix=(a,b,k)=>a+(b-a)*k;
const back=(t,a,b)=>{t=cl((t-a)/(b-a))-1;return 1+2.7*t*t*t+1.7*t*t};
const pulse=(t,a,b,e=.35)=>sm(t,a,a+e)*(1-sm(t,b-e,b));
const blob=canvas(256,256,c=>{const q=c.createRadialGradient(128,128,0,128,128,128);q.addColorStop(0,'rgba(0,0,0,.6)');q.addColorStop(.5,'rgba(0,0,0,.28)');q.addColorStop(1,'rgba(0,0,0,0)');c.fillStyle=q;c.fillRect(0,0,256,256)});
function shade(p,w,d){const m=new T.Mesh(new T.PlaneGeometry(w,d),new T.MeshBasicMaterial({map:blob,transparent:true,depthWrite:false}));m.rotation.x=-Math.PI/2;m.position.y=.006;p.add(m);return m}
function room(warm){const s=new T.Scene();s.environment=env;s.environmentIntensity=warm?.45:.5;
  const wall=canvas(16,512,(c,w,h)=>{const q=c.createLinearGradient(0,0,0,h);(warm?['#ffd9ae','#fbc897','#f0b183']:['#434a52','#515a63','#444b53']).forEach((k,i)=>q.addColorStop(i/2,k));c.fillStyle=q;c.fillRect(0,0,w,h)});
  const a=mesh(new T.PlaneGeometry(16,12),new T.MeshStandardMaterial({map:wall,roughness:1}),0,4,-3.9,s);a.castShadow=false;
  const f=mesh(new T.PlaneGeometry(16,20),new T.MeshStandardMaterial({color:warm?'#eab58d':'#5a636c',roughness:.75}),0,0,4,s);f.rotation.x=-Math.PI/2;f.castShadow=false;
  // three offset key lights read as one soft light
  for(let i=0;i<3;i++){const l=new T.DirectionalLight(warm?'#ffe2b8':'#dde6f0',(warm?2.6:2.5)/3);const o=[[0,0],[1.1,.6],[-.6,1.1]][i];l.position.set((warm?5:-4)+o[0],9+o[1],8.5);l.target.position.set(0,1.4,0);s.add(l,l.target);l.castShadow=true;l.shadow.mapSize.set(1024,1024);l.shadow.radius=5;l.shadow.bias=-.0006;l.shadow.normalBias=.03;Object.assign(l.shadow.camera,{left:-4.5,right:4.5,top:6,bottom:-8,near:1,far:24})}
  const rim=new T.DirectionalLight(warm?'#ffb469':'#7fa6d6',warm?.9:1.1);rim.position.set(warm?-5:5,5,-3);s.add(rim);
  return s}
function divider(s){const d=box(.075,14,6.2,mat('#aab4be',{roughness:.3,metalness:.3}),0,4,-.85,s,.02);d.castShadow=false;d.receiveShadow=false;return d}
const L=room(0),Rr=room(1);divider(L);divider(Rr);
const sets=JOBS.map(j=>{const o={j,a:doll(j.id,0),b:doll(j.id,1),c:suitcase(j),s:scenery(j.id)};o.a.scale.setScalar(.89);o.b.scale.setScalar(.89);L.add(o.a,o.c);Rr.add(o.b,o.s);o.sa=shade(o.a,2.1,1.3);o.sb=shade(o.b,2.1,1.3);o.sc=shade(o.c,1.9,1.1);return o});
// closing line-up
const E=room(1),line=SET>1?[]:JOBS.map((j,i)=>{const d=doll(j.id,1);const p=[[-1.18,.55],[-.62,-1.0],[0,.75],[.66,-1.0],[1.2,.55]][i];d.position.set(p[0],i%2?1.0:0,p[1]);d.scale.setScalar(.63);d.ph=i*.9;E.add(d);shade(d,2,1.3);return d});
box(3.6,1,1.3,mat('#f3c39c'),0,.5,-1.05,E,.06);

function pose(d,t,q){ // q: x,turn,walk,happy,wipe,wave,hop
  const w=q.walk,ph=t*10.5,happy=q.happy,br=Math.sin(t*(happy>.5?3:2.1));
  d.position.x=q.x;d.position.y=(q.y||0)+Math.abs(Math.sin(ph))*.07*w+q.hop;d.rotation.y=q.turn;d.rotation.z=Math.sin(ph)*.045*w+Math.sin(t*1.6)*.02*happy*(1-w);
  d.b.scale.set(1-.006*br,1+.008*br-q.sq,1-.006*br);
  d.legs[0].rotation.x=Math.sin(ph)*.6*w;d.legs[1].rotation.x=-Math.sin(ph)*.6*w;
  const hk=d.held?d.hk:-1,act=hk==1?0:1;
  d.arms.forEach((a,i)=>{const s=a.s,sw=(i?1:-1)*Math.sin(ph)*.6*w,rest=mix(.17,.24,happy);
    let z=rest,x=sw,ez=-.1,ex=-.22-.3*w;
    if(i==act){z=mix(z,.55,q.wave);ez=mix(ez,2.35+.25*Math.sin(t*9),q.wave);ex*=1-q.wave;z=mix(z,.6,q.wipe);ez=mix(ez,2.75+.1*Math.sin(t*7),q.wipe);x=mix(x,-.65,q.wipe);const c=q.chest||0;z=mix(z,.28,c);ez=mix(ez,-1.75,c);ex=mix(ex,-.5,c);x=mix(x,-.55,c)}
    else if(i==hk){z=.22;x=sw*.3-.25;ex=-1.15}
    a.rotation.set(x,0,s*z);a.e.rotation.set(ex,0,s*ez)});
  if(d.held){const a=d.arms[hk];d.held.quaternion.copy(a.quaternion).multiply(a.e.quaternion).multiply(a.h.quaternion).invert().multiply(new T.Quaternion().setFromEuler(new T.Euler(.28,0,hk?-.06:.12)))}
  d.neck.rotation.set(mix(.17,-.04,happy)-.2*(q.up||0)+.02*br,(q.look||0)+.22*(q.up||0),Math.sin(t*1.3)*.03+.05*Math.sin(t*4)*q.wave);
  const bl=Math.max(...[1.1,2.9,4.6,7.3,9.0,11.4,13.6].map(b=>cl(1-Math.abs(t-b)/.1)));
  d.head.lids.forEach(l=>l.rotation.x=mix(mix(.02,-.72,happy),1.25,bl));
  d.head.hi.forEach(e=>e.visible=happy>.35);
  d.head.brows.forEach(b=>{b.position.y=mix(.185,.235,happy);b.rotation.z=Math.PI/2+b.s*mix(-.2,-.06,happy)});
  d.head.mouth(mix(-.75,1.25,happy));
  if(d.heart){const k=q.heart,p=1+.09*Math.sin(t*6);d.heart.scale.setScalar(Math.max(.001,k*p));d.heart.material.emissiveIntensity=.55*cl(k)+.25*Math.sin(t*6)*cl(k);d.glow.scale.setScalar(Math.max(.001,1.0*k*p))}}

const $=i=>document.getElementById(i);
const fit=(el,s)=>{if(el.dataset.t!==s){el.dataset.t=s;el.innerHTML=s.replace(/\n/g,'<br>')}};
function cap(el,k,dy=26){el.style.opacity=k;el.style.transform=`translateY(${(1-k)*dy}px)`}
window.render=T0=>{const i=Math.floor(T0/LEN),end=i>=JOBS.length;r.setScissorTest(true);
  const ps=S;
  if(!end){const t=T0-i*LEN,o=sets[i];sets.forEach((q,k)=>{q.a.visible=q.b.visible=q.c.visible=q.s.visible=k==i});
    const wk=sm(t,W0,W0+.25)*(1-sm(t,W1-.25,W1)),k=cl((t-W0)/(W1-W0)),x=mix(-.93,.93,k*k*(3-2*k)*.35+k*.65);
    const turn=1.2*(sm(t,W0-.35,W0+.1)-sm(t,W1-.1,W1+.35)),h1=t-(t>THANKS?THANKS+.1:W1+HOPE),hop=h1>0&&h1<.9?Math.abs(Math.sin(h1/.45*Math.PI))*.2:0,sq=t>W1&&t<W1+.45?.05*Math.sin((t-W1)/.45*Math.PI):0;
    const q={x,turn,walk:wk,hop,sq,heart:back(t,W1+.45,W1+.95)*(t>W1+.45),wave:0,wipe:0};
    pose(o.a,t,{...q,happy:.0,wipe:pulse(t,SET>1?2.3:1.5,SET>1?4.4:3.3,.45),look:-.35*pulse(t,W0-.8,W0,.25)});
    pose(o.b,t,{...q,happy:.55*sm(t,W1-.2,W1+.4)+.45*sm(t,W1+HOPE-.25,W1+HOPE+.15),chest:pulse(t,W1+.4,W1+HOPE-.05,.4),up:pulse(t,W1+.4,W1+HOPE+.05,.5),wave:pulse(t,W1+HOPE+.05,LEN+.5,.35)});
    if(o.b.held){const h=o.b.held;h.userData.s??=h.scale.x;h.scale.setScalar(h.userData.s*Math.max(.001,sm(x,-.45,.05)))}
    // the suitcase waits behind the doll, then hops forward and receives the hat
    const c=back(t,W0+.75,W0+1.35),cj=sm(t,W0+.75,W0+1.35);o.c.position.set(mix(-1.2,-.95,cj),Math.sin(cj*Math.PI)*.35,mix(-1.5,.1,cj));o.c.scale.setScalar(mix(.95,1.12,c*(t>W0+.75)));o.c.rotation.y=mix(.12,.0,cj);
    const dr=t-(W0+1.5);o.c.top.visible=dr>0;const fall=cl(dr/.38);o.c.top.position.y=1.42-(o.j.id=='teacher'?.18:o.j.id=='driver'?.1:.12)+ (dr<.38?(1-fall*fall)*2.6:Math.abs(Math.sin((dr-.38)*9))*.12*Math.exp(-(dr-.38)*6));
    o.c.tag.rotation.z=Math.sin(t*2.4)*.05+Math.sin((t-W0-1.3)*11)*.35*(t>W0+1.3)*Math.exp(-(t-W0-1.3)*2.2);
    if(o.s.kid)pose(o.s.kid,t+.7,{x:1.52,turn:-.55+.35*sm(t,W1,W1+.6),walk:0,hop:Math.abs(Math.sin(t*4.5))*.13*sm(t,W0+.4,W1),sq:0,heart:0,happy:mix(.35,1,sm(t,W0,W0+.5)),wave:sm(t,W0+.2,W0+.7),wipe:0});
    if(o.s.ball)o.s.ball.position.y=.3+Math.abs(Math.sin(t*3))*.25*sm(t,W1,W1+.5);
    const pu=.985+.02*t/LEN;cam.zoom=pu;cam.updateProjectionMatrix();
    r.setScissor(0,0,W/2,H);r.clear();r.render(L,cam);r.setScissor(W/2,0,W/2,H);r.clear();r.render(Rr,cam);
    $('n26').style.display=$('n27').style.display='';$('dark').style.opacity=.38*(1-sm(t,W0+.4,W0+1.5));$('dim').style.opacity=.14*sm(t,W1,W1+.8);
    fit($('job'),o.j.a[0]);fit($('sub'),t<W0+.4?o.j.a[1]:t<THANKS?o.j.b:'Еңбегіңізге\nрақмет!');
    cap($('job'),sm(t,.15,.5)*(1-sm(t,LEN-.25,LEN)));cap($('sub'),t<W0+.4?sm(t,.75,1.15)*(1-sm(t,W0+.05,W0+.35)):sm(t,W1,W1+.4)*(1-pulse(t,THANKS-.3,THANKS+.3,.3))*(1-sm(t,LEN-.25,LEN)));
    cap($('new'),sm(t,W1+HOPE-.05,W1+HOPE+.35)*(1-sm(t,LEN-.25,LEN)));$('ray').style.opacity=.75*sm(t,W1,W1+1.6)+.15*sm(t,0,2);$('cta').style.opacity=0;$('fl').style.opacity=Math.max(1-sm(t,0,.28),sm(t,LEN-.2,LEN))*(t<1&&(i==0||SET>1)?0:1)*.95;
  }else{const t=T0-JOBS.length*LEN;cam.zoom=.97+.012*t;cam.updateProjectionMatrix();
    line.forEach((d,k)=>{const y=k%2?1:0,h=Math.max(0,Math.sin((t-.3-k*.16)*5.2))*(t>.3+k*.16&&t<.3+k*.16+.6);pose(d,t+d.ph,{x:d.position.x,y,turn:-d.position.x*.12,walk:0,hop:h*.2,sq:0,heart:1,happy:1,wave:pulse(t,1+k*.12,OUT+1,.4),wipe:0})});
    r.setScissor(0,0,W,H);r.clear();r.render(E,cam);
    for(const e of['n26','n27'])$(e).style.display='none';for(const e of['dark','dim','job','sub','new','ray'])$(e).style.opacity=0;
    cap($('cta'),sm(t,.25,.7));$('fl').style.opacity=Math.max(1-sm(t,0,.28),0)*.95;}
};
// set 3: a young couple and their boy walk through the divider and come out as grey-haired parents with a grown son
if(SET==3){const spec=[['dad',-.45,.1,.57,.55],['mom',.45,.1,.54,.52],['son',0,.75,.36,.84]],F=spec.map(([id,x,z,s0,s1])=>{const a=doll(id,0),b=doll(id,1);a.scale.setScalar(s0);b.scale.setScalar(s1);L.add(a);Rr.add(b);shade(a,2.1,1.3);shade(b,2.1,1.3);return{id,x,z,a,b}});
  const c=suitcase(FAMILY),tree=scenery('family'),sap=scenery('sapling');L.add(c,sap);Rr.add(tree);shade(c,1.9,1.1);sap.position.set(-1.0,0,-2.4);sap.scale.setScalar(2.5);
  $('n26').textContent='Кеше';$('n27').textContent='Бүгін';$('new').innerHTML=FAMILY.end;
  window.render=t=>{r.setScissorTest(true);const e=W1+.15,wk=sm(t,W0,W0+.25)*(1-sm(t,e-.25,e)),k=cl((t-W0)/(e-W0)),gx=mix(-.95,.95,k*k*(3-2*k)*.35+k*.65),turn=1.2*(sm(t,W0-.35,W0+.1)-sm(t,e-.1,e+.35));
    const joy=sm(t,W1+HOPE-.25,W1+HOPE+.15),h0=t>THANKS?THANKS+.1:W1+HOPE;
    F.forEach((f,i)=>{const kid=f.id=='son',tt=t+i*.37,h=t-h0-i*.1,hop=h>0&&h<.9?Math.abs(Math.sin(h/.45*Math.PI))*.14:0,x=gx+f.x,face=kid?0:-f.x*.45;
      const q={x,walk:wk,sq:0,heart:back(t,W1+.5+i*.15,W1+1+i*.15)*(t>W1+.5+i*.15)};
      pose(f.a,tt,{...q,turn:turn+face*(1-sm(t,W0-.35,W0+.1)),hop:kid?Math.abs(Math.sin(t*5))*.16*pulse(t,.4,W0-.4,.4):0,happy:kid?1:.22,wave:kid?pulse(t,1.2,4.2,.4):0,wipe:i==0?pulse(t,2.4,4.4,.45):0,look:kid?0:.5*(i?-1:1)*pulse(t,.8,5.2,.5)});
      pose(f.b,tt,{...q,turn:turn+face*sm(t,e,e+.4),hop,happy:.6*sm(t,W1-.2,W1+.4)+.4*joy,wave:i==1?pulse(t,THANKS+.2,LEN+.5,.4):0,look:kid?.35*Math.sin((t-W1)*1.1)*sm(t,W1+.6,W1+1.2)*(1-joy):(i?-.35:.35)*pulse(t,W1+.6,W1+HOPE,.4),wipe:0});
      f.a.position.z=f.z;f.b.position.z=kid?mix(0,-.45,sm(t,W1-.4,W1+.5)):.35;
      if(kid)f.b.arms.forEach(a=>{const u=sm(t,W1+.3,W1+1);a.rotation.z=mix(a.rotation.z,a.s*.62,u);a.rotation.x=mix(a.rotation.x,-.55,u);a.e.rotation.z=mix(a.e.rotation.z,-a.s*.15,u)})});
    const cj=sm(t,W0+.95,W0+1.6),cb=t>W0+.95?back(t,W0+.95,W0+1.6):0;c.position.set(mix(-1.45,-.95,cj),Math.sin(cj*Math.PI)*.35,mix(-2.0,.1,cj));c.scale.setScalar(mix(.62,1.12,cb));
    const dr=t-(W0+1.65);c.top.visible=dr>0;const fall=cl(dr/.38);c.top.position.y=1.24+(dr<.38?(1-fall*fall)*2.6:Math.abs(Math.sin((dr-.38)*9))*.12*Math.exp(-(dr-.38)*6));
    c.tag.rotation.z=Math.sin(t*2.4)*.05+Math.sin((t-W0-1.5)*11)*.35*(t>W0+1.5)*Math.exp(-(t-W0-1.5)*2.2);
    cam.zoom=1+.02*t/LEN;cam.updateProjectionMatrix();r.setScissor(0,0,W/2,H);r.clear();r.render(L,cam);r.setScissor(W/2,0,W/2,H);r.clear();r.render(Rr,cam);
    $('dark').style.opacity=.38*(1-sm(t,W0+.4,W0+1.5));$('dim').style.opacity=.14*sm(t,W1,W1+.8);$('ray').style.opacity=.75*sm(t,W1,W1+1.6)+.15;$('cta').style.opacity=$('fl').style.opacity=0;
    fit($('job'),FAMILY.a[0]);fit($('sub'),t<W0+.4?FAMILY.a[1]:t<THANKS?FAMILY.b:FAMILY.thanks);const out=1-sm(t,LEN-.25,LEN);
    cap($('job'),sm(t,.15,.5)*out);cap($('sub'),t<W0+.4?sm(t,.75,1.15)*(1-sm(t,W0+.05,W0+.35)):sm(t,W1,W1+.4)*(1-pulse(t,THANKS-.3,THANKS+.3,.3))*out);cap($('new'),sm(t,THANKS+.2,THANKS+.6)*(1-sm(t,FOLLOW-.25,FOLLOW)));
    const fb=$('follow'),p=t>FOLLOW?back(t,FOLLOW,FOLLOW+.4):0,tap=pulse(t,FOLLOW+.75,FOLLOW+1.05,.13);fb.style.opacity=(t>FOLLOW?1:0)*out;fb.style.transform=`translateX(-50%) scale(${p*(1+.025*Math.sin(t*7))-.08*tap})`}}
window.ready=true;
