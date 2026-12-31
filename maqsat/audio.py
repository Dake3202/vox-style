"""Music and drawn sound effects for the 35 s collage; there is no voiceover. Cuts and entrances sit on the music's beats."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('audio',exist_ok=True)
import numpy as np,subprocess,wave
SR=48000;END=35;N=int(END*SR);B=lambda n:.522+.6*n
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../audio/music.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)[:N]
r=np.random.default_rng(1);fx=np.zeros(N)
def add(t,y): i=int(t*SR);y=y[:N-i];fx[i:i+len(y)]+=y
def tick(t,f=1500): u=np.arange(int(.08*SR))/SR;add(t,np.sin(2*np.pi*f*u)*np.exp(-u*60)*.5)
def pop(t): u=np.arange(int(.09*SR))/SR;add(t,np.sin(2*np.pi*(420*u+2600*u*u))*np.exp(-u*45)*.3)
def swish(t): n=int(.32*SR);add(t,np.convolve(r.standard_normal(n),np.ones(10)/10,'same')*np.sin(np.linspace(0,np.pi,n))**2*.35)
def boom(t):
  u=np.arange(int(1.6*SR))/SR;add(t,np.sin(2*np.pi*(60*u-12*u*u))*np.exp(-u*4)*.7+np.convolve(r.standard_normal(len(u)),np.ones(6)/6,'same')*np.exp(-u*3)*.45)
for n in (7,11,20,29,38,47,52): swish(B(n))
for n in (0,1,2,3,8,13,14,15,16,17,18,21,25,35,40,42,44,49,50,53,54): pop(B(n))
for i in range(9): tick(B(31)+i*.18,1100)
boom(B(31)+1.8)
for i in range(11): tick(B(47)+.3+i*.15,1300+i*60)
x=np.tanh((m*.75+fx)*1.05)/1.05;k=int(.8*SR);x[-k:]*=np.linspace(1,0,k)
w=wave.open('audio/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
