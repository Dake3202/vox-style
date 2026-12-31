"""Shot 10 sound: a silent forest and one firm sentence."""
import numpy as np
from sound import A, SR, band, exhale, heartbeat, load, master, mouth_track, put, rng

DUR = 3.0
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'hero_voice.mp3'), 'atrim=start=4.66:end=6.02,asetpts=PTS-STARTPTS,highpass=f=80,afade=t=in:d=0.02,afade=t=out:st=1.28:d=0.08')      # Бүгін мені ал.
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.2) / np.tanh(1.2), .95)
m = mouth_track(voice, 'shot10', 300, 3200)
wind = band(rng.normal(0, 1, N), 120, 520) * (.55 + .3 * np.sin(t * .9 + 1)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2)]) / 2.2
fx = np.zeros(N); put(fx, exhale(.45), .30, .06); heartbeat(fx, (.2, .95, 1.7, 2.45), .9)
duck = 1 - .5 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .15 + drone * .18) * duck + fx * .8, voice * .06, 'shot10', -16, .02, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
