"""Voice, music and sound effects. Cut and hit times mirror index.html."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np,subprocess,wave
SR=48000;DUR=49.0;N=int(DUR*SR);r=np.random.default_rng(1)
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
v=load('audio/vo.mp3');m=load('../audio/music.mp3');vo=np.zeros(N);i=int(.3*SR);v=v[:N-i];vo[i:i+len(v)]=v*1.58
env=np.convolve(np.abs(vo),np.ones(SR//4)/(SR//4),'same');duck=1-.6*np.clip(env/.03,0,1)
mu=np.zeros(N);p=int(40.8*SR);q=int(24*SR);k=int(.06*SR);f=np.linspace(0,1,k);mu[:p]=m[:p];mu[p-k:p]*=1-f;g=m[q-k:q-k+N-p+k].copy();g[:k]*=f;mu[p-k:]+=g;mu*=.42*duck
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
for t0,n,s,f,df in((6.4,18,.065,700,45),(13.85,18,.055,1500,-45),(32.9,6,.14,420,0),(10.05,12,.06,500,60)):
  for k in range(n): add(t0+k*s,blip(f+k*df))
for k in range(11): add(44.75+k*.055,blip(1900+k%3*120,.03,.12))
for k in range(4): add(31.12+k*.14,blip(2600,.09,.16))
for t in(14.9,33.75,37.0,43.15,47.15): add(t,ding())
x=vo*1.5+mu+fx;x=np.tanh(x*1.05)/1.05;x[-SR:]*=np.linspace(1,0,SR)
w=wave.open('audio/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
