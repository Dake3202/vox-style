"""Shot 20 sound: a caught breath and a racing heart."""
import numpy as np
from sound import SR, band, exhale, heartbeat, hit, master, put, rng

DUR = 2.0
N = int(SR * DUR); t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 120, 480); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (38.9, .8, 1), (55, .7, 1), (77.8, .5, 2)]) / 2.6 * np.linspace(.7, 1.3, N)
high = np.sin(2 * np.pi * 1244.5 * t + 2 * np.sin(2 * np.pi * 5 * t)) * np.interp(t, [0, .3, 1.4, 2], [0, .5, 1, .7]) * .035
fx = np.zeros(N); put(fx, exhale(.32), .28, .20); put(fx, exhale(.25), 1.0, .10); put(fx, exhale(.25), 1.5, .10); put(fx, hit(), .28, .5)
heartbeat(fx, (.1, .5, .88, 1.24, 1.60), 1.2)
master(wind * .12 + drone * .24 + high + fx, fx * .1 + high, 'shot20', -18, .02, .04)
