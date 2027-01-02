"""Shot 04 sound: a held breath, one word, a heavy hit."""
import numpy as np
from lips import lips
from sound import SR, band, exhale, growl, heartbeat, hit, master, put, rng, wolf_voice

DUR = 2.2
N = int(SR * DUR); t = np.arange(N) / SR
voice = np.zeros(N); put(voice, wolf_voice('wolf_voice.mp3', 5.86, 6.80), .85)      # Сен.
m = lips('shot04', [('you', .85)], DUR)
wind = band(rng.normal(0, 1, N), 120, 520) * (.55 + .3 * np.sin(t * .9 + 2)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2), (87.3, .3, .4)]) / 2.4
fx = np.zeros(N); put(fx, exhale(.6), .15, .08); put(fx, hit(), .84, .55); put(fx, growl(.7), 1.55, .35)
heartbeat(fx, (.25, .8, 1.35, 1.9), .8)
duck = 1 - .45 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .12 + drone * .22) * duck + fx * .8, fx * 0, 'shot04', -16, .02, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::2]))
