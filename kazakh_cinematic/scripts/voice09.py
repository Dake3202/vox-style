"""Shot 09 sound: teeth cracking wood in a fast rhythm."""
import pathlib
import sys
import numpy as np
from sound import SR, band, heartbeat, master, put, rng
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from scenes.shot09 import BITES  # noqa: E402

DUR = 2.0
N = int(SR * DUR); t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 120, 620) * (.6 + .3 * np.sin(t * 1.3)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (77.8, .5, 2)]) / 2.2 * np.linspace(.6, 1.1, N)
fx = np.zeros(N)
for b in BITES:
    for k in range(5):                                           # a bite is a cluster of short splitting clicks
        q = np.arange(int(.06 * SR)) / SR; at = b + .018 * k + rng.uniform(0, .008)
        c = band(rng.normal(0, 1, len(q)), 500, 6500) * np.exp(-q * rng.uniform(70, 130)); put(fx, c / np.abs(c).max(), at, .34 * rng.uniform(.5, 1))
    q = np.arange(int(.12 * SR)) / SR; put(fx, np.sin(2 * np.pi * 210 * q) * np.exp(-q * 45), b, .30)
heartbeat(fx, (.1, .6, 1.1, 1.6), .7)
master(wind * .13 + drone * .20 + fx * .8, fx * .14, 'shot09', -17, .02, .05)
