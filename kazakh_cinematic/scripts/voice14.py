"""Shot 14 sound: a falling howl swallowed by the gorge, then only wind."""
import numpy as np
from sound import SR, band, env, growl, heartbeat, master, put, rng

DUR = 2.0
N = int(SR * DUR); t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 160, 1100) * np.interp(t, [0, 1.2, 2], [1, .7, .45]); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2)]) / 2.2
q = np.arange(int(1.5 * SR)) / SR
f = 330 * np.exp(-q * .75) * (1 + .012 * np.sin(2 * np.pi * 6 * q))                  # pitch drops with distance
ph = 2 * np.pi * np.cumsum(f) / SR
howl = sum(np.sin(k * ph) / k ** 1.3 for k in range(1, 7)) + .5 * band(rng.normal(0, 1, len(q)), 300, 1500)
howl = howl / np.abs(howl).max() * env(q, 0, .08, .35, 1.5) ** 1.4
fx = np.zeros(N); put(fx, howl, .02, .42); put(fx, growl(.7), 0, .5); heartbeat(fx, (.35, 1.45), .8)
master(wind * .18 + drone * .20 + fx * .7, fx * .34, 'shot14', -17, .02, .05)
