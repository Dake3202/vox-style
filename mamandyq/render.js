// node render.js stills 2 7 12 | node render.js <part> <first frame> <end frame>
const {chromium}=require('playwright'),{spawn}=require('child_process'),http=require('http'),fs=require('fs'),path=require('path');
const OUT=process.env.OUT||__dirname+'/stills';
const root=path.join(__dirname,'..'),mime={'.html':'text/html','.js':'text/javascript','.ttf':'font/ttf'};
const srv=http.createServer((q,s)=>{const f=path.join(root,decodeURIComponent(q.url.split('?')[0]));if(!f.startsWith(root+path.sep)||!fs.existsSync(f)){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':mime[path.extname(f)]||'application/octet-stream'});fs.createReadStream(f).pipe(s)});
srv.listen(0,'127.0.0.1',async()=>{const m=process.argv[2];
const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1080,height:1920}});
p.on('pageerror',e=>console.log('ERR',e.message));p.on('console',c=>c.type()=='error'&&console.log(c.text()));
await p.goto(`http://127.0.0.1:${srv.address().port}/mamandyq/index.html?set=${process.env.SET||1}`);await p.waitForFunction('window.ready',null,{timeout:120000});
if(m=='stills'){fs.mkdirSync(OUT,{recursive:true});for(const t of process.argv.slice(3)){const t0=Date.now();await p.evaluate(t=>render(t),+t);await p.screenshot({path:`${OUT}/${String(t).padStart(5,'0')}.jpg`,type:'jpeg',quality:88});console.log(t,Date.now()-t0,'ms')}}
else{const a=+process.argv[3],z=+process.argv[4],f=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p',`${__dirname}/part${m}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<z;i++){await p.evaluate(t=>render(t),i/30+.0001);const j=await p.screenshot({type:'jpeg',quality:95});if(!f.stdin.write(j))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close();srv.close()});
