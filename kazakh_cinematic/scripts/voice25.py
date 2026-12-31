"""Shot 25 sound: a leap through grass and the leveret's cry: «Оған тиме!»"""
import numpy as np
from sound import A, SR, band, exhale, heartbeat, load, master, mouth_track, put, rng

DUR = 3.6
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'crowd_voice.mp3'), 'atrim=start=0.08:end=1.22,asetpts=PTS-STARTPTS,highpass=f=120,afade=t=in:d=0.02,afade=t=out:st=1.06:d=0.08')
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.3) / np.tanh(1.3), .95)
m = mouth_track(voice, 'shot25', 300, 3600)
wind = band(rng.normal(0, 1, N), 120, 480); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2)]) / 2.2 * np.interp(t, [0, .9, 2.1, 3.6], [.9, .4, .5, 1.1])
fx = np.zeros(N); q = np.arange(int(.3 * SR)) / SR
for at, g in ((.02, .8), (.62, 1.)):
    c = band(rng.normal(0, 1, len(q)), 1100, 5800) * np.exp(-q * 13) * np.minimum(q * 80, 1); put(fx, c / np.abs(c).max(), at, .16 * g); put(fx, np.sin(2 * np.pi * 82 * q) * np.exp(-q * 22), at, .24 * g)
for k in range(5): put(fx, exhale(.22), 2.2 + .28 * k, .08 - .01 * k)
heartbeat(fx, (.3, 2.15, 2.6, 3.05), 1.)
master(voice * .95 + wind * .12 + drone * .20 + fx * .85, voice * .12 + fx * .08, 'shot25', -16, .02, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
