"""Synthesised instruments, reverb and sound effects."""
import numpy as np
SR=48000;r=np.random.default_rng(5)
def put(b,t,s,g=1,pan=0):
  i=int(t*SR);s=s[:max(0,len(b)-i)];b[i:i+len(s),0]+=s*g*(1-pan)**.5;b[i:i+len(s),1]+=s*g*(1+pan)**.5
f=lambda m:440*2**((m-69)/12)
def piano(m,d=2.6):
  t=np.arange(int(d*SR))/SR;x=sum(np.sin(2*np.pi*f(m)*k*(1+.0004*k*k)*t)*np.exp(-t*(1.3+.75*k))/k**1.5 for k in range(1,8));return x*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.1)
def pad(m,d):
  t=np.arange(int((d+.8)*SR))/SR;e=np.minimum(1,t/.7)*np.clip((d+.8-t)/.8,0,1);return sum(np.sin(2*np.pi*f(m)*k*c*t+k)/k**1.8 for k in range(1,6) for c in(.998,1.002))*e*.5
def chord(mu,t,d,bass,ns,g,arp=True,hi=0):
  put(mu,t,piano(bass,3),.16*g);[put(mu,t,pad(n,d),.022*g,p) for n,p in zip(ns,(-.4,0,.4))]
  if arp:
    q=[0,1,2,1]
    for k in range(int(d/.25)): put(mu,t+k*.25,piano(ns[q[k%4]]+12*(hi and k%8>3),1.8),(.1 if k%4 else .13)*g,.25*(-1)**k)
ir=r.normal(0,1,(int(1.6*SR),2))*np.exp(-np.arange(int(1.6*SR))/SR*4)[:,None]
def verb(x,w):
  N=len(x);L=2**int(np.ceil(np.log2(N+len(ir))))
  y=np.fft.irfft(np.fft.rfft(x,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:N];return x+y*w*np.sqrt(np.mean(x**2)/max(1e-12,np.mean(y**2)))
tt=lambda d:np.arange(int(d*SR))/SR
def noise(d,k): return np.convolve(r.normal(0,1,int(d*SR)),np.ones(k)/k**.5,'same')
def step(): t=tt(.1);return noise(.1,30)*np.exp(-t*55)*.12+np.sin(2*np.pi*95*t)*np.exp(-t*45)*.25
def whoosh(d=.8): return noise(d,18)*np.sin(np.linspace(0,np.pi,int(d*SR)))**3*.13
def thud(): t=tt(.5);return np.sin(2*np.pi*(62*t+4*(1-np.exp(-t*20))))*np.exp(-t*11)*.55+noise(.5,40)*np.exp(-t*40)*.12
def boing(): t=tt(.22);return np.sin(2*np.pi*(300*t+900*t*t))*np.exp(-t*14)*.16
def bell(m): t=tt(1.6);return sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(2.5+k)) for k in(1,2.76,5.4))*.055
def smooth(x,n): c=np.concatenate(([0],np.cumsum(np.pad(x,(n//2,n-n//2)))));return (c[n:]-c[:-n])[:len(x)]/n
