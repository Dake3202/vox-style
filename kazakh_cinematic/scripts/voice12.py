"""Shot 12 sound: paws on hollow wood, the long crack, the snap, debris falling away, claws on stone."""
import pathlib
import sys
import numpy as np
from sound import SR, band, exhale, growl, hit, master, put, reverb, rng
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from scenes.shot12 import BREAK, DUR, GRAB  # noqa: E402

N = int(SR * DUR); t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 200, 1500) * (.7 + .3 * np.sin(t * 4)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(41.2, 1, 0), (61.7, .7, 1), (87.3, .5, 2)]) / 2.2 * np.interp(t, [0, BREAK, BREAK + .1, GRAB, DUR], [.9, 1.2, .35, .5, 1.])
fx = np.zeros(N)


def knock(at, f, g, d=24):
    q = np.arange(int(.25 * SR)) / SR
    x = np.sin(2 * np.pi * f * q) * np.exp(-q * d) + .5 * np.sin(2 * np.pi * f * 2.6 * q) * np.exp(-q * d * 1.8); put(fx, x, at, g)


def splinter(at, g, d=60):
    q = np.arange(int(.10 * SR)) / SR; c = band(rng.normal(0, 1, len(q)), 700, 7000) * np.exp(-q * d); put(fx, c / np.abs(c).max(), at, g)


for k in range(5):
    for o in (0, .05, .42, .46): knock((k + o) / 2.6, 190, .13)
for k in range(1, 4):
    for o in (.02, .11, .50, .59):
        if (k + o) / 1.75 < BREAK: knock((k + o) / 1.75, 74, .48, 18)
for at in (1.55, 1.68, 1.76, 1.83, 1.88, 1.92): splinter(at, .22 + (at - 1.5) * .4)
for k in range(9): splinter(BREAK + .022 * k, .75 * np.exp(-k * .28), 40)
knock(BREAK, 62, .95, 9); put(fx, hit(), BREAK, .8)
for at, g in ((2.35, .3), (2.52, .24), (2.9, .22), (3.25, .15), (3.5, .10)): knock(at, rng.uniform(80, 120), g, 14)
for p in (GRAB, GRAB + .07): knock(p, 58, .7, 20)
q = np.arange(int(.45 * SR)) / SR; s = band(rng.normal(0, 1, len(q)), 1800, 6500) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 38 * q))) * np.exp(-q * 6); put(fx, s / np.abs(s).max(), GRAB + .04, .28)
put(fx, growl(.9), GRAB + .05, .7); put(fx, exhale(.4), 3.55, .09)
master(wind * .12 + drone * .22 + fx * .8, fx * .16, 'shot12', -15, .01, .04)
