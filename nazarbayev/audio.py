"""Voice and ducked music for the 50 s video."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np,subprocess,wave
from timing import CUTS,OFF,END
SR=48000;N=int(END*SR)
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
v=load('audio/vo.mp3');vo=np.zeros(N)
for a,b,o in zip(CUTS,CUTS[1:],OFF):
  s=v[int(a*SR):int(b*SR)].copy();k=int(.008*SR);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int((a+o)*SR);vo[i:i+len(s)]+=s
vo*=.13/np.sqrt(np.mean(vo[np.abs(vo)>.01]**2))
env=np.convolve(np.abs(vo),np.ones(SR//4)/(SR//4),'same');m=load('../audio/music.mp3')
# the track is 45 s: at 40.8 s jump back to the 24 s mark, crossfaded
mu=np.zeros(N);p=int(40.8*SR);q=int(24*SR);k=int(.06*SR);f=np.linspace(0,1,k);mu[:p]=m[:p];mu[p-k:p]*=1-f;g=m[q-k:q-k+N-p+k].copy();g[:k]*=f;mu[p-k:]+=g
mu*=.36*(1-.6*np.clip(env/.03,0,1))
x=vo*1.5+mu;x=np.tanh(x*1.05)/1.05;k=int(.7*SR);x[-k:]*=np.linspace(1,0,k)
w=wave.open('audio/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
