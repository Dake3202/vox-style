import urllib.request,urllib.parse,json,re,time,sys
for q in sys.argv[1:]:
  p=dict(action="query",format="json",generator="search",gsrsearch="filetype:bitmap "+q,gsrnamespace=6,gsrlimit=14,prop="imageinfo",iiprop="url|size|extmetadata",iiurlwidth=1920)
  r=urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p),headers={"User-Agent":"video-maker/1.0"})
  for t in range(6):
    try: d=json.load(urllib.request.urlopen(r,timeout=20)); break
    except urllib.error.HTTPError as e:
      w=int(e.headers.get("Retry-After") or 8); print("wait",w,file=sys.stderr); time.sleep(min(w,60))
  else: print("FAILED",q); continue
  time.sleep(6)
  print("##",q)
  for g in sorted(d.get("query",{}).get("pages",{}).values(),key=lambda x:x["index"]):
    i=g["imageinfo"][0];m=i["extmetadata"];f=lambda k:re.sub("<[^>]+>","",m.get(k,{}).get("value","")).strip()[:40]
    print(g["title"][5:],"|",i["width"],i["height"],"|",f("LicenseShortName"),"|",f("Artist"),"|",f("DateTimeOriginal")[:12])
