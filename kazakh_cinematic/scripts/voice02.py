"""Shot 02 sound: the elder hare whispers, heartbeats quicken, the wolf passes behind them."""
import numpy as np
from sound import A, SR, band, exhale, growl, heartbeat, load, master, mouth_track, put, rng

DUR, AT = 4.2, .85
N = int(SR * DUR)
v = load(str(A / 'elder_02.mp3'), 'highpass=f=80')
v = np.tanh(v / np.abs(v).max() * 1.3) / np.tanh(1.3)
voice = np.zeros(N); put(voice, v, AT)
m = mouth_track(voice, 'shot02', 300, 3200)
t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 120, 520) * (.55 + .3 * np.sin(t * .9 + 2)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (77.8, .5, 2)]) / 2.2
drone *= np.interp(t, [0, 2, 3.1, 4.2], [.6, .6, 1.1, .6])
fx = np.zeros(N)
heartbeat(fx, (.2, .95, 1.65, 2.3, 2.85, 3.35, 3.8), 1.1)
put(fx, exhale(.45), .15, .07); put(fx, exhale(.4), 3.35, .08)
put(fx, growl(1.3), 2.65, .30)
for at in (2.55, 3.25, 3.9):                                  # slow heavy steps in dry grass
    q = np.arange(int(.35 * SR)) / SR
    put(fx, np.sin(2 * np.pi * 48 * q) * np.exp(-q * 16), at, .35)
    c = band(rng.normal(0, 1, len(q)), 900, 5200) * np.exp(-q * 13); put(fx, c / np.abs(c).max(), at + .02, .07)
bed = wind * .13 + drone * .20
duck = 1 - .4 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .85 + bed * duck + fx * .7, fx * .10, 'shot02', -17, .02, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
