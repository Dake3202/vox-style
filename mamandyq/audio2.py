"""15 s stereo mixes: one per profession of the second set, or the parents video with `audio2.py family`. Times mirror data.js."""
import os,sys,subprocess,wave
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from synth import *
LEN=15;W0,W1,HOPE,THANKS=5.8,7.7,2.9,12.1;N=LEN*SR
def load(f,tempo): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-af',f'atempo={tempo}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
A=[(.1,5.45),(10.27,16.1),(21.3,27.7),(32.58,38.66),(43.55,50.03)];B=[(5.78,10.1),(16.34,20.95),(27.71,32.4),(38.67,43.53),(50.04,54.82)];C=(54.83,57.9)
def cut(raw,ab,q):
  s=raw[int(ab[0]/q*SR):int(ab[1]/q*SR)];on=np.where(np.convolve(np.abs(s),np.ones(960)/960,'same')>.006)[0];s=s[max(0,on[0]-1500):on[-1]+3500].copy();k=int(.02*SR);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);return s
def mix(raw,q,a,b,c,out,HOPE=HOPE,THANKS=THANKS,follow=None):
  vo=np.zeros(N);end=0
  for ab,t in((a,.35),(b,W1),(c,THANKS)):
    s=cut(raw,ab,q);t=max(t,end+.12);print(out,round(t,2),round(t+len(s)/SR,2));end=t+len(s)/SR;j=int(t*SR);s=s[:N-j];vo[j:j+len(s)]+=s
  if follow is not None: j=int(13.0*SR) if end<13 else int((end+.08)*SR);s=cut(follow,(0,9),1);print('follow',round(j/SR,2),round(j/SR+len(s)/SR,2));s=s[:N-j];vo[j:j+len(s)]+=s
  vo*=.12/np.sqrt(np.mean(vo[np.abs(vo)>.02]**2))
  mu=np.zeros((N,2));fx=np.zeros((N,2))
  for t,d,b,c,g,h in((0,2,45,(57,60,64),.75,0),(2,2,41,(57,60,65),.75,0),(4,1,38,(57,62,65),.8,0),(5,1,40,(56,59,64),.8,0),(6,.75,38,(57,62,65),.9,0),(6.75,1,43,(59,62,67),1,0),
    (7.75,1.25,48,(60,64,67),1.1,1),(9,1.25,43,(59,62,67),1.05,1),(10.25,1.25,45,(60,64,69),1.1,1),(11.5,1,41,(60,65,69),1.1,1),(12.5,1,43,(59,62,67),1.1,1),(13.5,1.5,48,(60,64,67),1.1,0)): chord(mu,t,d,b,c,g,hi=h)
  for t,m in((7.75,79),(8.5,76),(9,74),(9.75,71),(10.25,76),(11,79),(11.5,81),(12,79),(12.5,83),(13,81),(13.5,84)): put(mu,t,piano(m,2),.1)
  for k in range(40):
    t=k*np.pi/10.5
    if W0+.1<=t<=W1: put(fx,t,step(),.8,-.5+(t-W0)/(W1-W0))
  put(fx,(W0+W1)/2-.4,whoosh());put(fx,W0+1.33,thud(),.8,-.5);put(fx,W0+1.86,thud(),.3,-.5)
  for t0 in(W1+.5,THANKS):
    for k,m in enumerate((84,88,91,96)): put(fx,t0+k*.09,bell(m),1,.4)
  for t in(W1+HOPE,W1+HOPE+.45,THANKS+.1,THANKS+.55): put(fx,t,boing(),.9,.5)
  mu=verb(mu,.45);fx=verb(fx,.2)
  env=smooth(np.abs(vo),SR//3);mu*=(.075/np.sqrt(np.mean(mu**2)))*(1-.45*np.clip(env/.03,0,1))[:,None]
  x=np.tanh(vo[:,None]*1.45+mu+fx);k=int(.3*SR);x[-k:]*=np.linspace(1,0,k)[:,None]
  w=wave.open(f'audio/{out}.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32000).astype('<i2').tobytes())
if sys.argv[1:]==['family']: mix(load('audio/vo3_raw.mp3',1.1),1.1,(.1,5.4),(5.7,10.2),(10.7,13.68),'mix3',2.5,11.1,load('audio/vo_follow.mp3',1.1) if os.path.exists('audio/vo_follow.mp3') else None)
else:
  raw=load('audio/vo2_raw.mp3',1.08)
  for i in range(5): mix(raw,1.08,A[i],B[i],C,f'mix2_{i}')
