import numpy as np,subprocess,wave
SR=48000
def load(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
v=load('audio/vo.mp3'); m=load('audio/music.mp3'); N=int(49.5*SR); vo=np.zeros(N)
cuts=[0,7.55,19.5,26.8,34.3,37.45,99]; off=[.7,1.2,1.7,2.1,2.6,2.9]
for a,b,o in zip(cuts,cuts[1:],off):
  s=v[int(a*SR):int(b*SR)].copy(); k=int(.008*SR); s[:k]*=np.linspace(0,1,k); s[-k:]*=np.linspace(1,0,k); i=int((a+o)*SR); vo[i:i+len(s)]+=s[:N-i]
c=load('audio/cta.mp3'); i=int(44.8*SR); vo[i:i+len(c)]+=c[:N-i]
env=np.convolve(np.abs(vo),np.ones(SR//4)/(SR//4),'same'); duck=1-.6*np.clip(env/.03,0,1)
mu=np.zeros(N); p=int(40.8*SR); q=int(24*SR); k=int(.06*SR); f=np.linspace(0,1,k); mu[:p]=m[:p]; mu[p-k:p]*=1-f; g=m[q-k:q-k+N-p+k].copy(); g[:k]*=f; mu[p-k:]+=g; mu*=.42*duck
r=np.random.default_rng(1); fx=np.zeros(N)
def add(t,s): i=int(t*SR); fx[i:i+len(s)]+=s[:max(0,N-i)]
def swish(d=.32,g=.16):
  n=int(d*SR); x=np.convolve(r.normal(0,1,n),np.ones(6)/6,'same'); return x*np.sin(np.linspace(0,np.pi,n))**2*g
def thud(g=.35):
  n=int(.14*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*95*t)*np.exp(-t*38)+r.normal(0,1,n)*np.exp(-t*130)*.35)*g
C=[2,4,6.2,7,8.75,11.2,13.38,15.75,16.6,17.55,18.45,19.65,21.55,22.85,24.95,29.05,30.95,32.85,34.25,34.95,37,40.45,41.05,41.5,42,42.65,44.7]
H=[.7,1.6,2.7,3.1,7.22,7.54,10,12.36,14.32,14.64,14.95,20.16,22.3,23.75,25.56,27.82,30.02,31.42,33.46,34.4,35.2,35.95,38.58,42.7,43.2,44.95,46.08,46.65,47.75]
def blip(f,d=.05,g=.09):
  n=int(d*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*f*t)*np.exp(-t*60)*g
def ding(g=.13):
  n=int(.7*SR);t=np.arange(n)/SR;return sum(np.sin(2*np.pi*f*t)*w for f,w in((1318,1),(2637,.5),(3951,.2)))*np.exp(-t*7)*g
for k,t in enumerate(C): add(t-.1,swish([.2,.28,.24][k%3],.2))
for t in H: add(t,thud(.4))
for k in range(18): add(4.1+k*.065,blip(700+k*45))
for k in range(20): add(8.85+k*.055,blip(1500-k*45))
for k in range(6): add(22.88+k*.14,blip(420,.06,.2))
for k in range(12): add(37.9+k*.055,blip(500+k*70))
for t in(10.0,23.75,38.58,43.2,47.8): add(t,ding())
for k in range(11): add(45.15+k*.055,blip(1900+k%3*120,.03,.12))
x=vo*1.5+mu+fx; x=np.tanh(x*1.05)/1.05; x[-SR:]*=np.linspace(1,0,SR)
w=wave.open('audio/mixv.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
