"""Shot 21 sound: the vixen's whisper close to the ear."""
import numpy as np
from sound import A, SR, band, exhale, heartbeat, load, master, mouth_track, put, rng

DUR = 5.0
N = int(SR * DUR); t = np.arange(N) / SR
voice = np.zeros(N)
for a, b, at in ((3.52, 4.96, .62), (5.06, 7.02, 2.62)):          # Біреуін өзің таңда. / Әйтпесе бәрін аламыз.
    v = load(str(A / 'fox_voice.mp3'), f'atrim=start={a}:end={b},asetpts=PTS-STARTPTS,highpass=f=100,afade=t=in:d=0.02,afade=t=out:st={b - a - .07:.3f}:d=0.07'); v /= np.abs(v).max()
    air = band(rng.normal(0, 1, len(v)), 1800, 7000) * np.convolve(np.abs(v), np.ones(960) / 960, 'same')       # breath rides on the voice
    put(voice, v + air / np.abs(air).max() * .12, at)
m = mouth_track(voice, 'shot21', 300, 3400)
wind = band(rng.normal(0, 1, N), 120, 480); wind /= np.abs(wind).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) for f, a, p in [(36.7, 1, 0), (55, .7, 1), (77.8, .5, 2)]) / 2.2
fx = np.zeros(N); put(fx, exhale(.45), .12, .10); put(fx, exhale(.4), 2.18, .10); put(fx, exhale(.3), 4.62, .06)
heartbeat(fx, (.3, .95, 1.6, 2.25, 2.85, 3.45, 4.0, 4.5), 1.0)
duck = 1 - .5 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)
master(voice * .95 + (wind * .10 + drone * .20) * duck + fx * .8, voice * .04, 'shot21', -16, .03, .05)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::3]))
