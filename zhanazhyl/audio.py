"""Voice and ducked music for the 45 s cartoon."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np,subprocess,wave
from timing import CUTS,OFF,END,SC
SR=48000;N=int(END*SR)
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
v=load('audio/vo.mp3');vo=np.zeros(N)
for a,b,o in zip(CUTS,CUTS[1:],OFF):
  s=v[int(a*SR):int(b*SR)].copy();k=int(.008*SR);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int((a+o)*SR);vo[i:i+len(s)]+=s
vo*=.13/np.sqrt(np.mean(vo[np.abs(vo)>.01]**2))
env=np.convolve(np.abs(vo),np.ones(SR//4)/(SR//4),'same');m=load('../audio/music.mp3')
mu=np.zeros(N);n=min(N,len(m));mu[:n]=m[:n]
mu*=.36*(1-.6*np.clip(env/.03,0,1))
# paper swish on every scene change, a soft pop when a number appears
r=np.random.default_rng(1);fx=np.zeros(N)
for s in SC[1:]:
  n=int(.3*SR);y=np.convolve(r.standard_normal(n),np.ones(12)/12,'same')*np.sin(np.linspace(0,np.pi,n))**2;i=int(s*SR);fx[i:i+n]+=y*.16
  n=int(.09*SR);u=np.arange(n)/SR;i=int((s+.3)*SR);fx[i:i+n]+=np.sin(2*np.pi*(420*u+2600*u*u))*np.exp(-u*45)*.16
x=vo*1.5+mu+fx;x=np.tanh(x*1.05)/1.05;k=int(.7*SR);x[-k:]*=np.linspace(1,0,k)
w=wave.open('audio/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
