"""Shot 24 sound: silence, then one word: «Сен»."""
import numpy as np
from sound import A, SR, band, exhale, heartbeat, hit, load, master, mouth_track, put, rng

DUR = 2.4
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'hero_voice.mp3'), 'atrim=start=6.34:end=7.16,asetpts=PTS-STARTPTS,highpass=f=80,afade=t=in:d=0.02,afade=t=out:st=0.74:d=0.08')
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.2) / np.tanh(1.2), 1.02)
m = mouth_track(voice, 'shot24', 300, 3200)
wind = band(rng.normal(0, 1, N), 120, 480); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (77.8, .5, 2)]) / 2.2
fx = np.zeros(N); put(fx, exhale(.45), .45, .07); put(fx, hit(), 1.12, .55); put(fx, exhale(.25), 1.85, .10); heartbeat(fx, (.15, .85, 1.95), .9)
master(voice * .95 + wind * .13 + drone * .18 + fx * .8, voice * .07 + fx * .05, 'shot24', -17, .03, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
