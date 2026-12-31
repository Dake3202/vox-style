"""Shot 22 sound: soft steps along the row and the narrator: «Ай толғанда қояндар қайтадан қатарға тұрды.»"""
import numpy as np
from sound import A, SR, band, heartbeat, load, master, put, rng

DUR = 4.0
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'narrator_voice.mp3'), 'atrim=start=3.20:end=6.62,asetpts=PTS-STARTPTS,highpass=f=70,afade=t=in:d=0.02,afade=t=out:st=3.32:d=0.08')
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.2) / np.tanh(1.2), .35)
wind = band(rng.normal(0, 1, N), 120, 520) * (.55 + .3 * np.sin(t * .9 + 1)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2), (87.3, .3, .4)]) / 2.4
fx = np.zeros(N); q = np.arange(int(.25 * SR)) / SR
for k in range(20):                                              # 1.25 strides a second, four feet
    c = band(rng.normal(0, 1, len(q)), 1100, 5400) * np.exp(-q * 18) * np.minimum(q * 70, 1); put(fx, c / np.abs(c).max(), .05 + k * .2, .055 + .02 * (k % 2)); put(fx, np.sin(2 * np.pi * 78 * q) * np.exp(-q * 24), .05 + k * .2, .09)
heartbeat(fx, (.3, 1.05, 1.8, 2.55, 3.3), .8)
duck = 1 - .4 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .13 + drone * .20) * duck + fx * .8, voice * .07 + fx * .05, 'shot22', -16, .03, .05)
