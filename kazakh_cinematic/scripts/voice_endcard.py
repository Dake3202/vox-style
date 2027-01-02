"""End card sound: the wolf orders the viewer to follow, then the button clicks."""
import numpy as np
from lips import lips
from sound import SR, band, growl, hit, master, put, rng, wolf_voice

DUR, AT, TAP = 5.25, .55, 3.80
N = int(SR * DUR); t = np.arange(N) / SR
voice = np.zeros(N); put(voice, wolf_voice('wolf_endcard.mp3', 0, 3.12), AT)
m = lips('endcard', [('follow', AT)], DUR)
wind = band(rng.normal(0, 1, N), 120, 520) * (.55 + .3 * np.sin(t * .9)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2), (110, .16, 1.3)]) / 2.4
q = np.arange(int(.12 * SR)) / SR
fx = np.zeros(N); put(fx, hit(), .05, .4); put(fx, growl(1.1), 4.0, .35)
put(fx, np.sin(2 * np.pi * 1150 * q) * np.exp(-q * 85) + .5 * np.sin(2 * np.pi * 420 * q) * np.exp(-q * 55), TAP, .35)
duck = 1 - .45 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .13 + drone * .20) * duck + fx * .8, fx * 0, 'endcard', -15, .1, .4)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::4]))
