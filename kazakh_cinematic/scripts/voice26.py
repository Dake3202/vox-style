"""Shot 26 sound: the leader's realisation, close and quiet."""
import numpy as np
from sound import A, SR, band, exhale, heartbeat, load, master, mouth_track, put, rng

DUR = 5.0
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'hero_voice.mp3'), 'atrim=start=7.44:end=10.92,asetpts=PTS-STARTPTS,highpass=f=80,afade=t=in:d=0.02,afade=t=out:st=3.38:d=0.09')
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.2) / np.tanh(1.2), .72)
m = mouth_track(voice, 'shot26', 300, 3200)
wind = band(rng.normal(0, 1, N), 120, 480); wind /= np.abs(wind).max()
pad = sum(np.sin(2 * np.pi * f * t + i + .5 * np.sin(2 * np.pi * .3 * t + i)) / (1 + i * .3) for i, f in enumerate((73.4, 110, 146.8, 174.6, 220))) / 4 * np.linspace(.5, 1.2, N)
fx = np.zeros(N); put(fx, exhale(.45), .16, .09); put(fx, exhale(.5), 4.35, .09); heartbeat(fx, (.4, 1.4, 2.4, 3.4, 4.4), .8)
duck = 1 - .4 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .10 + pad * .20) * duck + fx * .8, voice * .06 + pad * .05, 'shot26', -16, .03, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
