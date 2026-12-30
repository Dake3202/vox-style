"""End card sound: narrator's call to follow, over wind and a warm low chord."""
import numpy as np
from sound import A, SR, band, load, master, put, rng

DUR, AT = 4.5, .75
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'endcard_voice.mp3'), 'highpass=f=70')
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.2) / np.tanh(1.2), AT)
wind = band(rng.normal(0, 1, N), 120, 520) * (.6 + .3 * np.sin(t * .9)); wind /= np.abs(wind).max()
chord = sum(a * np.sin(2 * np.pi * f * t + p) * (1 + .12 * np.sin(2 * np.pi * .3 * t + p)) for f, a, p in
            [(73.4, 1, 0), (110, .6, 1), (146.8, .4, 2), (174.6, .25, .5), (220, .12, 1.4)]) / 2.4
bed = wind * .10 + chord * np.interp(t, [0, 1, 3.6, 4.5], [0, 1, 1, 0]) * .20
master(voice * .9 + bed, bed * .1, 'endcard', -16, .2, .5)
