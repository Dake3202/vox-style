"""Shot 05 sound: two bounds in the grass, the young hare's shout, the wolf's answer from above."""
import numpy as np
from sound import A, SR, band, exhale, growl, heartbeat, hit, load, master, mouth_track, put, rng

DUR = 3.6
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'hero_voice.mp3'), 'atrim=start=0.10:end=1.14,asetpts=PTS-STARTPTS,highpass=f=90,afade=t=out:st=0.98:d=0.06')      # Оған тиме!
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.3) / np.tanh(1.3), 1.25)
m = mouth_track(voice, 'shot05', 300, 3200)
wind = band(rng.normal(0, 1, N), 120, 520) * (.55 + .3 * np.sin(t * .9 + 1)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (77.8, .5, 2)]) / 2.2
drone *= np.interp(t, [0, 2.3, 3.2, 3.6], [.5, .5, 1.2, 1])
fx = np.zeros(N); q = np.arange(int(.3 * SR)) / SR
for at, g in ((.42, .7), (.76, .9), (1.10, 1.)):
    c = band(rng.normal(0, 1, len(q)), 1200, 6000) * np.exp(-q * 14) * np.minimum(q * 80, 1); put(fx, c / np.abs(c).max(), at, .10 * g)
    put(fx, np.sin(2 * np.pi * 70 * q) * np.exp(-q * 24), at, .20 * g)
put(fx, exhale(.35), .12, .06); put(fx, hit(), 2.45, .5); put(fx, growl(1.05), 2.5, .60)
heartbeat(fx, (.15, .8, 2.3, 2.75, 3.15), .9)
duck = 1 - .45 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .9 + (wind * .13 + drone * .22) * duck + fx * .8, fx * .10 + voice * .05, 'shot05', -16, .02, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::2]))
