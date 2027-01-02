const {chromium}=require('playwright'),{spawn}=require('child_process');
require('fs').mkdirSync(__dirname+'/stills',{recursive:true});
(async()=>{const m=process.argv[2];const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+__dirname+'/index.html');await p.evaluate(async()=>{await Promise.all(['Osw','Int'].map(f=>document.fonts.load('700 40px '+f,'Әғқ')));await Promise.all([...document.images].map(i=>i.decode()))});
if(m=='cover'){await p.evaluate(()=>cover());await p.screenshot({path:__dirname+'/cover.png'})}
else if(m=='stills'){for(const t of process.argv.slice(3)){await p.evaluate(t=>render(t),+t);await p.screenshot({path:`${__dirname}/stills/${String(t).padStart(5,'0')}.jpg`,type:'jpeg',quality:80})}}
else{const a=+process.argv[3],z=+process.argv[4];const f=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',`${__dirname}/part${m}.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=a;i<z;i++){await p.evaluate(t=>render(t),i/30+.001);const j=await p.screenshot({type:'jpeg',quality:93});if(!f.stdin.write(j))await new Promise(r=>f.stdin.once('drain',r))}f.stdin.end();await new Promise(r=>f.on('close',r))}
await b.close()})()
