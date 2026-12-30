"""Voice post-processing, mouth track and final sound mix for shot 01 (numpy + ffmpeg only)."""
import numpy as np
from sound import A, FPS, SR, band, env, exhale, growl, heartbeat, hit, load, master, mouth_track, put, rng  # noqa: F401

DUR, AT = 8.0, 1.85
N = int(SR * DUR)

# voice: first line of the designed wolf voice, 1.5 semitones down, kept dry and close
k = .917
v = load(str(A / 'wolf_voice.mp3'), f'atrim=start=0:end=3.95,afade=t=out:st=3.85:d=0.1,aresample=44100,asetrate={round(44100 * k)},aresample={SR},atempo={1 / k:.5f}')
low = band(v, 70, 260)
v = v / np.abs(v).max() + low / np.abs(low).max() * .30
v = np.tanh(v * 1.2) / np.tanh(1.2)

line = np.zeros(N); put(line, v, AT)
m = mouth_track(line, 'shot01')

t = np.arange(N) / SR
noise = lambda: rng.normal(0, 1, N)
wind = band(noise(), 120, 520) * (.55 + .3 * np.sin(t * .9) + .15 * np.sin(t * 2.3 + 1)); wind /= np.abs(wind).max()
air = band(noise(), 1500, 5000) * (.5 + .5 * np.sin(t * .7 + 2) ** 2); air /= np.abs(air).max()
drone = sum(a * np.sin(2 * np.pi * f * t + p) * (1 + .15 * np.sin(2 * np.pi * r * t)) for f, a, p, r in
            [(36.7, 1, 0, .13), (55, .7, 1, .19), (73.4, .5, 2, .11), (87.3, .28, .4, .23), (110, .16, 1.3, .17)]) / 2.6
drone *= np.interp(t, [0, 2, 6.2, 7.2, 8], [.35, .7, .8, 1, .5])
# bowed high strings, minor second that tightens on the question
strings = np.zeros(N)
for f, st in ((293.7, .5), (311.1, 4.4), (440, 4.4)):
    vib = 2 * np.pi * f * t + 2.2 * np.sin(2 * np.pi * 5.1 * t + f)
    strings += sum(np.sin(j * vib) / j ** 1.7 for j in range(1, 6)) * np.interp(t, [st, st + 2, 7.4, 8], [0, 1, .9, 0])
strings = band(strings, 200, 2600); strings /= np.abs(strings).max()


fx = np.zeros(N)
put(fx, growl(1.5), .25, .5); put(fx, growl(1.4), 6.45, .62); put(fx, hit(), .05, .5); put(fx, hit(), 6.5, .7)
put(fx, exhale(.9), 1.0, .10); put(fx, exhale(.6), 6.0, .06)
heartbeat(fx, (2.6, 3.9, 5.2, 6.5, 7.15))       # the hares' hearts
voice = np.zeros(N); put(voice, v, AT)
bed = wind * .16 + air * .035 + drone * .24 + strings * .055
duck = 1 - .45 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)


dry = voice * .95 + bed * duck + fx * .8
wet = fx * .10 + strings * .03       # no reverb on the voice
master(dry, wet, 'shot01')
print('mouth', ' '.join(f'{x:.1f}' for x in m[::4]))
