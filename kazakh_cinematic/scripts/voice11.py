"""Shot 11 sound: galloping paws, rushing air, snapping jaws, pounding drums."""
import pathlib
import sys
import numpy as np
from sound import SR, band, growl, hit, master, put, rng
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from rigs.gait import GAITS  # noqa: E402
from scenes.shot11 import DUR, SNAPS, pose  # noqa: E402

N = int(SR * DUR); t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 250, 1800) * (.7 + .3 * np.sin(t * 5)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(41.2, 1, 0), (61.7, .7, 1), (87.3, .5, 2)]) / 2.2 * np.linspace(.8, 1.2, N)
fx = np.zeros(N)


def step(at, f, g, crunch):
    q = np.arange(int(.22 * SR)) / SR
    if at < DUR - .02:
        put(fx, np.sin(2 * np.pi * f * q) * np.exp(-q * 26), at, g)
        c = band(rng.normal(0, 1, len(q)), 900, 5500) * np.exp(-q * 22); put(fx, c / np.abs(c).max(), at, crunch)


def strikes(who, gait):
    """Moments when a paw of this animal touches down in the animation."""
    q = np.arange(0, DUR, .002); w = np.array([pose(x)[who]['walk'] for x in q]); G = GAITS[gait]
    for land in (*G['front']['land'], *G['hind']['land']):
        yield from q[1:][np.diff(np.floor(w - land)) > 0]


for at in strikes('hare', 'run'):
    step(at, 95, .16, .06)
for at in strikes('wolf', 'gallop'):
    step(at, 50, .46, .09)
for s in SNAPS:                                          # teeth clash
    q = np.arange(int(.05 * SR)) / SR; c = band(rng.normal(0, 1, len(q)), 1200, 7000) * np.exp(-q * 120); put(fx, c / np.abs(c).max(), s, .55)
    put(fx, growl(.7), s - .35, .55)
for b in np.arange(0, DUR, .375):                        # drum pulse
    q = np.arange(int(.3 * SR)) / SR; put(fx, np.sin(2 * np.pi * (58 * q + 2.2 * (1 - np.exp(-q * 30)))) * np.exp(-q * 11), b, .42 if round(b / .375) % 4 == 0 else .24)
put(fx, hit(), 0, .4)
master(wind * .13 + drone * .20 + fx * .8, fx * .07, 'shot11', -15, .01, .04)
