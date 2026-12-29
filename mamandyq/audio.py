"""Voice phrases placed per scene, a synthesised piano and string bed, and sound effects. Times mirror data.js and main.js."""
import os,subprocess,wave
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
SR=48000;LEN=10;W0,W1=4.0,5.9;DUR=56.0;N=int(DUR*SR);r=np.random.default_rng(5)
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/vo_raw.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
A=[(.12,3.88),(8.48,12.5),(16.4,19.75),(22.86,27.15),(30.14,33.6)];B=[(5.0,7.8),(13.0,15.72),(20.16,22.32),(27.42,29.74),(33.95,37.02)];C=(37.4,42.45)
vo=np.zeros(N)
def say(ab,t):
  s=raw[int(ab[0]*SR):int(ab[1]*SR)].copy();k=int(.03*SR);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int(t*SR);s=s[:N-i];vo[i:i+len(s)]+=s
for i in range(5): say(A[i],i*LEN+.45);say(B[i],i*LEN+W1+.15)
say(C,5*LEN+.4)
vo*=.12/np.sqrt(np.mean(vo[np.abs(vo)>.02]**2))
mu=np.zeros((N,2));fx=np.zeros((N,2))
def put(b,t,s,g=1,pan=0):
  i=int(t*SR);s=s[:max(0,N-i)];b[i:i+len(s),0]+=s*g*(1-pan)**.5;b[i:i+len(s),1]+=s*g*(1+pan)**.5
f=lambda m:440*2**((m-69)/12)
def piano(m,d=2.6):
  t=np.arange(int(d*SR))/SR;x=sum(np.sin(2*np.pi*f(m)*k*(1+.0004*k*k)*t)*np.exp(-t*(1.3+.75*k))/k**1.5 for k in range(1,8));return x*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.1)
def pad(m,d):
  t=np.arange(int((d+.8)*SR))/SR;e=np.minimum(1,t/.7)*np.clip((d+.8-t)/.8,0,1);return sum(np.sin(2*np.pi*f(m)*k*c*t+k)/k**1.8 for k in range(1,6) for c in(.998,1.002))*e*.5
def chord(t,d,bass,ns,g,arp=True,hi=0):
  put(mu,t,piano(bass,3),.16*g);[put(mu,t,pad(n,d),.022*g,p) for n,p in zip(ns,(-.4,0,.4))]
  if arp:
    q=[0,1,2,1]
    for k in range(int(d/.25)): put(mu,t+k*.25,piano(ns[q[k%4]]+12*(hi and k%8>3),1.8),(.1 if k%4 else .13)*g,.25*(-1)**k)
for i in range(5):
  o=i*LEN
  chord(o,2,45,(57,60,64),.75);chord(o+2,2,41,(57,60,65),.75);chord(o+4,1,38,(57,62,65),.8);chord(o+5,1,43,(59,62,67),.95)
  chord(o+6,1,48,(60,64,67),1.15,hi=1);chord(o+7,1,43,(59,62,67),1.1,hi=1);chord(o+8,1,45,(60,64,69),1.15,hi=1);chord(o+9,1,41,(60,65,69),1.1,hi=1)
  for t,m in((6,79),(6.75,76),(7,74),(8,76),(8.5,79),(9,81),(9.5,79)): put(mu,o+t,piano(m,2),.1)
o=50
for t,d,b,c in((0,1,48,(60,64,67)),(1,1,43,(59,62,67)),(2,1,45,(60,64,69)),(3,1,41,(60,65,69)),(4,2,48,(60,64,67))): chord(o+t,d,b,c,1.1,t<4,1)
ir=r.normal(0,1,(int(1.6*SR),2))*np.exp(-np.arange(int(1.6*SR))/SR*4)[:,None];L=2**int(np.ceil(np.log2(N+len(ir))))
def verb(x,w):
  y=np.fft.irfft(np.fft.rfft(x,L,axis=0)*np.fft.rfft(ir,L,axis=0),L,axis=0)[:N];return x+y*w*np.sqrt(np.mean(x**2)/max(1e-12,np.mean(y**2)))
tt=lambda d:np.arange(int(d*SR))/SR
def noise(d,k): return np.convolve(r.normal(0,1,int(d*SR)),np.ones(k)/k**.5,'same')
def step(): t=tt(.1);return noise(.1,30)*np.exp(-t*55)*.12+np.sin(2*np.pi*95*t)*np.exp(-t*45)*.25
def whoosh(d=.8): return noise(d,18)*np.sin(np.linspace(0,np.pi,int(d*SR)))**3*.13
def thud(): t=tt(.5);return np.sin(2*np.pi*(62*t+4*(1-np.exp(-t*20))))*np.exp(-t*11)*.55+noise(.5,40)*np.exp(-t*40)*.12
def boing(): t=tt(.22);return np.sin(2*np.pi*(300*t+900*t*t))*np.exp(-t*14)*.16
def bell(m): t=tt(1.6);return sum(np.sin(2*np.pi*f(m)*k*t)*np.exp(-t*(2.5+k)) for k in(1,2.76,5.4))*.055
for i in range(5):
  o=i*LEN
  for k in range(13,19): put(fx,o+k*np.pi/10.5,step(),.8,-.5+.2*(k-13))if W0<=k*np.pi/10.5<=W1 else None
  put(fx,o+(W0+W1)/2-.4,whoosh());put(fx,o+W0+1.33,thud(),.8,-.5);put(fx,o+W0+1.86,thud(),.3,-.5)
  for k,m in enumerate((84,88,91,96)): put(fx,o+W1+.5+k*.09,bell(m),1,.4)
  put(fx,o+W1+2.05,boing(),1,.5);put(fx,o+W1+2.5,boing(),1,.5)
  if i: put(fx,o-.35,whoosh(.7),.9)
put(fx,49.65,whoosh(.7),.9)
for k in range(5): put(fx,50.35+k*.16,boing(),.8,-.6+.3*k)
mu=verb(mu,.45);fx=verb(fx,.2)
env=np.convolve(np.abs(vo),np.ones(SR//3)/(SR//3),'same');mu*=(.075/np.sqrt(np.mean(mu**2)))*(1-.45*np.clip(env/.03,0,1))[:,None]
x=np.tanh(vo[:,None]*1.45+mu+fx);x[-SR:]*=np.linspace(1,0,SR)[:,None]
w=wave.open('audio/mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32000).astype('<i2').tobytes())
