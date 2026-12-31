"""Music and drawn sound effects for the 35 s collage; there is no voiceover. Cuts and entrances sit on the music's beats."""
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)));os.makedirs('audio',exist_ok=True)
import numpy as np,subprocess,wave
SR=48000;END=35;N=int(END*SR);B=lambda n:.522+.6*n
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../audio/music.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'f4').astype(float)[int(9.6*SR):][:N]   # starts 16 beats in, so the beat grid is unchanged
r=np.random.default_rng(1);fx=np.zeros(N)
def add(t,y): i=int(t*SR);y=y[:N-i];fx[i:i+len(y)]+=y
def tick(t,f=1500): u=np.arange(int(.08*SR))/SR;add(t,np.sin(2*np.pi*f*u)*np.exp(-u*60)*.5)
def pop(t): u=np.arange(int(.09*SR))/SR;add(t,np.sin(2*np.pi*(420*u+2600*u*u))*np.exp(-u*45)*.3)
def swish(t): n=int(.32*SR);add(t,np.convolve(r.standard_normal(n),np.ones(10)/10,'same')*np.sin(np.linspace(0,np.pi,n))**2*.35)
def boom(t):
  u=np.arange(int(1.6*SR))/SR;add(t,np.sin(2*np.pi*(60*u-12*u*u))*np.exp(-u*4)*.7+np.convolve(r.standard_normal(len(u)),np.ones(6)/6,'same')*np.exp(-u*3)*.45)
boom(0)
for n in (6,16,25,33,42,51): swish(B(n))
for n in (1,2,3,4,10,12,13,19,21,29,30,37,38,46,47,48,52,53,54,55): pop(B(n))
for i in range(12): tick(B(18)+i*.3,900)          # twelve chimes, twelve grapes
for i in range(16): tick(B(35)+i*.17,1200+i*50)    # sixteen passes
for k in range(14): u=np.arange(int(.35*SR))/SR;add(B(28)+r.random()*.25*(k>3),np.sin(2*np.pi*(2200+r.random()*4200)*u)*np.exp(-u*22)*.13)   # plate
add(B(28),r.standard_normal(5000)*np.linspace(1,0,5000)**3*.5)
x=np.tanh((m*.75+fx)*1.05)/1.05;k=int(.8*SR);x[-k:]*=np.linspace(1,0,k)
w=wave.open('audio/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x.clip(-1,1)*32000).astype('<i2').tobytes())
