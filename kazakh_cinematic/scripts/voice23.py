"""Shot 23 sound: small paws, and under them the wolf's heavy steps; his growl as the shadow bows."""
import numpy as np
from sound import SR, band, growl, heartbeat, hit, master, put, rng

DUR = 4.0
N = int(SR * DUR); t = np.arange(N) / SR
wind = band(rng.normal(0, 1, N), 120, 520); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (38.9, .7, 1), (55, .7, 1), (77.8, .5, 2)]) / 2.6 * np.linspace(.6, 1.3, N)
fx, big = np.zeros(N), np.zeros(N); q = np.arange(int(.4 * SR)) / SR
for k in range(11):
    c = band(rng.normal(0, 1, len(q)), 1300, 5600) * np.exp(-q * 20); put(fx, c / np.abs(c).max(), .1 + k * .263, .05)
for at in (.12, .78, 1.44, 2.10, 2.76):
    put(big, np.sin(2 * np.pi * (42 * q + 2.4 * (1 - np.exp(-q * 20)))) * np.exp(-q * 11), at, .55)
put(big, growl(1.3), 2.6, .75); put(big, hit(), 2.9, .5); heartbeat(fx, (.5, 1.5, 2.5, 3.3), .8)
master(wind * .10 + drone * .24 + fx + big * .8, big * .30, 'shot23', -17, .03, .05)
