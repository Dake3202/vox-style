"""Textures, maps, caption timings and mouth envelope for the Almaty video. Run from any directory."""
import os,json,math,subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))
src=open('../prep.py').read()
exec(src[:src.index("paper(1920")])
for c,m,a in(((240,233,218),'paperv',7),((255,214,10),'yellowv',5),((28,62,110),'bluev',6)): paper(1080,1920,c,m,a)
i=src.index('KX,KY'); s=src[i:].replace("open('data/","open('../data/")
exec(s)
# world map, simplified
d=[]
for F in json.load(open('../data/ne_50m_admin_0_countries.geojson'))['features']:
  if F['properties']['ADMIN']=='Antarctica': continue
  g=F['geometry']
  for p in(g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]):
    r=p[0]; xs=[c[0] for c in r]; ys=[c[1] for c in r]
    if (max(xs)-min(xs))*(max(ys)-min(ys))<6: continue
    r=r[::max(1,len(r)//160)]
    d.append('M'+'L'.join('%.0f,%.0f'%((c[0]+180)*3,(75-c[1])*4) for c in r)+'Z')
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/vo.mp3','-ac','1','-ar','24000','-f','f32le','-'],capture_output=True,check=True).stdout,'f4')
e=[float(np.sqrt(np.mean(v[k:k+800]**2))) for k in range(0,len(v)-800,800)]
m=np.percentile(e,95); e=[0]*18+[round(min(1,x/m),2) for x in e]
W="""Сәлем! .14 .8|Мен .96 1.28|алмамын, 1.52 2.2|Ал 2.48 2.64|бұл 2.72 2.88|менің 3.28 3.52|қалам 3.57 4|Алматы! 4.08 5|Ғалымдар 5.2 5.68|геномымды 5.76 6.24|зерттеді: 6.32 6.95|әлемдегі 7.2 7.76|бақ 7.84 8|алмаларының, 8.04 8.64|арғы 8.72 9.01|атасы 9.07 9.44|осы 9.56 9.76|Тянь-Шань 9.84 10.4|тауларында 10.44 10.88|өскен. 10.96 11.5|Яғни 11.76 12.1|сенің 12.36 12.56|тоңазытқышыңдағы 12.64 13.52|алма 13.6 13.92|да 14 14.08|менің 14.48 14.64|туысым! 14.72 15.3|Қаланың 15.56 16|бұрынғы 16.03 16.32|аты 16.4 16.64|Верный. 16.93 17.5|1887 17.71 19.04|жылғы, 19.12 19.36|жер 19.44 19.6|сілкінісі, 19.68 20.16|оны 20.24 20.56|түгелге 20.59 21.04|жуық 21.12 21.36|қиратты. 21.4 22.1|Бірақ 22.28 22.64|қала, 22.8 23.12|қайта 23.2 23.52|тұрды! 23.6 24.1|68 24.28 24.96|жыл 24.99 25.2|елорда, 25.32 25.68|болды. 25.76 26.15|Кейін 26.28 26.64|елорда, 26.76 27.12|көшті, 27.16 27.6|ал 27.84 28|алма 28.12 28.32|қалды! 28.4 28.95|Қазір 29.16 29.44|мұнда, 29.48 29.84|2 29.92 30.08|миллионнан 30.16 30.56|астам 30.64 30.88|адам 30.96 31.2|тұрады. 31.23 31.7|Ал 31.92 32.08|Медеу, 32.16 32.52|мұз 32.56 32.72|айдыны, 32.8 33.12|1691 33.2 34.72|метр 34.8 35.04|биікте 35.12 35.44|тұр! 35.48 35.9|Енді 36.08 36.4|алма 36.48 36.8|жегенде, 36.88 37.4|Алматыны 37.56 38.08|есіңе 38.2 38.44|ал. 38.48 38.9"""
L=[[w.split(' ')[0],round(float(w.split(' ')[1])+.6,2),round(float(w.split(' ')[2])+.6,2)] for w in W.split('|')]
ch=[];c=[]
for i,w in enumerate(L):
  c.append(w); n=L[i+1] if i+1<len(L) else None
  if len(c)==3 or not n or w[0][-1] in '!:.,' or sum(len(x[0]) for x in c)+len(n[0])>21: ch.append(c); c=[]
for q in ch: q[-1][0]=q[-1][0].rstrip('.,')
open('data.js','w').write('window.WORLD='+json.dumps(''.join(d))+';window.ENV='+json.dumps(e)+';window.CAP='+json.dumps(ch,ensure_ascii=False))
print(len(''.join(d)),' / '.join(' '.join(w[0] for w in c) for c in ch))
