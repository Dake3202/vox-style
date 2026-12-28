"""Voice re-timed phrase by phrase, music and sound effects. All times come from timing.json."""
import os,json,subprocess,wave
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import numpy as np
T=json.load(open('timing.json'));SR=48000;DUR=T['dur'];N=int(DUR*SR);r=np.random.default_rng(5)
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)
v=load('audio/vo_raw.mp3');vo=np.zeros(N)
for a,b,p in T['phrases']:
  s=v[int(a*SR):int(b*SR)].copy();k=int(.012*SR);s[:k]*=np.linspace(0,1,k);s[-k:]*=np.linspace(1,0,k);i=int(p*SR);vo[i:i+len(s)]+=s
act=np.abs(vo)>.02;vo*=.12/np.sqrt(np.mean(vo[act]**2))
env=np.convolve(np.abs(vo),np.ones(SR//3)/(SR//3),'same');duck=1-.5*np.clip(env/.03,0,1)
m=load('../audio/music.mp3')[:N];mu=np.zeros(N);mu[:len(m)]=m;mu*=.055/max(1e-6,np.sqrt(np.mean(m**2)))*duck
fx=np.zeros(N)
def add(t,s):
  i=max(0,int(t*SR));s=s[:max(0,N-i)];fx[i:i+len(s)]+=s
def whoosh(d=.45,g=.3):
  n=int(d*SR);x=np.convolve(r.normal(0,1,n),np.ones(24)/24,'same');return x*np.sin(np.linspace(0,np.pi,n))**3*g
def boom(g=.4):
  n=int(1.1*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*(46*t+9*(1-np.exp(-t*9))))*np.exp(-t*4)*g
def click(g=.16):
  n=int(.03*SR);t=np.arange(n)/SR;return r.normal(0,1,n)*np.exp(-t*220)*g
def bell(f,g=.12):
  n=int(.8*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*f*t)*np.exp(-t*7)*g
for c in T['cuts'][1:]: add(c-.24,whoosh())
for t in T['booms']: add(t,boom())
for t in T['clicks']: add(t,click())
add(T['chime'],bell(880));add(T['chime']+.1,bell(1318.5))
x=np.tanh((vo*1.5+mu+fx)*1.05)/1.05;k=int(.8*SR);x[-k:]*=np.linspace(1,0,k)
w=wave.open('audio/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
