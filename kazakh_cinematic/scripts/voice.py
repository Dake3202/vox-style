"""Voice post-processing, mouth track and final sound mix for shot 01 (numpy + ffmpeg only)."""
import json
import pathlib
import subprocess
import numpy as np

A = pathlib.Path(__file__).resolve().parents[1] / 'audio'
SR, FPS, DUR, AT = 48000, 24, 8.0, 1.75
N = int(SR * DUR)
rng = np.random.default_rng(4)


def load(p, af='anull'):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', af, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(raw, 'f').copy()


def band(x, lo, hi):
    F = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(F / (1 + (lo / np.maximum(f, 1)) ** 4) / (1 + (f / hi) ** 4), len(x))


def put(dst, x, at, g=1.):
    i = int(at * SR); n = min(len(x), len(dst) - i)
    dst[i:i + n] += x[:n] * g


def env(t, a, b, c, d): return np.interp(t, [a, b, c, d], [0, 1, 1, 0])


# voice: about 3.5 semitones down, formants included, for a big animal; length is kept
k = .82
deep = f'asetrate=44100*{k},aresample={SR},atempo={1 / k:.5f}'
v = load(str(A / 'wolf_01.mp3'), f'aresample=44100,{deep}')
sub = load(str(A / 'wolf_01.mp3'), f'aresample=44100,asetrate=44100*.5,aresample={SR},atempo=2.0')
n = min(len(v), len(sub)); v, sub = v[:n], sub[:n]
v = v / np.abs(v).max() * .9 + band(sub, 50, 700) / np.abs(sub).max() * .28
v = np.tanh(v * 1.25) / np.tanh(1.25)

# mouth: loudness opens the jaw, weighted to the vowel band, closed quickly on stops
vb = band(v, 250, 2200); hop = SR // FPS
line = np.zeros(N); put(line, vb, AT)
rms = np.array([np.sqrt(np.mean(line[i * hop:(i + 1) * hop] ** 2)) for i in range(int(FPS * DUR))])
m = np.clip(rms / np.percentile(rms[rms > rms.max() * .1], 88), 0, 1.1) ** .8
m[rms < rms.max() * .05] = 0
m = np.convolve(np.pad(m, 1, 'edge'), [.22, .56, .22], 'valid')
m = np.append(m[1:], 0)   # lead the sound by one frame, as animators do
(A / 'shot01_mouth.json').write_text(json.dumps([round(float(x), 3) for x in m]))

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


def growl(d):
    q = np.arange(int(d * SR)) / SR; f0 = 38 + 7 * np.sin(2 * np.pi * .7 * q)
    pulse = np.maximum(np.sin(2 * np.pi * np.cumsum(f0) / SR), 0) ** 6
    x = band(pulse * (1 + .8 * rng.normal(0, 1, len(q))), 70, 850); return x / np.abs(x).max() * env(q, 0, d * .3, d * .6, d)


def hit():
    q = np.arange(int(1.6 * SR)) / SR
    return np.sin(2 * np.pi * (34 * q + 5 * (1 - np.exp(-q * 14)))) * np.exp(-q * 3.2)


def exhale(d):
    q = np.arange(int(d * SR)) / SR; x = band(rng.normal(0, 1, len(q)), 400, 2400)
    return x / np.abs(x).max() * env(q, 0, d * .25, d * .4, d)


fx = np.zeros(N)
put(fx, growl(1.5), .25, .5); put(fx, growl(1.4), 6.45, .62); put(fx, hit(), .05, .5); put(fx, hit(), 6.5, .7)
put(fx, exhale(.9), 1.0, .10); put(fx, exhale(.8), 4.15, .07)
for b in (2.6, 3.9, 5.2, 6.5, 7.15):       # heartbeat of the hares
    for o, g in ((0, .30), (.17, .19)):
        q = np.arange(int(.25 * SR)) / SR; put(fx, np.sin(2 * np.pi * 52 * q) * np.exp(-q * 22), b + o, g)
voice = np.zeros(N); put(voice, v, AT)
bed = wind * .16 + air * .035 + drone * .24 + strings * .055
duck = 1 - .45 * np.clip(np.convolve(np.abs(voice), np.ones(4800) / 4800, 'same') * 5, 0, 1)


def reverb(x, seed, d=1.6):
    r = np.random.default_rng(seed); q = np.arange(int(d * SR)) / SR
    ir = band(r.normal(0, 1, len(q)), 180, 3200) * np.exp(-q * 4.2); ir /= np.sqrt((ir ** 2).sum())
    L = 2 ** 20; return np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[:N]


dry = voice * .85 + bed * duck + fx * .8
wet = voice * .16 + fx * .2 + strings * .03
mix = np.stack([dry + reverb(wet, 1), dry + reverb(wet, 2)], 1)
mix *= np.interp(t, [0, .15, 7.7, 8], [0, 1, 1, 0])[:, None]
mix = np.tanh(mix / np.abs(mix).max() * 1.3) * .86
raw = (mix * 32767).astype('<i2').tobytes()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-15:TP=-1.5:LRA=7', '-ar', str(SR), str(A / 'shot01_mix.wav')], input=raw, check=True)
print('mouth', ' '.join(f'{x:.1f}' for x in m[::4]))
