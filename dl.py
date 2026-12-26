"""Download Commons photos: python3 dl.py out[@width]="File name.jpg" ... (sequential, honours Retry-After)"""
import hashlib,urllib.parse,urllib.request,urllib.error,sys,time
for a in sys.argv[1:]:
  out,name=a.split("=",1); out,_,w0=out.partition("@"); W=int(w0 or 1920); n=name.replace(" ","_"); h=hashlib.md5(n.encode()).hexdigest(); q=urllib.parse.quote(n)
  u=f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{W}px-{q}"
  for t in range(12):
    try:
      d=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"video-maker/1.0"}),timeout=20).read(); open(out+".jpg","wb").write(d); print(out,len(d),flush=True); break
    except urllib.error.HTTPError as e: w=max(20,int(e.headers.get("Retry-After") or 10)); print(out,e.code,w,flush=True); time.sleep(w+1)
  time.sleep(12)
