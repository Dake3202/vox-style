"""Shot 08 sound: a trembling breath, then the oath; strings swell under it."""
import numpy as np
from sound import A, SR, band, exhale, heartbeat, load, master, mouth_track, put, rng

DUR = 3.8
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'hero_voice.mp3'), 'atrim=start=2.56:end=4.22,asetpts=PTS-STARTPTS,highpass=f=80,afade=t=in:d=0.02,afade=t=out:st=1.58:d=0.08')      # Енді ешкімді бермеймін.
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.2) / np.tanh(1.2), 1.30)
m = mouth_track(voice, 'shot08', 300, 3200)
wind = band(rng.normal(0, 1, N), 120, 520) * (.55 + .3 * np.sin(t * .9)); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (73.4, .5, 2)]) / 2.2
s = np.zeros(N)
for f, st in ((146.8, 0), (174.6, 0), (220, 1.2), (293.7, 2.2)):
    vib = 2 * np.pi * f * t + 1.8 * np.sin(2 * np.pi * 5 * t + f)
    s += sum(np.sin(j * vib) / j ** 1.6 for j in range(1, 6)) * np.interp(t, [st, st + 1.2, 3.8], [0, 1, 1.2])
s = band(s, 90, 2200); s /= np.abs(s).max()
fx = np.zeros(N); put(fx, exhale(.35), .20, .07); put(fx, exhale(.45), .75, .09); heartbeat(fx, (.4, 1.3, 2.2, 3.1), .8)
duck = 1 - .5 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .09 + drone * .15 + s * .20) * duck + fx * .8, voice * .04 + s * .04, 'shot08', -16, .02, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
