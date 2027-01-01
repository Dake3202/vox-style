"""Shots 27 and 28 sound: a child's breath turns hard, the heart speeds up, stone and embers answer with the title."""
import numpy as np
from sound import SR, band, exhale, heartbeat, hit, master, put, rng

N = int(SR * 4.2); t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 120, 480); wind /= np.abs(wind).max()
rise = np.interp(t, [0, 1.3, 4.1, 4.2], [.4, .5, 1.6, 0])
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (38.9, .5, 1), (55, .7, 1), (73.4, .6, 2), (110, .4, 0)]) / 2.6 * rise
sw = band(rng.normal(0, 1, N), 300, 2600); sw = sw / np.abs(sw).max() * np.interp(t, [0, 1.8, 4.12, 4.2], [0, 0, 1, 0]) ** 2
fx = np.zeros(N)
for at, d, g in ((.15, .4, .10), (.75, .35, .10), (1.35, .3, .12), (1.9, .28, .15), (2.4, .26, .17), (2.85, .24, .18), (3.25, .22, .18), (3.6, .2, .18)): put(fx, exhale(d), at, g)
heartbeat(fx, (.2, 1.0, 1.7, 2.3, 2.8, 3.2, 3.55, 3.85), 1.2)
master(wind * .10 + drone * .26 + sw * .22 + fx, fx * .08, 'shot27', -16, .03, .02)

N = int(SR * 3.6); t = np.arange(N) / SR
q = np.arange(int(2.6 * SR)) / SR; fx = np.zeros(N)
put(fx, hit(), 0, .62); put(fx, np.sin(2 * np.pi * (30 * q + 7 * (1 - np.exp(-q * 9)))) * np.exp(-q * 1.6), 0, .6)
c = band(rng.normal(0, 1, len(q)), 200, 3800) * np.exp(-q * 5); put(fx, c / np.abs(c).max(), 0, .30)
crackle = np.zeros(N)
for at in rng.uniform(.3, 3.4, 60):
    r = np.arange(int(.012 * SR)) / SR; put(crackle, rng.normal(0, 1, len(r)) * np.exp(-r * 450), at, rng.uniform(.02, .08))
pad = sum(np.sin(2 * np.pi * f * t + i) / (1 + i * .3) for i, f in enumerate((55, 73.4, 110, 146.8, 174.6))) / 4 * np.interp(t, [0, 1., 2.6, 3.6], [0, 1, .8, 0])
master(fx * .8 + crackle + pad * .30, fx * .3, 'shot28', -16, .0, .5)
