"""Places the voice turns (audio/voice.mp3) at the times in timing.py over ducked music and drawn effects."""
import os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)));sys.dont_write_bytecode=True
import numpy as np,subprocess,wave
from timing import END,TURNS,T,SC
SR=48000;N=int(END*SR)
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
m=load('../audio/music.mp3')[int(9.6*SR):][:N];vo=load('audio/voice.mp3');v=np.zeros(N)
for (a,d),t in zip(TURNS,T):
  a,d,t=(a-.03,d+.03,t-.03) if a else (a,d,t)   # words start right on the turn boundary
  s=vo[int(a*SR):int((a+d)*SR)].copy();f=int(.008*SR);s[:f]*=np.linspace(0,1,f);s[-f:]*=np.linspace(1,0,f)
  i=int(t*SR);s=s[:N-i];v[i:i+len(s)]+=s
v*=.14/np.sqrt((v[np.abs(v)>.01]**2).mean())
w=int(.25*SR);env=np.convolve(np.abs(v)>.01,np.ones(w)/w,'same');m*=.42*(1-.68*np.clip(env*2,0,1))
r=np.random.default_rng(1);fx=np.zeros(N)
def add(t,y): i=int(t*SR);y=y[:N-i];fx[i:i+len(y)]+=y
def swish(t): n=int(.32*SR);add(t,np.convolve(r.standard_normal(n),np.ones(10)/10,'same')*np.sin(np.linspace(0,np.pi,n))**2*.22)
def pop(t): u=np.arange(int(.09*SR))/SR;add(t,np.sin(2*np.pi*(420*u+2600*u*u))*np.exp(-u*45)*.16)
def tick(t,f): u=np.arange(int(.07*SR))/SR;add(t,np.sin(2*np.pi*f*u)*np.exp(-u*60)*.13)
def chime(t):
  for k,f in enumerate((784,988,1175)): u=np.arange(int(.9*SR))/SR;add(t+k*.16,np.sin(2*np.pi*f*u)*np.exp(-u*5)*.11)   # platform chime
for t in SC[1:]: swish(t)
for t in (T[1],T[3],T[4]+1,T[5],T[6]+2.3,T[8]+1.1,T[9]+1.6,SC[6]+.7,T[10]+1.8): pop(t)
for i in range(12): tick(SC[3]+.3+2.3*(i+1)/12,900+i*60)
chime(0);chime(SC[3]);chime(T[8]+1.9)
x=np.tanh((m+v+fx)*1.3)/1.3;k=int(.7*SR);x[-k:]*=np.linspace(1,0,k)
o=wave.open('audio/mix.wav','wb');o.setnchannels(1);o.setsampwidth(2);o.setframerate(SR);o.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
