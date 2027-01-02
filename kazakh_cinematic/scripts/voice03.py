"""Shot 03 sound: heavy steps in grass, the wolf's two questions, a low growl as he stops."""
import numpy as np
from lips import lips
from sound import SR, band, growl, heartbeat, master, put, rng, wolf_voice

DUR = 3.8
N = int(SR * DUR); t = np.arange(N) / SR
voice = np.zeros(N)
put(voice, wolf_voice('wolf_voice.mp3', 4.18, 4.72), .80, .92)      # Ал?
put(voice, wolf_voice('wolf_voice.mp3', 4.90, 5.72), 2.25)          # Кім шығады?
m = lips('shot03', [('well', .80), ('who', 2.25)], DUR)
wind = band(rng.normal(0, 1, N), 120, 520) * (.55 + .3 * np.sin(t * .9 + 4)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2), (87.3, .3, .4)]) / 2.4
fx = np.zeros(N); q = np.arange(int(.4 * SR)) / SR
for at, g in ((.10, .8), (.49, .6), (.87, .9), (1.26, .6), (1.64, .8), (2.03, .55), (2.45, .6), (3.0, .5)):
    put(fx, np.sin(2 * np.pi * (44 * q + 2 * (1 - np.exp(-q * 20)))) * np.exp(-q * 14), at, .42 * g)
    c = band(rng.normal(0, 1, len(q)), 1100, 5600) * np.exp(-q * 11) * np.minimum(q * 60, 1); put(fx, c / np.abs(c).max(), at + .01, .085 * g)
put(fx, growl(1.2), 1.15, .22); put(fx, growl(.8), 2.98, .40)
heartbeat(fx, (.3, 1.0, 1.65, 2.2, 2.75, 3.3), .8)
duck = 1 - .45 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .14 + drone * .22) * duck + fx * .8, fx * 0, 'shot03', -16, .02, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
