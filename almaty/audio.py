"""Voice, music and sound effects. Cut and hit times come from cuts.json (see render.js stills)."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np,subprocess,wave
SR=48000;DUR=45.5;N=int(DUR*SR);r=np.random.default_rng(1)
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
v=load('audio/vo.mp3');m=load('../audio/music.mp3');vo=np.zeros(N);i=int(.6*SR);v=v[:N-i];vo[i:i+len(v)]=v*1.58
env=np.convolve(np.abs(vo),np.ones(SR//4)/(SR//4),'same');duck=1-.6*np.clip(env/.03,0,1)
mu=np.zeros(N);p=int(39.62*SR);q=int(24*SR);k=int(.06*SR);f=np.linspace(0,1,k);mu[:p]=m[:p];mu[p-k:p]*=1-f;g=m[q-k:q-k+N-p+k].copy();g[:k]*=f;mu[p-k:]+=g;mu*=.42*duck
fx=np.zeros(N)
def add(t,s):
  i=max(0,int(t*SR));s=s[:max(0,N-i)];fx[i:i+len(s)]+=s
def swish(d,g=.2):
  n=int(d*SR);return np.convolve(r.normal(0,1,n),np.ones(6)/6,'same')*np.sin(np.linspace(0,np.pi,n))**2*g
def thud(g=.4):
  n=int(.14*SR);t=np.arange(n)/SR;return (np.sin(2*np.pi*95*t)*np.exp(-t*38)+r.normal(0,1,n)*np.exp(-t*130)*.35)*g
def blip(f,d=.05,g=.09):
  n=int(d*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*f*t)*np.exp(-t*60)*g
def ding(g=.13):
  n=int(.7*SR);t=np.arange(n)/SR;return sum(np.sin(2*np.pi*f*t)*w for f,w in((1318,1),(2637,.5),(3951,.2)))*np.exp(-t*7)*g
import json;C=json.load(open('cuts.json'))
for k,t in enumerate(C['cuts'][1:]): add(t-.1,swish([.2,.28,.24][k%3]))
for t in C['hits']: add(t,thud())
def crunch(g=.55):
  n=int(.16*SR);t=np.arange(n)/SR;return r.normal(0,1,n)*(r.random(n)>.93)*np.exp(-t*22)*g
def boing(g=.12):
  n=int(.3*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*(260*t+500*t*t))*np.exp(-t*9)*g
for t0,n,s,f,df in((5.8,20,.08,620,40),(7.82,16,.055,700,45),(9.3,12,.05,1500,-60),(18.3,14,.075,900,-25),(29.85,24,.06,500,35),(33.8,20,.075,420,45),(40.0,11,.055,1900,0)):
  for k in range(n): add(t0+k*s,blip(f+k*df))
n=int(2.6*SR);t=np.arange(n)/SR;q=np.convolve(r.normal(0,1,n),np.ones(500)/500,'same');add(20.0,(q*5+np.sin(2*np.pi*42*t)*.22)*np.minimum(1,t*4)*np.minimum(1,(2.6-t)*3)*(.7+.3*np.sin(2*np.pi*11*t))*.8)
for t in(37.05,37.35,37.65): add(t,crunch())
for t in(.33,2.1,11.04,14.35,14.55,23.76,28.05,35.4,42.25): add(t,boing())
for t in(5.0,9.67,25.4,29.1,35.72,42.25): add(t,ding())
x=vo*1.5+mu+fx;x=np.tanh(x*1.05)/1.05;x[-SR:]*=np.linspace(1,0,SR)
w=wave.open('audio/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
