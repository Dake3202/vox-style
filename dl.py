import hashlib,urllib.parse,urllib.request,sys,time
W=1920
for a in sys.argv[1:]:
  out,name=a.split("=",1); n=name.replace(" ","_"); h=hashlib.md5(n.encode()).hexdigest(); q=urllib.parse.quote(n)
  u=f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{W}px-{q}"
  try:
    d=urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":"video-maker/1.0"}),timeout=20).read(); open(out+".jpg","wb").write(d); print(out,len(d))
  except Exception as e: print(out,e, getattr(e,"headers",{}) and e.headers.get("Retry-After"))
  time.sleep(11)
