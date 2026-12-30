"""Shot analysis of a reference video: cuts, camera drift, luma and palette.

Needs opencv-python-headless.  python scripts/analyze.py VIDEO CONTACT_SHEET.jpg
"""
import sys
import cv2,numpy as np
cap=cv2.VideoCapture(sys.argv[1]);fr=[];t=[]
while 1:
    ok,f=cap.read()
    if not ok:break
    t.append(cap.get(0)/1000);fr.append(cv2.resize(f,(360,270)))
g=[cv2.cvtColor(f,6) for f in fr]
h=[cv2.normalize(cv2.calcHist([cv2.cvtColor(f,40)],[0,1,2],None,[16,6,6],[0,180,0,256,0,256]),None,1,0,cv2.NORM_L1) for f in fr]
cuts=[0]
for i in range(1,len(fr)):
    d=cv2.absdiff(g[i],g[i-1]).mean(); b=cv2.compareHist(h[i],h[i-1],cv2.HISTCMP_BHATTACHARYYA)
    if (d>14 and b>.22) or d>28:
        if i-cuts[-1]>8: cuts.append(i)
cuts.append(len(fr));out=[]
for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
    M=np.eye(3)
    for i in range(a+4,b,4):
        p=cv2.goodFeaturesToTrack(g[i-4],300,.01,6)
        if p is None:continue
        q,s,_=cv2.calcOpticalFlowPyrLK(g[i-4],g[i],p,None);s=s.ravel()==1
        if s.sum()<10:continue
        A,_=cv2.estimateAffinePartial2D(p[s],q[s])
        if A is not None:M=np.vstack([A,[0,0,1]])@M
    c=M@[180,135,1];z=np.hypot(M[0,0],M[1,0])
    px=np.vstack([fr[i].reshape(-1,3)[::23] for i in range(a,b,12)]).astype('f')
    _,l,ce=cv2.kmeans(px,5,None,(3,20,1),2,cv2.KMEANS_PP_CENTERS);n=np.bincount(l.ravel(),minlength=5);o=n.argsort()[::-1]
    pal=' '.join('#%02X%02X%02X'%tuple(int(v) for v in ce[j][::-1]) for j in o)
    out.append((k+1,t[a],(t[b] if b<len(t) else 96)));print(f"{k+1:2} {t[a]:6.2f} {out[-1][2]:6.2f} zoom{z:.2f} dx{(c[0]-180)/360:+.2f} dy{(c[1]-135)/270:+.2f} luma{np.mean([g[i].mean() for i in range(a,b,6)]):.0f} {pal}")
H=[]
for k,(a,b) in enumerate(zip(cuts,cuts[1:])):
    for q in(.15,.5,.88):
        f=fr[int(a+(b-a-1)*q)].copy();cv2.putText(f,f"{k+1} {t[a]:.1f}",(5,20),0,.6,(255,255,255),2);H.append(f)
while len(H)%6:H.append(np.zeros_like(H[0]))
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(H[i:i+6]) for i in range(0,len(H),6)]))
