"""Voice phrases placed per scene, a synthesised piano and string bed, and sound effects. Times mirror data.js and main.js."""
import os,subprocess,wave
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from synth import *
LEN=10;W0,W1=4.0,5.9;DUR=56.0;N=int(DUR*SR)
raw=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/vo_raw.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
A=[(.12,3.88),(8.48,12.5),(16.4,19.75),(22.86,27.15),(30.14,33.6)];B=[(5.0,7.8),(13.0,15.72),(20.16,22.32),(27.42,29.74),(33.95,37.02)];C=(37.4,42.45)
vo=np.zeros(N)
def say(ab,t):
  s=raw[int(ab[0]*SR):int(ab[1]*SR)].copy();k=int(.03*SR);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int(t*SR);s=s[:N-i];vo[i:i+len(s)]+=s
for i in range(5): say(A[i],i*LEN+.45);say(B[i],i*LEN+W1+.15)
say(C,5*LEN+.4)
vo*=.12/np.sqrt(np.mean(vo[np.abs(vo)>.02]**2))
mu=np.zeros((N,2));fx=np.zeros((N,2))
for i in range(5):
  o=i*LEN
  chord(mu,o,2,45,(57,60,64),.75);chord(mu,o+2,2,41,(57,60,65),.75);chord(mu,o+4,1,38,(57,62,65),.8);chord(mu,o+5,1,43,(59,62,67),.95)
  chord(mu,o+6,1,48,(60,64,67),1.15,hi=1);chord(mu,o+7,1,43,(59,62,67),1.1,hi=1);chord(mu,o+8,1,45,(60,64,69),1.15,hi=1);chord(mu,o+9,1,41,(60,65,69),1.1,hi=1)
  for t,m in((6,79),(6.75,76),(7,74),(8,76),(8.5,79),(9,81),(9.5,79)): put(mu,o+t,piano(m,2),.1)
o=50
for t,d,b,c in((0,1,48,(60,64,67)),(1,1,43,(59,62,67)),(2,1,45,(60,64,69)),(3,1,41,(60,65,69)),(4,2,48,(60,64,67))): chord(mu,o+t,d,b,c,1.1,t<4,1)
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
env=smooth(np.abs(vo),SR//3);mu*=(.075/np.sqrt(np.mean(mu**2)))*(1-.45*np.clip(env/.03,0,1))[:,None]
x=np.tanh(vo[:,None]*1.45+mu+fx);x[-SR:]*=np.linspace(1,0,SR)[:,None]
w=wave.open('audio/mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32000).astype('<i2').tobytes())
