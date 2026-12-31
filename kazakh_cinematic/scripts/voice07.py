"""Shot 07 sound: the old hare's tired advice over quiet wind."""
import numpy as np
from sound import A, SR, band, exhale, load, master, mouth_track, put, rng

DUR = 4.0
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'old_voice.mp3'), 'highpass=f=80')
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.2) / np.tanh(1.2), .70)
m = mouth_track(voice, 'shot07', 300, 3000)
wind = band(rng.normal(0, 1, N), 120, 520) * (.55 + .3 * np.sin(t * .9 + 3)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2)]) / 2.2
vib = 2 * np.pi * 146.8 * t + 1.6 * np.sin(2 * np.pi * 4.8 * t); hi = 2 * np.pi * 174.6 * t + 1.8 * np.sin(2 * np.pi * 5 * t)
cello = band(sum((np.sin(j * vib) + .7 * np.sin(j * hi)) / j ** 1.5 for j in range(1, 7)), 90, 1500) * np.interp(t, [0, .6, 3, 4], [.5, .6, 1, .8]); cello /= np.abs(cello).max()
fx = np.zeros(N); put(fx, exhale(.5), .12, .08); put(fx, exhale(.8), 3.15, .10)
duck = 1 - .5 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .12 + drone * .15 + cello * .13) * duck + fx * .8, voice * .04 + cello * .03, 'shot07', -17, .02, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
