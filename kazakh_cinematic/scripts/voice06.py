"""Shot 06 sound: no words, slow steps dying away in the fog, wind and a lonely low string."""
import numpy as np
from sound import SR, band, exhale, heartbeat, master, put, rng

DUR = 3.0
N = int(SR * DUR); t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 120, 620) * (.6 + .35 * np.sin(t * 1.3)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2)]) / 2.2
vib = 2 * np.pi * 146.8 * t + 1.6 * np.sin(2 * np.pi * 4.8 * t)
cello = band(sum(np.sin(j * vib) / j ** 1.5 for j in range(1, 7)), 90, 1500) * np.interp(t, [0, .5, 1.8, 3], [0, .8, 1, .5]); cello /= np.abs(cello).max()
fx = np.zeros(N); q = np.arange(int(.4 * SR)) / SR
for i, at in enumerate((.10, .41, .72, 1.03, 1.34, 1.65, 1.96, 2.27, 2.58)):
    g = .85 ** i
    put(fx, np.sin(2 * np.pi * (44 * q + 2 * (1 - np.exp(-q * 20)))) * np.exp(-q * 14), at, .40 * g)
    c = band(rng.normal(0, 1, len(q)), 900, 4200) * np.exp(-q * 11) * np.minimum(q * 60, 1); put(fx, c / np.abs(c).max(), at + .01, .07 * g)
put(fx, exhale(.7), 1.5, .07); heartbeat(fx, (.5, 1.5, 2.5), .6)
master(wind * .18 + drone * .20 + cello * .16 + fx * .8, fx * .16 + cello * .05, 'shot06', -19, .02, .05)
