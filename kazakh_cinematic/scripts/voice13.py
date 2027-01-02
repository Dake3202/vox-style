"""Shot 13 sound: the hanging wolf's line, claws slipping, pebbles, a slow heart."""
import numpy as np
from lips import lips
from sound import SR, band, exhale, heartbeat, master, put, rng, wolf_voice

DUR = 5.0
N = int(SR * DUR); t = np.arange(N) / SR
voice = np.zeros(N)
put(voice, wolf_voice('wolf_voice.mp3', 7.12, 11.55), .35, 1.)          # Ақымақ... Енді қалғандарын кім тоқтатады?
voice /= np.abs(voice).max()
m = lips('shot13', [('fool', .35)], DUR)
wind = band(rng.normal(0, 1, N), 140, 700) * (.6 + .3 * np.sin(t * 1.1 + 1)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (77.8, .5, 2)]) / 2.2
fx = np.zeros(N)
for at, d, g in ((1.62, .22, .20), (4.55, .45, .34)):                   # claws
    q = np.arange(int(d * SR)) / SR; s = band(rng.normal(0, 1, len(q)), 1800, 6500) * (.5 + .5 * np.sign(np.sin(2 * np.pi * 34 * q))) * np.exp(-q * 5); put(fx, s / np.abs(s).max(), at, g)
for at in (1.72, 1.86, 1.95, 2.25, 4.62, 4.70, 4.83):                   # pebbles
    q = np.arange(int(.05 * SR)) / SR; put(fx, np.sin(2 * np.pi * rng.uniform(900, 1900) * q) * np.exp(-q * 110), at, .07)
put(fx, exhale(.35), .02, .08); heartbeat(fx, (.2, 1.1, 2.0, 2.9, 3.8, 4.6), .8)
duck = 1 - .5 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .14 + drone * .22) * duck + fx * .8, fx * 0, 'shot13', -16, .02, .04)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
