"""Small sound toolbox shared by all shots (numpy + ffmpeg only)."""
import json
import pathlib
import subprocess
import numpy as np

A = pathlib.Path(__file__).resolve().parents[1] / 'audio'
SR, FPS = 48000, 24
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


def wolf_voice(name, start, end):
    """The wolf's sound in every scene: designed voice 1.5 semitones down, warm low end, dry and close."""
    k = .917
    v = load(str(A / name), f'atrim=start={start}:end={end},asetpts=PTS-STARTPTS,afade=t=out:st={end - start - .1:.3f}:d=0.1,aresample=44100,aresample={SR},rubberband=pitch={k}:pitchq=quality:transients=smooth:window=standard')
    e = np.sqrt(np.convolve(v ** 2, np.ones(960) / 960, 'same')); v = v * np.clip((e / (e.max() * .035)) ** 1.2, 0, 1)   # no room left between words
    low = band(v, 70, 260)
    v = v / np.abs(v).max() + low / np.abs(low).max() * .30
    return np.tanh(v * 1.2) / np.tanh(1.2)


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


def heartbeat(fx, times, g=1.):
    for b in times:
        for o, k in ((0, .30), (.17, .19)):
            q = np.arange(int(.25 * SR)) / SR; put(fx, np.sin(2 * np.pi * 52 * q) * np.exp(-q * 22), b + o, k * g)


def mouth_track(line, name, lo=250, hi=2200, lead=1):
    """Per-frame jaw opening from the loudness of the vowel band, leading the sound as animators do."""
    vb = band(line, lo, hi); hop = SR // FPS
    rms = np.array([np.sqrt(np.mean(vb[i * hop:(i + 1) * hop] ** 2)) for i in range(len(line) // hop)])
    m = np.clip(rms / np.percentile(rms[rms > rms.max() * .1], 88), 0, 1.1) ** .8
    m[rms < rms.max() * .05] = 0
    m = np.convolve(np.pad(m, 1, 'edge'), [.22, .56, .22], 'valid')
    m = np.append(m[lead:], np.zeros(lead))
    (A / f'{name}_mouth.json').write_text(json.dumps([round(float(x), 3) for x in m]))
    return m


def reverb(x, seed, d=1.6):
    r = np.random.default_rng(seed); q = np.arange(int(d * SR)) / SR
    ir = band(r.normal(0, 1, len(q)), 180, 3200) * np.exp(-q * 4.2); ir /= np.sqrt((ir ** 2).sum())
    L = 2 ** 20; return np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[:len(x)]


def master(dry, wet, name, lufs=-15, fade_in=.15, fade_out=.3):
    t = np.arange(len(dry)) / SR; d = len(dry) / SR
    mix = np.stack([dry + reverb(wet, 1), dry + reverb(wet, 2)], 1)
    mix *= np.interp(t, [0, fade_in, d - fade_out, d], [0, 1, 1, 0])[:, None]
    mix = np.tanh(mix / np.abs(mix).max() * 1.3) * .86
    raw = (mix * 32767).astype('<i2').tobytes()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 's16le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', f'loudnorm=I={lufs}:TP=-1.5:LRA=7', '-ar', str(SR), str(A / f'{name}_mix.wav')], input=raw, check=True)
