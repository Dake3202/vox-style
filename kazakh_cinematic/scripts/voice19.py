"""Shot 19 sound: soft paws, the pack's rumble, the vixen's sweet voice."""
import numpy as np
from sound import A, SR, band, exhale, load, master, mouth_track, put, rng

DUR = 4.0
N = int(SR * DUR); t = np.arange(N) / SR
voice = np.zeros(N)
for a, b, at in ((.04, 1.32, .85), (1.46, 3.10, 2.28)):          # Қасқыр жоқ па? / Қандай тамаша.
    v = load(str(A / 'fox_voice.mp3'), f'atrim=start={a}:end={b},asetpts=PTS-STARTPTS,highpass=f=100,afade=t=in:d=0.02,afade=t=out:st={b - a - .07:.3f}:d=0.07'); put(voice, v / np.abs(v).max(), at)
m = mouth_track(voice, 'shot19', 300, 3400)
wind = band(rng.normal(0, 1, N), 120, 520); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (77.8, .5, 2)]) / 2.2
fx = np.zeros(N)
for at in (.08, .34, .60, .86, 1.1):
    q = np.arange(int(.2 * SR)) / SR; c = band(rng.normal(0, 1, len(q)), 1100, 5200) * np.exp(-q * 18) * np.minimum(q * 70, 1); put(fx, c / np.abs(c).max(), at, .09)
    put(fx, np.sin(2 * np.pi * 80 * q) * np.exp(-q * 26), at, .12)
g = band(rng.normal(0, 1, N), 90, 520) * np.maximum(np.sin(2 * np.pi * 31 * t), 0) ** 4 * (.6 + .4 * np.sin(2 * np.pi * .45 * t)); fx += g / np.abs(g).max() * .13
put(fx, exhale(.4), 2.18, .06)
duck = 1 - .5 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .12 + drone * .20) * duck + fx * .8, voice * .09 + fx * .06, 'shot19', -16, .03, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
