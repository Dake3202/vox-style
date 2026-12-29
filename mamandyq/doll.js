// Toy characters, hats, props. y=0 is the floor, the doll faces +z and is about 3.4 units tall.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
let seed=7; const R=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
export const reseed=s=>{seed=s};
export const mat=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.6,...o});
const cloth=(c,o={})=>mat(c,{roughness:.85,sheen:.5,sheenRoughness:.6,sheenColor:new T.Color(c).lerp(new T.Color('#fff'),.4),bumpMap:weave(),bumpScale:.6,...o});
export const mesh=(g,m,x=0,y=0,z=0,p)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p&&p.add(o);return o};
const sph=(r,m,x,y,z,p,s=[1,1,1])=>{const o=mesh(new T.SphereGeometry(r,40,28),m,x,y,z,p);o.scale.set(...s);return o};
export const box=(w,h,d,m,x,y,z,p,r=.04)=>mesh(new RoundedBoxGeometry(w,h,d,4,Math.min(r,w/2.1,h/2.1,d/2.1)),m,x,y,z,p);
const cyl=(a,b,h,m,x,y,z,p,n=40)=>mesh(new T.CylinderGeometry(a,b,h,n),m,x,y,z,p);
const lathe=(pts,m,p,n=64)=>mesh(new T.LatheGeometry(new T.SplineCurve(pts.map(a=>new T.Vector2(...a))).getPoints(48),n),m,0,0,0,p);
const tube=(pts,r,m,p,n=40)=>mesh(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(a=>new T.Vector3(...a))),n,r,14),m,0,0,0,p);
export function canvas(w,h,f){const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'),w,h);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
let _w;function weave(){if(_w)return _w;_w=canvas(128,128,(g)=>{const d=g.createImageData(128,128);for(let i=0;i<16384;i++){const x=i%128,y=i>>7;const v=128+50*Math.sin((x+y)*Math.PI/4)+R()*50;d.data.set([v,v,v,255],i*4)}g.putImageData(d,0,0)});_w.colorSpace=T.NoColorSpace;_w.wrapS=_w.wrapT=T.RepeatWrapping;_w.repeat.set(10,10);return _w}
export function heartShape(s=1){const h=new T.Shape();h.moveTo(0,-.5*s);h.bezierCurveTo(-.15*s,-.3*s,-.55*s,-.05*s,-.5*s,.22*s);h.bezierCurveTo(-.45*s,.52*s,-.1*s,.5*s,0,.25*s);h.bezierCurveTo(.1*s,.5*s,.45*s,.52*s,.5*s,.22*s);h.bezierCurveTo(.55*s,-.05*s,.15*s,-.3*s,0,-.5*s);return h}
export const extr=(s,d,m,p,x=0,y=0,z=0,b=.02)=>{const g=new T.ExtrudeGeometry(s,{depth:d,bevelSize:b,bevelThickness:b,bevelSegments:5,curveSegments:20});g.translate(0,0,-d/2);return mesh(g,m,x,y,z,p)};
export function star(r){const s=new T.Shape();for(let i=0;i<10;i++){const a=Math.PI/2+i*Math.PI/5,q=i%2?r*.45:r;s[i?'lineTo':'moveTo'](Math.cos(a)*q,Math.sin(a)*q)}s.closePath();return s}

/* ---------- front-projected clothing textures ---------- */
const PX=700,X=x=>(x+.75)*PX,Y=y=>(2.35-y)*PX;
function paint(base,f){const t=canvas(1.5*PX,1.8*PX,(g,w,h)=>{g.fillStyle=base;g.fillRect(0,0,w,h);g.lineJoin=g.lineCap='round';f&&f(g)});return t}
const poly=(g,c,p,st)=>{g.beginPath();p.forEach((a,i)=>g[i?'lineTo':'moveTo'](X(a[0]),Y(a[1])));g.closePath();g.fillStyle=c;g.fill();if(st){g.strokeStyle=st;g.lineWidth=5;g.stroke()}};
const line=(g,c,w,p,d=[])=>{g.beginPath();p.forEach((a,i)=>g[i?'lineTo':'moveTo'](X(a[0]),Y(a[1])));g.strokeStyle=c;g.lineWidth=w;g.setLineDash(d);g.stroke();g.setLineDash([])};
const dot=(g,c,x,y,r)=>{g.beginPath();g.arc(X(x),Y(y),r*PX,0,7);g.fillStyle=c;g.fill()};
const rect=(g,c,x,y,w,h,st)=>poly(g,c,[[x-w/2,y+h/2],[x+w/2,y+h/2],[x+w/2,y-h/2],[x-w/2,y-h/2]],st);
const DK='rgba(0,0,0,.45)';
function jacket(g,{lapel,shirt='#f4f4f2',tie,open=1.45}){
  poly(g,shirt,[[-.26,2.3],[.26,2.3],[0,open]]);
  if(tie){poly(g,tie,[[-.055,2.12],[.055,2.12],[.04,2.02],[.08,open+.06],[0,open-.05],[-.08,open+.06],[-.04,2.02]])}
  for(const s of[-1,1])poly(g,lapel,[[s*.2,2.3],[s*.36,2.12],[s*.33,1.96],[s*.4,1.92],[0,open-.02],[s*.02,open+.05]],DK);
  line(g,DK,5,[[0,open],[0,.6]]);
}
const pocket=(g,x,y,c)=>{rect(g,c,x,y,.24,.09,DK)};

/* ---------- head ---------- */
const HR=[.66,.58,.57];
const hairy=(x,y,z)=>{const f=T.MathUtils.smoothstep(z,-.1,.45);const side=T.MathUtils.lerp(-.38,.02,T.MathUtils.smoothstep(z,-.7,.1));return y>T.MathUtils.lerp(side,.47+.05*Math.sin(x*3),f)};
function hairInst(pts,color,grey,len,rad,p){
  const g=new T.ConeGeometry(rad,len,5,1);g.translate(0,len*.35,0);
  const m=new T.InstancedMesh(g,mat('#ffffff',{roughness:.55}),pts.length);const o=new T.Object3D(),c=new T.Color(),v=new T.Vector3();
  pts.forEach((q,i)=>{o.position.set(...q.p);v.set(...q.n).add(new T.Vector3((R()-.5)*.9,(R()-.5)*.9,(R()-.5)*.9)).normalize();o.quaternion.setFromUnitVectors(T.Object3D.DEFAULT_UP,v);o.scale.setScalar(.7+R()*.6);o.updateMatrix();m.setMatrixAt(i,o.matrix);
    c.set(color).offsetHSL(0,0,(R()-.3)*.05);if(R()<grey*(1.3-q.p[1]))c.set('#a9a7a4');m.setColorAt(i,c)});
  m.castShadow=m.receiveShadow=true;p.add(m)}
function head(o){
  const h=new T.Group(),skin=mat('#ffffff',{vertexColors:true,roughness:.5,sheen:.35,sheenColor:new T.Color('#ff9a70'),sheenRoughness:.5});
  const g=new T.SphereGeometry(1,96,72);g.scale(...HR);
  const P=g.attributes.position,col=[],c=new T.Color(),pk=new T.Color(o.blush||'#e8694a');
  for(let i=0;i<P.count;i++){const x=P.getX(i),y=P.getY(i),z=P.getZ(i);if(y<0)P.setX(i,x*(1+.05*Math.sin(-y/.58*Math.PI)));
    const d=Math.hypot(Math.abs(x)-.4,(y+.16)*1.2);c.set(o.skin);if(z>0)c.lerp(pk,.55*Math.exp(-d*d/.018));if(o.soot&&z>0){const e=(a,b,r)=>Math.exp(-((x-a)**2+(y-b)**2)/r);c.lerp(new T.Color('#2a211c'),Math.min(.7,(.32*o.soot)*(e(-.42,-.2,.012)+e(.3,-.28,.01)+e(.36,.2,.008)+e(-.12,.3,.01)+e(.5,-.05,.006))))}col.push(c.r,c.g,c.b)}
  g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.computeVertexNormals();mesh(g,skin,0,0,0,h);
  const sk=mat(o.skin,{roughness:.5});
  for(const s of[-1,1]){sph(.13,sk,s*.67,-.03,-.02,h,[.55,1,.75]);sph(.075,mat(new T.Color(o.skin).multiplyScalar(.8)),s*.72,-.03,.03,h,[.4,1,.7])}
  sph(.075,sk,0,-.02,.6,h,[.75,1.5,.8]);sph(.085,sk,0,-.11,.62,h,[1.15,.8,.8]);
  // hair
  const cap=o.hatY??9, pts=[];
  if(!o.bald){let n=0;while(n<(o.long?6500:7500)){const z=R()*2-1,a=R()*6.2832,q=Math.sqrt(1-z*z),d=[q*Math.cos(a),z,q*Math.sin(a)];if(!hairy(...d)){continue}n++;if(d[1]*HR[1]>cap+.03)continue;pts.push({p:[d[0]*HR[0]*1.035,d[1]*HR[1]*1.045,d[2]*HR[2]*1.035],n:d})}
    hairInst(pts,o.hair,o.grey||0,o.long?.05:.085,.012,h);
    const b=new T.SphereGeometry(1,90,64).toNonIndexed(),bp=b.attributes.position,k=[];
    for(let i=0;i<bp.count;i+=3){let s=[0,0,0];for(let j=0;j<3;j++){s[0]+=bp.getX(i+j)/3;s[1]+=bp.getY(i+j)/3;s[2]+=bp.getZ(i+j)/3}
      if(hairy(...s)&&s[1]*HR[1]<cap+.06)for(let j=0;j<3;j++)k.push(bp.getX(i+j)*HR[0]*1.04,bp.getY(i+j)*HR[1]*1.05,bp.getZ(i+j)*HR[2]*1.04)}
    const bg=new T.BufferGeometry();bg.setAttribute('position',new T.Float32BufferAttribute(k,3));bg.computeVertexNormals();mesh(bg,mat(o.hair,{side:T.DoubleSide}),0,0,0,h)}
  if(o.long){const fz=(cx,cy,cz,rx,ry,rz,n)=>{const q=[];sph(1,mat(o.hair),cx,cy,cz,h,[rx,ry,rz]);for(let i=0;i<n;i++){const z=R()*2-1,a=R()*6.2832,w=Math.sqrt(1-z*z),d=[w*Math.cos(a),z,w*Math.sin(a)];q.push({p:[cx+d[0]*rx,cy+d[1]*ry,cz+d[2]*rz],n:d})}hairInst(q,o.hair,o.grey||0,.05,.012,h)};
    if(o.tail){fz(.0,.1,-.68,.2,.22,.2,900);fz(.5,-.3,-.3,.17,.34,.15,900)}else fz(0,.68,-.12,.27,.23,.25,1500);for(const s of[-1,1])fz(s*.6,-.02,.08,.1,.32,.17,700)}
  // eyes, lids, brows
  const eye=mat('#0c0a0a',{roughness:.06,clearcoat:1}),wh=new T.MeshBasicMaterial({color:'#fff'}),bm=mat(o.brow||'#17120f',{roughness:.8});
  h.lids=[];h.hi=[];h.brows=[];h.eyes=[];
  for(const s of[-1,1]){const e=new T.Group();e.position.set(s*.265,.0,.485);e.rotation.y=s*.42;h.add(e);
    sph(.105,mat('#f7f3ee',{roughness:.25}),0,0,-.012,e,[1.12,.92,.5]);const pu=sph(.09,eye,-s*.012,0,.02,e,[1,1,.5]);h.hi.push(sph(.022,wh,-.028,.035,.066,e));sph(.011,wh,.03,-.03,.066,e);h.eyes.push(pu);
    const l=mesh(new T.SphereGeometry(.128,32,16,0,6.2832,0,Math.PI/2),mat(new T.Color(o.skin).multiplyScalar(.93),{side:T.DoubleSide}),0,0,-.012,e);l.scale.set(1.06,.95,.68);h.lids.push(l);
    if(o.lash)tube([[-.12,.01,.03],[0,.02,.1],[.12,.01,.03]],.012,bm,l,16);
    const b=mesh(new T.CapsuleGeometry(o.browR||.036,.19,6,14),bm,s*.275,.2,.5,h);b.rotation.set(0,s*.42,Math.PI/2);b.scale.z=.6;b.s=s;h.brows.push(b)}
  const lip=mat(o.lip||'#a04a3a',{roughness:.45});
  h.mouth=k=>{if(h.m){h.m.geometry.dispose();h.remove(h.m)}const w=.15+.05*Math.max(0,k),q=[];for(let i=-4;i<=4;i++){const x=i/4*w,y=-.3+k*.07*((i/4)**2-.5);q.push([x,y,HR[2]*Math.sqrt(Math.max(0,1-(x/.67)**2-(y/.58)**2))+.004])}h.m=tube(q,.019,lip,h,24)};
  if(o.mous){const q=[];for(let i=0;i<1500;i++){const x=(R()*2-1)*.24,y=-.2-.09*Math.abs(x/.24)**1.6+(R()-.5)*.08*(1.1-Math.abs(x/.24));q.push({p:[x,y,HR[2]*Math.sqrt(1-(x/.67)**2-(y/.58)**2)+.02+R()*.03],n:[x*2.5,-1,.7]})}hairInst(q,o.hair,(o.grey||0)*1.2,.07,.012,h)}
  if(o.glasses){const gm=mat('#3b1f16',{roughness:.25,clearcoat:1});for(const s of[-1,1]){const t=mesh(new T.TorusGeometry(.165,.016,12,48),gm,s*.255,-.01,.6,h);t.rotation.y=s*.3;tube([[s*.42,0,.55],[s*.62,.02,.3],[s*.68,.02,0]],.013,gm,h)}tube([[-.1,.02,.65],[0,.05,.67],[.1,.02,.65]],.014,gm,h)}
  if(o.sun){const gm=mat('#111',{roughness:.2,clearcoat:1}),ln=mat('#1c1420',{roughness:.04,clearcoat:1,envMapIntensity:2});for(const s of[-1,1]){const t=box(.36,.25,.05,ln,s*.23,.0,.6,h,.1);t.rotation.y=s*.3;const f=box(.4,.29,.035,gm,s*.23,.0,.59,h,.11);f.rotation.y=s*.3;tube([[s*.42,.03,.54],[s*.62,.04,.3],[s*.68,.03,0]],.016,gm,h)}box(.12,.04,.04,gm,0,.05,.65,h)}
  return h}

/* ---------- hats: origin sits at the brim line ---------- */
export const HAT={
 police(){const g=new T.Group(),n=cloth('#1d2a44');lathe([[.6,0],[.615,.06],[.63,.12]],cloth('#2f6fb5'),g).material.side=T.DoubleSide;lathe([[.63,.12],[.76,.24],[.8,.3],[.74,.36],[.4,.42],[0,.44]],n,g);
   const q=new T.Shape();q.absellipse(0,0,.64,.6,0,Math.PI,false);q.absellipse(0,-.04,.6,.33,Math.PI,0,true);const v=extr(q,.02,mat('#0b0b10',{roughness:.12,clearcoat:1}),g,0,.03,.22,.012);v.rotation.x=Math.PI/2+.16;v.position.z=.24;
   tube([[-.56,.06,.28],[-.3,.05,.55],[0,.05,.64],[.3,.05,.55],[.56,.06,.28]],.018,GOLD(),g);const s=extr(star(.1),.02,GOLD(),g,0,.24,.74);s.rotation.x=-.5;return g},
 surgical(){const g=new T.Group();lathe([[.66,-.06],[.69,.0],[.67,.14],[.55,.3],[.3,.4],[0,.42]],cloth('#3aa39a'),g);return g},
 helmet(){const g=new T.Group(),m=mat('#f3a712',{roughness:.25,clearcoat:.8});lathe([[.76,0],[.74,.03],[.68,.05],[.66,.2],[.52,.38],[.28,.48],[0,.51]],m,g);const b=sph(.5,m,0,-.0,.42,g,[1,.07,.85]);const r=mesh(new T.TorusGeometry(.5,.05,12,48,Math.PI),m,0,.02,0,g);r.rotation.y=Math.PI/2;r.scale.set(1.18,1,1);return g},
 toque(){const g=new T.Group(),m=cloth('#fbfaf6');cyl(.56,.55,.3,m,0,.13,0,g);for(let i=0;i<9;i++){const a=i/9*6.283;sph(.27,m,Math.cos(a)*.38,.42+.03*(i%2),Math.sin(a)*.38,g)}sph(.45,m,0,.5,0,g,[1,.65,1]);return g},
 taqia(){const g=new T.Group();const t=canvas(2048,256,(c,w,h)=>{c.fillStyle='#14543f';c.fillRect(0,0,w,h);c.strokeStyle='#f0c24b';c.lineWidth=11;c.lineCap='round';for(let i=0;i<16;i++){const x=i*128+64;for(const s of[-1,1]){c.beginPath();c.moveTo(x,206);c.bezierCurveTo(x+s*8,120,x+s*58,150,x+s*46,88);c.bezierCurveTo(x+s*36,46,x+s*8,64,x+s*20,96);c.stroke()}}c.fillStyle='#f0c24b';c.fillRect(0,14,w,12);c.fillRect(0,230,w,12)});
   mesh(new T.CylinderGeometry(.55,.62,.28,64,1,true),cloth('#ffffff',{map:t}),0,.12,0,g);lathe([[.55,.26],[.5,.32],[.25,.36],[0,.37]],cloth('#14543f'),g);return g},
 straw(){const g=new T.Group(),t=canvas(512,512,(c)=>{c.fillStyle='#e6c27c';c.fillRect(0,0,512,512);for(let i=0;i<512;i+=8){c.fillStyle=i%16?'rgba(150,100,40,.28)':'rgba(255,240,190,.4)';c.fillRect(0,i,512,3)}for(let i=0;i<512;i+=10){c.fillStyle='rgba(130,85,30,.16)';c.fillRect(i,0,3,512)}}),m=mat('#fff',{map:t,roughness:.9,side:T.DoubleSide});
   lathe([[1.0,-.03],[.85,-.0],[.62,.03],[.58,.12],[.55,.32],[.42,.42],[0,.44]],m,g);mesh(new T.CylinderGeometry(.585,.605,.1,64,1,true),cloth('#d8432f'),0,.1,0,g);return g},
 bucket(){const g=new T.Group();const m=cloth('#8a8b52',{side:T.DoubleSide});lathe([[.88,-.1],[.75,.0],[.62,.08],[.56,.3],[.45,.37],[0,.39]],m,g);mesh(new T.CylinderGeometry(.6,.625,.07,64,1,true),cloth('#5d4a2c'),0,.12,0,g);return g},
};
Object.assign(HAT,{
 fire(){const g=new T.Group(),m=mat('#c81e1e',{roughness:.25,clearcoat:.8});lathe([[.84,-.04],[.8,.0],[.68,.05],[.66,.22],[.52,.42],[.28,.52],[0,.55]],m,g).material.side=T.DoubleSide;const r=mesh(new T.TorusGeometry(.53,.055,12,48,Math.PI),m,0,.04,0,g);r.rotation.y=Math.PI/2;r.scale.set(1.18,1,1.2);
   mesh(new T.CylinderGeometry(.672,.682,.06,64,1,true),mat('#f1f26a'),0,.1,0,g);const b=box(.24,.27,.05,GOLD(),0,.27,.63,g,.05);b.rotation.x=-.25;extr(star(.08),.02,m,g,0,.28,.675).rotation.x=-.25;return g},
 nurse(){const g=new T.Group();g.scale.set(1.07,1,1.1);const c=mesh(new T.CylinderGeometry(.5,.62,.27,64,1,true,-1.15,2.3),cloth('#ffffff',{side:T.DoubleSide}),0,.12,.03,g);const m=mat('#19a29a');box(.13,.045,.02,m,0,.13,.6,g,.008).rotation.x=-.4;box(.045,.13,.02,m,0,.13,.6,g,.008).rotation.x=-.4;return g},
 miner(){const g=HAT.helmet();g.traverse(o=>{if(o.material)o.material=mat('#e9e4d8',{roughness:.35,clearcoat:.5})});const k=cyl(.13,.15,.12,mat('#23262b',{roughness:.4}),0,.24,.68,g);k.rotation.x=Math.PI/2-.1;const l=cyl(.105,.105,.02,new T.MeshStandardMaterial({color:'#fff6cf',emissive:'#ffe9a0',emissiveIntensity:1.4}),0,.247,.75,g);l.rotation.x=Math.PI/2-.1;return g},
 beret(){const g=new T.Group(),m=cloth('#2f6b43');lathe([[.63,-.02],[.65,.04],[.64,.1]],mat('#17231a'),g);const b=sph(.72,m,.06,.17,-.02,g,[1.04,.3,1]);b.rotation.z=-.16;const s=extr(star(.09),.02,GOLD(),g,-.22,.13,.66);s.rotation.y=-.3;return g},
 beanie(){const g=new T.Group();lathe([[.68,-.02],[.7,.06],[.69,.15]],cloth('#f2b632'),g);lathe([[.67,.14],[.62,.32],[.42,.48],[0,.54]],cloth('#e8542f'),g);sph(.13,cloth('#f7f3ea'),0,.6,0,g);return g},
 taqia2(){const g=HAT.taqia();return g},
});
export const GOLD=()=>mat('#e3a92f',{metalness:.85,roughness:.28});
const HATY={police:.2,surgical:.24,helmet:.2,toque:.26,taqia:.27,straw:.24,bucket:.26,fire:.22,nurse:.3,miner:.2,beret:.26,beanie:.2,taqia2:.27};

/* ---------- outfits ---------- */
const flower=(g,x,y,r,c,m='#ffd54a')=>{for(let i=0;i<5;i++){const a=i*1.2566+x*9;g.beginPath();g.ellipse(X(x)+Math.cos(a)*r*PX,Y(y)+Math.sin(a)*r*PX,r*PX*.72,r*PX*.5,a,0,7);g.fillStyle=c;g.fill()}dot(g,m,x,y,r*.42)};
export const FIT={
 police:[{hat:'police',base:'#24324f',slv:'#24324f',leg:'#1b263d',f(g){jacket(g,{lapel:'#1c2840',shirt:'#8fb7de',tie:'#101a30',open:1.55});pocket(g,-.3,1.62,'#1f2b46');pocket(g,.3,1.62,'#1f2b46');rect(g,'#0d0d12',0,1.02,1.5,.11);pocket(g,-.3,.86,'#1f2b46');pocket(g,.3,.86,'#1f2b46')},
   x(b){for(const s of[-1,1]){const e=box(.3,.05,.2,cloth('#2f6fb5'),s*.47,2.07,0,b);e.rotation.z=-s*.42;for(const k of[-.07,.05]){const q=extr(star(.04),.01,GOLD(),b,s*.47+k,2.115-s*k*.44,.02);q.rotation.x=-1.3}}
     for(let i=0;i<3;i++)sph(.03,GOLD(),0,1.42-i*.15,.405,b);box(.16,.13,.05,GOLD(),0,1.02,.39,b);extr(star(.085),.02,GOLD(),b,-.27,1.78,.385)}},
  {hat:'taqia',base:'#1f4f8c',slv:'#1f4f8c',leg:'#3a3f4a',long:1,f(g){poly(g,'#f6f2ea',[[-.24,2.35],[.24,2.35],[.14,1.2],[.11,.4],[-.11,.4],[-.14,1.2]]);for(let i=0;i<5;i++)dot(g,'#c9b68c',0,2.05-i*.2,.014);
     for(const s of[-1,1]){line(g,'#d9a436',62,[[s*.27,2.35],[s*.19,1.2],[s*.17,.5]]);for(let i=0;i<9;i++){const y=2.1-i*.18,x=.255-(2.2-y)*.075;g.strokeStyle='#123763';g.lineWidth=7;for(const k of[-1,1]){g.beginPath();g.arc(X(s*x)+k*11,Y(y),10,k>0?2:-1,k>0?6:3);g.stroke()}}
       g.strokeStyle='#d9a436';g.lineWidth=9;for(const k of[-1,1]){g.beginPath();g.moveTo(X(s*.45),Y(.95));g.bezierCurveTo(X(s*.45+k*.02),Y(1.15),X(s*.45+k*.14),Y(1.08),X(s*.45+k*.1),Y(1.24));g.bezierCurveTo(X(s*.45+k*.07),Y(1.32),X(s*.45+k*.01),Y(1.27),X(s*.45+k*.05),Y(1.2));g.stroke()}}
     },cuff:'#d9a436'}],
 doctor:[{hat:'surgical',base:'#f3f5f6',slv:'#f3f5f6',leg:'#3aa39a',f(g){poly(g,'#3aa39a',[[-.25,2.35],[.25,2.35],[.03,1.35],[-.03,1.35]]);poly(g,'#00000000',[[0,0],[0,0],[0,0]]);for(const s of[-1,1])poly(g,'#e6eaec',[[s*.2,2.35],[s*.38,2.1],[s*.3,1.95],[0,1.35],[s*.02,1.45]],'rgba(60,80,90,.45)');line(g,'rgba(60,80,90,.5)',5,[[0,1.35],[0,.5]]);for(let i=0;i<3;i++)dot(g,'#9fb0b8',.05,1.25-i*.2,.02);for(const s of[-1,1])rect(g,'#e9edef',s*.32,.98,.26,.24,'rgba(60,80,90,.45)');rect(g,'#eef1f2',.32,1.6,.2,.18,'rgba(60,80,90,.45)');line(g,'#2563c9',12,[[.28,1.6],[.28,1.75]]);line(g,'#d23b3b',12,[[.34,1.6],[.34,1.74]])},
   x(b){const m=mat('#23272e',{roughness:.3});tube([[-.25,2.12,.2],[-.24,1.9,.38],[-.16,1.65,.43],[0,1.53,.45],[.16,1.65,.43],[.24,1.9,.38],[.25,2.12,.2]],.024,m,b,60);tube([[0,1.53,.45],[-.03,1.4,.46],[-.1,1.3,.44]],.022,m,b);const d=cyl(.075,.075,.04,mat('#c9ced4',{metalness:.9,roughness:.2}),-.12,1.25,.44,b);d.rotation.x=1.5}},
  {hat:'straw',sun:1,base:'#ff7a4d',slv:'#ff7a4d',leg:'#f1e3c4',short:1,shorts:1,f(g){const c=['#fff4e2','#ffd23f','#ff3f6c','#fff4e2'];const q=[[-.6,2.0],[-.36,1.75],[-.55,1.45],[-.25,1.4],[-.4,1.1],[-.15,1.0],[-.6,.85],[.35,1.95],[.58,1.7],[.25,1.55],[.5,1.3],[.2,1.15],[.42,.98],[.62,.8],[.15,.8],[-.3,.78]];q.forEach((p,i)=>{line(g,'#1b8f6a',16,[[p[0]-.08,p[1]-.09],[p[0]+.08,p[1]+.08]]);flower(g,p[0],p[1],.06,c[i%4],'#ff9f1c')});poly(g,'#f0b48c',[[-.17,2.35],[.17,2.35],[0,1.8]]);for(const s of[-1,1])poly(g,'#ff8f63',[[s*.16,2.35],[s*.32,2.1],[s*.2,1.95],[0,1.78]],DK);line(g,DK,4,[[0,1.8],[0,.5]]);for(let i=0;i<4;i++)dot(g,'#fff',.03,1.68-i*.22,.018)}}],
 teacher:[{base:'#5b5f73',slv:'#5b5f73',leg:'#34374a',skirt:'#34374a',f(g){jacket(g,{lapel:'#4d5164',shirt:'#f2efe9',open:1.5});pocket(g,-.3,1.02,'#4d5164');pocket(g,.3,1.02,'#4d5164');for(let i=0;i<2;i++)dot(g,'#22242e',.04,1.38-i*.2,.025)},x(b){hold(b,'note')}},
  {base:'#c93a5b',slv:'#c93a5b',leg:'#c93a5b',skirt:'#c93a5b',f(g){for(let i=0;i<60;i++)dot(g,'#ffe3da',((i*37)%100)/100*1.4-.7,2.15-((i*61)%100)/100*1.6,.016);poly(g,'#fff6ee',[[-.3,2.35],[.3,2.35],[.22,2.08],[0,1.98],[-.22,2.08]],'rgba(120,30,50,.4)');rect(g,'#fff6ee',0,1.12,1.5,.07)},x(b){for(let i=0;i<13;i++){const a=(i/12-.5)*2.4;sph(.032,mat('#fff8f0',{roughness:.15,clearcoat:1}),Math.sin(a)*.27,2.06-.08*Math.cos(a),.33*Math.cos(a)+.05,b)}},hand:'bouquet'}],
 builder:[{hat:'helmet',base:'#ff6a1f',slv:'#3c4a63',leg:'#35435b',f(g){poly(g,'#3c4a63',[[-.22,2.35],[.22,2.35],[0,1.75]]);for(const s of[-1,1]){line(g,'#f1f26a',86,[[s*.36,2.35],[s*.36,.4]]);line(g,'#dfe5e8',44,[[s*.36,2.35],[s*.36,.4]])}for(const y of[1.35,1.0]){rect(g,'#f1f26a',0,y,1.5,.14);rect(g,'#dfe5e8',0,y,1.5,.07)}line(g,DK,6,[[0,1.75],[0,.5]]);g.fillStyle='rgba(70,50,35,.25)';for(let i=0;i<14;i++)dot(g,'rgba(80,60,45,.22)',((i*53)%97)/97*1.1-.55,.75+((i*31)%89)/89*.7,.03+((i*7)%5)*.012)},glove:'#d9b98a'},
  {base:'#f7f7f4',slv:'#f7f7f4',leg:'#2aa7b8',short:1,shorts:1,f(g){for(let y=2.3;y>.5;y-=.17)rect(g,'#2459a8',0,y,1.5,.075);poly(g,'#e2a577',[[-.2,2.35],[.2,2.35],[.12,2.13],[0,2.08],[-.12,2.13]])},x(b){ring(b)},cap:1}],
 chef:[{hat:'toque',base:'#f7f5ef',slv:'#f7f5ef',leg:'#4a4d55',f(g){poly(g,'#d23b2f',[[-.24,2.35],[.24,2.35],[.12,2.02],[0,1.94],[-.12,2.02]]);line(g,'rgba(90,85,75,.5)',5,[[.2,2.1],[.2,1.15]]);for(const s of[-.14,.14])for(let i=0;i<4;i++)dot(g,'#33343a',s,1.85-i*.17,.026);rect(g,'#e4ded0',0,.85,1.05,.72,'rgba(90,85,75,.5)');rect(g,'#c9c1af',0,1.2,1.5,.05);dot(g,'rgba(190,80,40,.35)',-.25,.95,.07);dot(g,'rgba(150,90,30,.3)',.2,.8,.05)},x(b){}},
  {hat:'bucket',base:'#b7a264',slv:'#d8443a',leg:'#5b6b57',f(g){poly(g,'#d8443a',[[-.27,2.35],[.27,2.35],[.1,1.4],[.09,.4],[-.09,.4],[-.1,1.4]]);for(let i=0;i<8;i++){line(g,'rgba(60,10,10,.45)',9,[[-.28,2.2-i*.22],[.28,2.2-i*.22]])}line(g,'rgba(60,10,10,.45)',9,[[0,2.35],[0,.4]]);for(const s of[-1,1]){line(g,DK,7,[[s*.27,2.35],[s*.1,1.4],[s*.09,.5]]);rect(g,'#a8925a',s*.36,1.6,.26,.22,DK);rect(g,'#a8925a',s*.36,1.02,.3,.3,DK);line(g,DK,6,[[s*.23,1.64],[s*.49,1.64]]);line(g,DK,6,[[s*.21,1.09],[s*.51,1.09]])}},hand:'rod'}],
};
const refl=(g,ys,xs=[])=>{for(const x of xs)for(const k of[-1,1]){line(g,'#f1f26a',70,[[k*x,2.35],[k*x,.4]]);line(g,'#dfe5e8',34,[[k*x,2.35],[k*x,.4]])}for(const y of ys){rect(g,'#f1f26a',0,y,1.5,.13);rect(g,'#dfe5e8',0,y,1.5,.06)}};
const soot=(g,n=16)=>{for(let i=0;i<n;i++)dot(g,'rgba(15,12,10,.2)',((i*53)%97)/97*1.1-.55,.75+((i*31)%89)/89*1.1,.04+((i*7)%5)*.015)};
const plaid=(g,a,b)=>{for(let i=-7;i<8;i++)line(g,a,20,[[i*.11,2.35],[i*.11,.4]]);for(let i=0;i<17;i++)line(g,b,16,[[-.75,2.3-i*.11],[.75,2.3-i*.11]])};
Object.assign(FIT,{
 driver:[{base:'#3f4854',slv:'#a9c6e6',leg:'#2b313b',f(g){poly(g,'#a9c6e6',[[-.27,2.35],[.27,2.35],[0,1.5]]);poly(g,'#7c1f2b',[[-.055,2.12],[.055,2.12],[.04,2.02],[.075,1.56],[0,1.45],[-.075,1.56],[-.04,2.02]]);for(const s of[-1,1])line(g,DK,7,[[s*.27,2.35],[0,1.5]]);line(g,DK,5,[[0,1.5],[0,.6]]);for(let i=0;i<4;i++)dot(g,'#c9ced4',.04,1.38-i*.16,.02);for(const s of[-1,1])pocket(g,s*.3,1.08,'#38404b')},x(b){box(.2,.09,.03,mat('#f3efe4'),-.29,1.7,.4,b,.01).rotation.y=-.35}},
  {hat:'straw',base:'#4f7fb8',slv:'#d9573f',leg:'#4f7fb8',f(g){poly(g,'#d9573f',[[-.75,2.4],[.75,2.4],[.75,1.72],[-.75,1.72]]);g.save();g.beginPath();g.rect(0,0,2000,Y(1.72));g.clip();plaid(g,'rgba(120,20,20,.45)','rgba(255,225,190,.35)');g.restore();poly(g,'#4f7fb8',[[-.36,1.95],[.36,1.95],[.42,1.6],[-.42,1.6]],DK);for(const s of[-1,1]){line(g,'#44709f',58,[[s*.3,1.95],[s*.36,2.35]]);dot(g,'#e3a92f',s*.3,1.93,.035)}rect(g,'#44709f',0,1.35,.4,.3,DK);line(g,DK,5,[[-.75,1.1],[.75,1.1]])},hand:'can'}],
 fire:[{hat:'fire',base:'#2b3140',slv:'#2b3140',leg:'#2b3140',f(g){poly(g,'#1c212c',[[-.3,2.35],[.3,2.35],[.2,2.12],[-.2,2.12]]);line(g,DK,34,[[0,2.12],[0,.6]]);for(let i=0;i<4;i++)rect(g,'#c9ced4',0,1.9-i*.3,.13,.05,DK);refl(g,[1.62,.95]);soot(g,18)},glove:'#4b3a2c',face:{soot:1}},
  {hat:'beanie',base:'#1f9c8f',slv:'#1f9c8f',leg:'#6b5a45',f(g){poly(g,'#f7efe0',[[-.75,1.52],[.75,1.52],[.75,1.36],[-.75,1.36]]);line(g,'#13695f',10,[[0,2.35],[0,.6]]);poly(g,'#17796f',[[-.3,2.35],[.3,2.35],[.12,2.05],[0,2.0],[-.12,2.05]]);for(const s of[-1,1]){line(g,'#e8542f',58,[[s*.38,2.35],[s*.4,1.0]]);rect(g,'#2a2d33',s*.39,1.62,.12,.06)}pocket(g,-.24,1.02,'#17796f');pocket(g,.24,1.02,'#17796f')},x(b){box(.86,1.05,.36,cloth('#e8542f'),0,1.62,-.5,b,.14);const r=cyl(.16,.16,.95,cloth('#f2b632'),0,2.2,-.5,b);r.rotation.z=1.57},hand:'pole'}],
 nurse:[{hat:'nurse',base:'#e9f6f4',slv:'#e9f6f4',leg:'#8fd3cb',skirt:'#e9f6f4',short:1,f(g){poly(g,'#8fd3cb',[[-.26,2.35],[.26,2.35],[.05,1.72],[-.05,1.72]]);for(const s of[-1,1])poly(g,'#ffffff',[[s*.18,2.35],[s*.36,2.12],[s*.26,1.98],[0,1.7]],'rgba(50,110,110,.5)');line(g,'rgba(50,110,110,.5)',5,[[0,1.7],[0,.8]]);for(let i=0;i<4;i++)dot(g,'#19a29a',.04,1.58-i*.17,.02);rect(g,'#19a29a',0,1.12,1.5,.06);rect(g,'#f7fbfb',.3,1.62,.2,.18,'rgba(50,110,110,.5)');line(g,'#d23b3b',12,[[.28,1.64],[.28,1.77]])},
    x(b){const m=mat('#23272e',{roughness:.3});tube([[-.25,2.12,.2],[-.24,1.9,.38],[-.16,1.65,.43],[0,1.53,.45],[.16,1.65,.43],[.24,1.9,.38],[.25,2.12,.2]],.022,m,b,60);const d=cyl(.07,.07,.04,mat('#c9ced4',{metalness:.9,roughness:.2}),0,1.48,.46,b);d.rotation.x=1.5}},
  {hat:'straw',sun:1,base:'#ffc93c',slv:'#ffc93c',leg:'#ffc93c',skirt:'#ffc93c',short:1,f(g){poly(g,'#f3b793',[[-.3,2.35],[.3,2.35],[.2,2.1],[0,2.03],[-.2,2.1]]);const q=[[-.42,1.95],[-.2,1.75],[-.45,1.5],[.1,1.6],[.42,1.4],[-.1,1.35],[.15,1.9],[.45,1.85],[-.35,1.2],[.3,1.15]];q.forEach((p,i)=>flower(g,p[0],p[1],.045,i%2?'#ffffff':'#ff5e7e','#ff9f1c'));rect(g,'#ff5e7e',0,1.08,1.5,.07)},hand:'coco'}],
 miner:[{hat:'miner',base:'#33507a',slv:'#33507a',leg:'#2b4468',f(g){poly(g,'#1d222b',[[-.24,2.35],[.24,2.35],[0,1.95]]);line(g,DK,7,[[0,1.95],[0,.6]]);refl(g,[1.3],[.36]);rect(g,'#1a1a1c',0,1.02,1.5,.1);pocket(g,-.2,1.62,'#2b4468');soot(g,30)},x(b){box(.2,.24,.14,mat('#d9a21b',{roughness:.4}),-.34,.98,.36,b)},glove:'#6b5b48',face:{soot:2}},
  {hat:'taqia2',base:'#f6f1e6',slv:'#f6f1e6',leg:'#5a4a3c',f(g){for(const s of[-1,1]){poly(g,'#8c2f2b',[[s*.75,2.4],[s*.26,2.4],[s*.12,1.5],[s*.14,.4],[s*.75,.4]]);line(g,'#f0c24b',22,[[s*.27,2.35],[s*.13,1.5],[s*.15,.5]]);g.strokeStyle='#f0c24b';g.lineWidth=9;for(const y of[1.62,1.0])for(const k of[-1,1]){g.beginPath();g.moveTo(X(s*.38),Y(y-.14));g.bezierCurveTo(X(s*.38+k*.02),Y(y+.05),X(s*.38+k*.13),Y(y),X(s*.38+k*.09),Y(y+.13));g.bezierCurveTo(X(s*.38+k*.06),Y(y+.2),X(s*.38+k*.01),Y(y+.15),X(s*.38+k*.05),Y(y+.08));g.stroke()}}for(let i=0;i<6;i++)dot(g,'#c9b68c',0,2.05-i*.2,.016)},hand:'dombra'}],
 army:[{hat:'beret',base:'#5f6b45',slv:'#5f6b45',leg:'#566140',f(g){const c=['#3d4a2e','#8a8b5e','#2c3324','#746a46'];for(let i=0;i<70;i++){const x=((i*37)%101)/101*1.5-.75,y=2.35-((i*59)%103)/103*1.8;g.fillStyle=c[i%4];g.beginPath();g.ellipse(X(x),Y(y),40+(i*13)%46,20+(i*7)%22,(i%7)*.5,0,7);g.fill()}for(const s of[-1,1])poly(g,'#4a5636',[[s*.1,2.35],[s*.32,2.2],[s*.24,2.0],[0,2.05]],DK);line(g,DK,7,[[0,2.05],[0,.6]]);rect(g,'#2a2a20',0,1.04,1.5,.11);for(const s of[-1,1])rect(g,'rgba(70,82,50,.9)',s*.3,1.62,.26,.22,DK)},
    x(b){box(.17,.13,.05,GOLD(),0,1.04,.4,b);for(const s of[-1,1]){const e=box(.28,.05,.18,cloth('#3d4a2e'),s*.47,2.07,0,b);e.rotation.z=-s*.42;extr(star(.04),.01,GOLD(),b,s*.47,2.12,.02).rotation.x=-1.3}}},
  {base:'#e9dcc3',slv:'#e9dcc3',leg:'#3f5878',f(g){for(let y=2.3;y>.5;y-=.05)line(g,'rgba(150,120,80,.22)',5,[[-.75,y],[.75,y]]);for(const y of[1.55,1.3]){for(let i=-6;i<7;i++){poly(g,'#b5442f',[[i*.12-.045,y],[i*.12,y+.07],[i*.12+.045,y],[i*.12,y-.07]])}}for(const y of[1.68,1.43,1.17])rect(g,'#2f5a7d',0,y,1.5,.028);rect(g,'#dccba9',0,2.2,.62,.16,DK)}}],
 kid:[0,{base:'#ff7fa8',slv:'#ff7fa8',leg:'#ff7fa8',skirt:'#ff7fa8',short:1,f(g){for(let i=0;i<40;i++)dot(g,'#fff',((i*37)%100)/100*1.4-.7,2.15-((i*61)%100)/100*1.6,.022);poly(g,'#fff',[[-.3,2.35],[.3,2.35],[.2,2.06],[0,1.98],[-.2,2.06]],'rgba(120,30,50,.4)')}}],
});
function hold(b,k){const g=new T.Group();b.add(g);const c=['#d8543f','#3f7fc4','#4aa564'];c.forEach((q,i)=>{box(.42,.055,.34,mat(q),0,i*.065,0,g,.02);box(.4,.035,.33,mat('#f5f1e6'),.015,i*.065,.005,g,.01)});g.visible=false}
function ring(b){const m=mat('#ffd02e',{roughness:.25,clearcoat:.8}),g=new T.Group();g.position.y=1.0;b.add(g);const t=mesh(new T.TorusGeometry(.66,.17,24,64),m,0,0,0,g);t.rotation.x=Math.PI/2;t.scale.set(1,.82,1);
  sph(.17,m,.0,.17,.62,g,[1,1.2,1]);sph(.2,m,0,.42,.68,g);sph(.09,mat('#f2701d'),0,.39,.9,g,[1,.5,1.1]);for(const s of[-1,1])sph(.032,mat('#111',{roughness:.1}),s*.11,.48,.83,g)}
function inHand(k){const g=new T.Group();
  if(k=='bouquet'){const p=lathe([[.03,-.28],[.1,-.05],[.24,.2]],mat('#fbe6d0',{side:T.DoubleSide,roughness:.7}),g,24);const c=['#ff5470','#ffd23f','#ffffff','#ff8fb1','#b06be0'];for(let i=0;i<17;i++){const a=i*2.4,r=.052*Math.sqrt(i),f=new T.Group();f.position.set(Math.cos(a)*r,.3-r*.25,Math.sin(a)*r);f.rotation.set(Math.sin(a)*r*2.5,0,-Math.cos(a)*r*2.5);g.add(f);for(let j=0;j<6;j++)sph(.042,mat(c[i%5]),Math.cos(j*1.047)*.05,0,Math.sin(j*1.047)*.05,f,[1,.6,1]);sph(.03,mat('#f6a21c'),0,.02,0,f)}for(let i=0;i<7;i++)sph(.09,mat('#4e9a4a'),Math.cos(i*.9)*.2,.2,Math.sin(i*.9)*.2,g,[.5,1,.5])}
  if(k=='rod'){tube([[0,-.35,0],[0,.6,.02],[.05,1.3,.05],[.2,1.95,.1]],.018,mat('#6b3f20'),g);cyl(.034,.034,.4,mat('#d9b07a'),0,-.15,0,g);const r=cyl(.08,.08,.07,mat('#c9ced4',{metalness:.9,roughness:.25}),.07,.15,.03,g);r.rotation.x=1.57;tube([[.2,1.95,.1],[.3,1.4,.2],[.32,.95,.25]],.005,mat('#eeeeee'),g);const f=new T.Group();f.position.set(.32,.8,.25);g.add(f);const m=mat('#6fb4d6',{roughness:.2,clearcoat:1});sph(.13,m,0,0,0,f,[.55,1,.35]);const s=mesh(new T.ConeGeometry(.09,.12,16),m,0,-.17,0,f);s.scale.z=.3;sph(.016,mat('#111'),.03,.06,.04,f)}
  if(k=='can'){const m=mat('#3f9a6a',{roughness:.3,clearcoat:.5});cyl(.17,.2,.32,m,0,-.27,.06,g);tube([[.15,-.33,.06],[.32,-.2,.08],[.42,.0,.1]],.035,m,g);const r=cyl(.08,.045,.05,m,.44,.03,.1,g);r.rotation.z=-.7;tube([[-.12,-.12,.06],[-.08,.04,.03],[.08,.04,.03],[.12,-.12,.06]],.024,m,g)}
  if(k=='pole'){cyl(.02,.014,1.75,mat('#c9ced4',{metalness:.7,roughness:.3}),0,-.32,0,g);cyl(.036,.036,.26,mat('#22252b'),0,.08,0,g);cyl(.07,.07,.02,mat('#22252b'),0,-1.0,0,g)}
  if(k=='coco'){lathe([[0,-.2],[.13,-.17],[.2,-.02],[.17,.12],[.14,.14]],mat('#6e4527',{roughness:.9}),g);cyl(.14,.14,.02,mat('#fff8ec'),0,.13,0,g);tube([[.03,.1,0],[.06,.32,.02],[.14,.42,.03]],.015,mat('#ff5e7e'),g);cyl(.007,.007,.36,mat('#e9d6a8'),-.06,.27,0,g);mesh(new T.ConeGeometry(.17,.09,10),mat('#2fb3c7',{side:T.DoubleSide}),-.06,.45,0,g)}
  if(k=='dombra'){const w=mat('#b8692c',{roughness:.3,clearcoat:.7}),b=sph(.24,w,0,-.42,.02,g,[1,1.4,.5]);const f=sph(.2,mat('#e0a35c',{roughness:.35,clearcoat:.5}),0,-.42,.085,g,[1,1.4,.35]);sph(.03,mat('#2a150b'),0,-.36,.155,g,[1,1,.2]);box(.06,1.15,.05,mat('#7a3f1b'),0,.42,.06,g,.02);box(.09,.2,.05,w,0,1.05,.05,g,.02);for(const s of[-1,1]){const q=cyl(.014,.014,.1,mat('#2a150b'),s*.07,1.05+s*.03,.05,g);q.rotation.z=1.57;tube([[s*.012,1.0,.095],[s*.012,-.55,.165]],.004,mat('#fff6e0'),g,4)}}
  return g}

/* ---------- assembled doll ---------- */
const FACE={driver:{skin:'#e6a378',hair:'#1a1512',grey:.5,mous:1,browR:.042},fire:{skin:'#e8a97f',hair:'#14100e',browR:.042},nurse:{skin:'#f8c7a4',hair:'#21140f',long:1,tail:1,lash:1,lip:'#d2374c',browR:.02,brow:'#21140f'},miner:{skin:'#dd9a6c',hair:'#17120f',grey:.45,browR:.046},army:{skin:'#dc9a6d',hair:'#120e0c',grey:.2,browR:.044},kid:{skin:'#f8c7a4',hair:'#1c120e',long:1,lash:1,lip:'#d2374c',browR:.018},police:{skin:'#eaa77c',hair:'#15110f',grey:.35,browR:.044},doctor:{skin:'#f3b78f',hair:'#1b1411',browR:.034},teacher:{skin:'#f6c09b',hair:'#3a2018',grey:.12,long:1,glasses:1,lash:1,lip:'#c2303f',browR:.02,brow:'#3a2018'},builder:{skin:'#d98f62',hair:'#120e0c',browR:.042},chef:{skin:'#efb088',hair:'#231a16',grey:.4,mous:1,browR:.04}};
export function doll(id,v){reseed(11+v);const F=FIT[id][v],face={...FACE[id],...F.face,sun:F.sun,hatY:F.hat&&F.hat!='nurse'?HATY[F.hat]:undefined},g=new T.Group(),b=new T.Group();g.add(b);
  const hem=F.long?.42:.7,sk=mat(face.skin,{roughness:.5});
  const pr=F.skirt?[[.5,.98],[.47,1.15],[.5,1.45],[.56,1.75],[.55,1.98],[.42,2.13],[.2,2.24]]:[[.5,hem],[.58,hem+.01],[.565,1.0],[.55,1.25],[.575,1.6],[.575,1.92],[.46,2.1],[.2,2.24]];
  const m=cloth('#ffffff',{map:paint(F.base,F.f),bumpScale:.4}),bd=lathe(pr,m,b);
  const front=o=>{o.scale.z=.7;const p=o.geometry.attributes.position,u=o.geometry.attributes.uv;for(let i=0;i<p.count;i++)u.setXY(i,(p.getX(i)+.75)/1.5,1-(2.35-p.getY(i))/1.8)};front(bd);
  m.bumpMap=null;
  if(F.skirt){lathe([[.3,.36],[.7,.38],[.69,.42],[.6,.75],[.5,1.0]],cloth(F.skirt),b).scale.z=.72}
  F.x&&F.x(b);
  // legs
  g.legs=[];for(const s of[-1,1]){const l=new T.Group();l.position.set(s*.27,.82,0);b.add(l);
    if(F.skirt){cyl(.1,.09,.6,mat('#e2ab88'),0,-.45,0,l)}else if(F.shorts){cyl(.25,.27,.4,cloth(F.leg),0,-.12,0,l);cyl(.13,.115,.6,sk,0,-.45,0,l)}else{lathe([[.25,.1],[.235,-.2],[.225,-.45],[.245,-.66],[.2,-.68]],cloth(F.leg),l)}
    const sh=mat(F.shorts?'#f4efe6':F.skirt?(v?'#8d1f3a':'#1b1b22'):'#141216',{roughness:.18,clearcoat:.9});const q=mesh(new T.SphereGeometry(.2,36,24),sh,0,-.7,.1,l);q.scale.set(.95,.62,1.45);box(.35,.05,.54,mat(F.shorts?'#e0533c':'#0a0a0c'),0,-.795,.1,l,.02);g.legs.push(l)}
  // arms: shoulder and elbow joints
  g.arms=[];for(const s of[-1,1]){const a=new T.Group();a.position.set(s*.53,1.95,0);b.add(a);const c=cloth(F.slv),r=.17;
    sph(r+.015,c,0,0,0,a);mesh(new T.CapsuleGeometry(r,.4,8,24),c,0,-.25,0,a);const e=new T.Group();e.position.y=-.5;a.add(e);
    if(F.short){cyl(r+.02,r+.03,.1,c,0,-.4,0,a);const k=mesh(new T.CapsuleGeometry(.115,.42,8,24),sk,0,-.16,0,e)}else{mesh(new T.CapsuleGeometry(r-.012,.3,8,24),c,0,-.14,0,e);cyl(.158,.165,.09,cloth(F.cuff||(id=='builder'?F.slv:'#f7f7f4')),0,-.36,0,e)}
    const h=new T.Group();h.position.y=-.47;h.rotation.y=-s*1.0;e.add(h);const hm=F.glove?cloth(F.glove):sk;sph(.125,hm,0,0,0,h,[.8,1,1]);for(let i=0;i<4;i++){const f=mesh(new T.CapsuleGeometry(.036,.08,6,12),hm,0,-.12-.012*(i==1||i==2),-.075+i*.05,h)}const th=mesh(new T.CapsuleGeometry(.038,.07,6,12),hm,-s*.04,-.02,.13,h);th.rotation.x=-.7;
    a.e=e;a.h=h;a.s=s;g.arms.push(a)}
  if(F.hand){const q=inHand(F.hand),k=/rod|pole|dombra|can/.test(F.hand)?1:0;q.position.set(0,-.08,F.hand=='dombra'?.12:0);if(!k)q.scale.setScalar(F.hand=='pole'?1:1.3);g.arms[k].h.add(q);g.held=q;g.hk=k}
  const n=new T.Group();n.position.y=2.2;b.add(n);cyl(.17,.2,.2,sk,0,0,0,n);const hd=head(face);hd.position.y=.56;n.add(hd);
  if(F.hat){const t=HAT[F.hat]();t.position.y=HATY[F.hat];t.rotation.x=-.08;hd.add(t);g.hat=t}
  if(F.cap){const t=new T.Group(),c=cloth('#e0533c');lathe([[.7,.0],[.7,.1],[.6,.3],[.35,.42],[0,.45]],c,t);const p=sph(.45,c,0,.03,.62,t,[1,.07,1]);t.position.y=.27;t.rotation.x=-.12;hd.add(t)}
  if(v){const hm=new T.MeshStandardMaterial({color:'#ff8a12',emissive:'#ff6a00',emissiveIntensity:0,roughness:.35});const z=F.skirt?.42:.42;g.heart=extr(heartShape(.24),.03,hm,b,.27,1.72,z);g.heart.rotation.y=.35;
    const gl=new T.Sprite(new T.SpriteMaterial({map:canvas(128,128,c=>{const q=c.createRadialGradient(64,64,0,64,64,64);q.addColorStop(0,'rgba(255,170,60,.6)');q.addColorStop(.4,'rgba(255,150,40,.2)');q.addColorStop(1,'rgba(255,150,40,0)');c.fillStyle=q;c.fillRect(0,0,128,128)}),blending:T.AdditiveBlending,depthWrite:false,transparent:true}));gl.position.set(.27,1.72,z+.08);b.add(gl);g.glow=gl}
  g.b=b;g.neck=n;g.head=hd;g.jid=id;hd.mouth(0);return g}

/* ---------- suitcase and what is left on it ---------- */
export function suitcase(job){const g=new T.Group(),l=mat('#6a3226',{roughness:.42,clearcoat:.25}),d=mat('#3c1d17',{roughness:.5}),au=GOLD();
  box(1.12,1.12,.46,l,0,.62,0,g,.07);box(.9,.9,.47,mat('#74382a',{roughness:.45}),0,.62,.005,g,.03);for(const x of[-.33,.33]){box(.11,1.14,.49,d,x,.62,0,g,.02);box(.15,.1,.06,au,x,.84,.24,g,.02)}
  for(const x of[-.53,.53])for(const y of[.1,1.14])sph(.085,au,x,y,.17,g);
  tube([[-.2,1.17,0],[-.18,1.31,0],[0,1.36,0],[.18,1.31,0],[.2,1.17,0]],.036,d,g);extr(star(.13),.03,au,g,0,.42,.25);
  const t=canvas(640,220,(c,w,h)=>{c.fillStyle='#ead9ae';c.fillRect(0,0,w,h);c.strokeStyle='#9c8350';c.lineWidth=8;c.strokeRect(10,10,w-20,h-20);c.fillStyle='#2a1c12';c.textAlign='center';c.textBaseline='middle';let s=100;do{c.font=`${s}px PTS`;s-=4}while(c.measureText(job.tag).width>w-60);c.fillText(job.tag,w/2,h/2+6)});
  const tg=new T.Group();tg.position.set(-.05,1.2,.27);g.add(tg);tube([[0,0,0],[0,-.17,.02]],.007,mat('#d8c79a'),tg);const c=mesh(new RoundedBoxGeometry(.62,.21,.02,2,.008),mat('#ead9ae'),0,-.27,.02,tg);const f=mesh(new T.PlaneGeometry(.6,.2),mat('#fff',{map:t}),0,-.27,.033,tg);g.tag=tg;
  const top=new T.Group();top.position.set(0,1.42,0);g.add(top);const H=FIT[job.id][0].hat;
  if(H){const h=HAT[H]();h.scale.setScalar(.72);h.rotation.x=.12;top.add(h);if(H=='police')h.position.y=.02}else if(job.id=='driver'){const m=mat('#17181b',{roughness:.35}),w=new T.Group();w.position.set(0,.4,0);w.rotation.x=-.12;top.add(w);mesh(new T.TorusGeometry(.42,.05,16,64),m,0,0,0,w);sph(.13,m,0,0,0,w,[1,1,.5]);extr(star(.05),.01,GOLD(),w,0,0,.075);for(const a of[0,2.1,4.19]){const q=box(.4,.075,.04,mat('#9aa1a8',{metalness:.7,roughness:.3}),Math.cos(a-Math.PI/2)*.22,Math.sin(a-Math.PI/2)*.22,0,w,.02);q.rotation.z=a-Math.PI/2}}else{top.position.y=1.42;const cs=['#d8543f','#3f7fc4','#4aa564','#e8b23a','#8a5bc0'];cs.forEach((q,i)=>{const k=new T.Group();k.position.set((i%2)*.03,i*.085,0);k.rotation.y=(i%3-1)*.14;box(.62,.075,.42,mat(q),0,0,0,k,.02);box(.6,.05,.42,mat('#f5f1e6'),.015,0,.008,k,.01);top.add(k)})}
  g.top=top;return g}

/* ---------- right-hand scenery ---------- */
export function scenery(id){const g=new T.Group();
  const palm=(x,z,s)=>{const p=new T.Group();p.position.set(x,0,z);p.scale.setScalar(s);g.add(p);for(let i=0;i<9;i++){const a=i/9;cyl(.13-.04*a,.16-.04*a,.4,mat(i%2?'#a8713f':'#96622f'),.5*a*a,.2+i*.36,0,p)}for(let i=0;i<9;i++){const a=i*.698,q=[];for(let k=0;k<=6;k++){const r=k/6*1.35;q.push([.45+Math.cos(a)*r,3.4+.42*Math.sin(k/6*2.6)-.55*(k/6)**2,Math.sin(a)*r])}const l=tube(q,.09,mat(i%2?'#3f9a4c':'#57b35a'),p);l.scale.y=1}for(let i=0;i<3;i++)sph(.12,mat('#6b4022'),.45+Math.cos(i*2.1)*.17,3.25,Math.sin(i*2.1)*.17,p)};
  if(id=='police'){const t=new T.Group();t.scale.setScalar(.86);t.position.set(1.4,0,-2.6);g.add(t);cyl(.13,.2,2.2,mat('#8a5a34'),0,1.1,0,t);[[0,2.9,0,.85],[-.6,2.5,.1,.6],[.6,2.6,0,.62],[.1,3.5,0,.6]].forEach(a=>{const o=mesh(new T.IcosahedronGeometry(a[3],8),mat('#6fae4c',{roughness:.9}),a[0],a[1],a[2],t)});for(let i=0;i<12;i++){const a=i*2.4;sph(.11,mat('#e0342c',{roughness:.25,clearcoat:.7}),Math.cos(a)*.75,2.5+(i%5)*.24,.62+.1*(i%3),t)}}
  if(id=='doctor'){palm(1.1,-2.4,1.12);}
  if(id=='driver'){for(let i=0;i<7;i++)box(.24,1.0,.05,mat('#fff6e6'),.25+i*.34,.55,-3.1,g,.03);for(const y of[.35,.8])box(2.6,.09,.04,mat('#fff6e6'),1.3,y,-3.14,g,.02)}
  if(id=='teacher'||id=='driver'){(id=='driver'?[[.45,-2.2,'#ffc21f'],[1.8,-1.9,'#ffc21f'],[1.2,-2.7,'#ff7a3d']]:[[.45,-1.9,'#ff5470'],[1.75,-1.7,'#ffd23f'],[1.2,-2.6,'#b06be0']]).forEach(([x,z,c],k)=>{const p=new T.Group();p.position.set(x,0,z);g.add(p);lathe([[0,0],[.24,.0],[.3,.42],[.34,.46],[.3,.46]],mat('#c8673e'),p);for(let i=0;i<5;i++){const a=i*1.257,h=1.0+.35*(i%3)+k*.25,x1=Math.cos(a)*.3,z1=Math.sin(a)*.2;tube([[0,.4,0],[x1*.5,h*.6,z1*.5],[x1,h,z1]],.02,mat('#4e9a4a'),p);const f=new T.Group();f.position.set(x1,h,z1);p.add(f);for(let j=0;j<7;j++)sph(.075,mat(c),Math.cos(j*.898)*.11,Math.sin(j*.898)*.11,0,f,[1,1,.5]);sph(.07,mat('#f6a21c'),0,0,.04,f);sph(.13,mat('#4e9a4a'),x1*.5,h*.55,z1*.5,p,[1,.4,.5])}})}
  if(id=='builder'||id=='nurse'){const u=new T.Group();u.position.set(1.15,0,-2.2);u.rotation.z=-.12;g.add(u);cyl(.045,.045,3.9,mat('#f3efe6'),0,1.95,0,u);for(let i=0;i<10;i++)mesh(new T.SphereGeometry(1.5,12,14,i*.6283,.6283,0,1.05),mat(i%2?'#fff7ea':id=='nurse'?'#2fa9bd':'#e0533c',{side:T.DoubleSide}),0,2.6,0,u).scale.y=.85;const b=new T.Group();b.position.set(1.6,.3,-1.0);g.add(b);for(let i=0;i<6;i++)mesh(new T.SphereGeometry(.3,12,24,i*1.0472,1.0472),mat(['#e0533c','#fff7ea','#2f86d0'][i%3],{roughness:.25,clearcoat:.7}),0,0,0,b);b.rotation.set(.5,.4,.3);g.ball=b}
  if(id=='fire'){[[.6,-3.6,1.5,2.9,'#7d9cb8'],[1.75,-3.5,1.4,3.6,'#6b8cab'],[2.7,-3.6,1.3,2.8,'#8aa7c0']].forEach(([x,z,r,h,c])=>{const m=mesh(new T.ConeGeometry(r,h,7),mat(c,{roughness:.9,flatShading:true}),x,h/2,z,g);m.scale.z=.35;const k=mesh(new T.ConeGeometry(r*.36,h*.35,7),mat('#ffffff',{flatShading:true}),x,h*.832,z+.01,g);k.scale.z=.37});[[.35,-2.4,.8],[1.75,-2.0,1.05]].forEach(([x,z,s])=>{cyl(.09*s,.11*s,.5*s,mat('#7a4a28'),x,.25*s,z,g);for(let i=0;i<4;i++)mesh(new T.ConeGeometry((.62-.12*i)*s,.75*s,24),mat(i%2?'#2f8a55':'#3a9a60',{roughness:.85}),x,(.7+i*.42)*s,z,g)})}
  if(id=='miner'){const u=mesh(new T.SphereGeometry(.62,48,32),new T.MeshStandardMaterial({color:'#ffd34a',emissive:'#ffae1a',emissiveIntensity:.7}),1.5,3.55,-3.3,g);u.castShadow=false;for(let i=0;i<12;i++){const a=i*.5236,q=mesh(new T.CapsuleGeometry(.05,.22,6,12),u.material,1.5+Math.cos(a)*.9,3.55+Math.sin(a)*.9,-3.3,g);q.rotation.z=a-Math.PI/2;q.castShadow=false}
    const y=new T.Group();y.position.set(1.35,0,-2.6);g.add(y);cyl(1.05,1.05,1.0,mat('#fbf4e6'),0,.5,0,y,64);lathe([[1.1,.95],[.85,1.45],[.3,1.85],[.22,1.9],[0,1.93]],mat('#f3e8d2'),y);mesh(new T.CylinderGeometry(1.065,1.065,.13,64,1,true),mat('#b5342c'),0,.98,0,y);for(let i=0;i<16;i++){const a=i*.3927;sph(.045,GOLD(),Math.sin(a)*1.075,.98,Math.cos(a)*1.075,y)}box(.46,.78,.06,mat('#b5342c'),-.35,.42,.99,y,.03).rotation.y=-.34}
  if(id=='army'){const y=new T.Group();y.position.set(1.4,0,-2.9);g.add(y);box(2.2,1.5,1.0,mat('#fff3de'),0,.75,0,y,.03);const h=new T.Shape();h.moveTo(-1.3,0);h.lineTo(0,1.0);h.lineTo(1.3,0);extr(h,1.1,mat('#c1523a'),y,0,1.48,0,.04);box(.42,.9,.06,mat('#8a5a34'),-.55,.45,.52,y,.03);box(.5,.45,.05,mat('#8fc7e6',{roughness:.15}),.45,.85,.51,y,.03);box(.03,.45,.07,mat('#fff'),.45,.85,.52,y,.01);const k=doll('kid',1);k.scale.setScalar(.43);k.position.set(1.52,0,1.0);g.add(k);g.kid=k}
  if(id=='chef'){const b=new T.Group();b.position.set(1.5,0,-1.1);g.add(b);lathe([[0,.02],[.26,.02],[.34,.52],[.36,.54],[.33,.53]],mat('#8fb0c4',{metalness:.6,roughness:.35,side:T.DoubleSide}),b);for(let i=0;i<3;i++){const m=mat(['#6fb4d6','#e98a4b','#8bc3a0'][i],{roughness:.2,clearcoat:1});const f=new T.Group();f.position.set(-.15+i*.15,.62,0);f.rotation.z=.3-i*.3;b.add(f);sph(.14,m,0,-.05,0,f,[.5,1.2,.4]);const t=mesh(new T.ConeGeometry(.12,.16,16),m,0,.17,0,f);t.rotation.x=Math.PI;t.scale.z=.3}for(let i=0;i<9;i++){const x=.35+i*.2;tube([[x,0,-2.6],[x+.02,.9,-2.6],[x+.1*(i%3-1),1.7+.3*(i%3),-2.55]],.025,mat('#6b9a4a'),g);mesh(new T.CapsuleGeometry(.06,.25,6,12),mat('#7a4a28'),x+.08*(i%3-1),1.5+.3*(i%3),-2.55,g)}}
  return g}
