"""Shot 18 sound: silence falls, a twig, each pair of eyes opens on a cold note."""
import pathlib
import sys
import numpy as np
from sound import SR, band, heartbeat, master, put, rng
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from scenes.shot18 import EYES  # noqa: E402

DUR = 3.0
N = int(SR * DUR); t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 120, 480); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (38.9, .8, 1), (55, .7, 1), (77.8, .5, 2)]) / 2.6 * np.linspace(.4, 1.3, N)
fx, far = np.zeros(N), np.zeros(N)
for i, e in enumerate(EYES):
    q = np.arange(int(.5 * SR)) / SR; f = rng.choice([1174.7, 1244.5, 1480, 1661.2]) * (1 if i % 3 else .5)
    put(far, np.sin(2 * np.pi * f * q) * np.exp(-q * 9) * np.minimum(q * 60, 1), e['on'], .05)
for at in (.55, 1.72):                                           # twigs
    q = np.arange(int(.05 * SR)) / SR; c = band(rng.normal(0, 1, len(q)), 900, 6000) * np.exp(-q * 120); put(fx, c / np.abs(c).max(), at, .28)
g = band(rng.normal(0, 1, N), 80, 420) * np.maximum(np.sin(2 * np.pi * 27 * t), 0) ** 4 * np.interp(t, [0, 1.6, 2.8, 3], [0, 0, 1, .8]); fx += g / np.abs(g).max() * .30
heartbeat(fx, (.3, 1.2, 1.95, 2.55), .8)
master(wind * .12 + drone * .26 + fx + far, far * .2 + fx * .1, 'shot18', -18, .03, .03)
