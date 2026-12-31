"""Shots 15 and 16 sound: the crowd's «Көсем!» built from one recorded call, morning birds, a warm chord."""
import numpy as np
from sound import A, SR, band, exhale, master, put, rng, load


def call(a, b, k):
    """One hare of the crowd: the recorded call at another pitch, same length."""
    v = load(str(A / 'crowd_voice.mp3'), f'atrim=start={a}:end={b},asetpts=PTS-STARTPTS,highpass=f=140,aresample=44100,asetrate={round(44100 * k)},aresample={SR},atempo={max(1 / k, .5):.4f}')
    return v / np.abs(v).max()


def crowd(N, times, n, seed, lead):
    r = np.random.default_rng(seed); near, far = np.zeros(N), np.zeros(N)
    for at, (a, b) in times:
        put(near, call(a, b, 1.), at, lead)
        for _ in range(n):
            put(far, call(a, b, r.uniform(.72, 1.22)), at + r.uniform(0, .13), r.uniform(.15, .34))
    return near, far


def birds(N, times):
    fx = np.zeros(N)
    for at in times:
        for k in range(rng.integers(3, 6)):
            q = np.arange(int(.09 * SR)) / SR; f = rng.uniform(2600, 4200)
            put(fx, np.sin(2 * np.pi * (f * q + rng.uniform(-6000, 6000) * q * q)) * np.sin(np.pi * q / .09) ** 2, at + .12 * k, .05)
    return fx


def bed(N, chord, seed):
    t = np.arange(N) / SR; r = np.random.default_rng(seed)
    air = band(r.normal(0, 1, N), 200, 900); air /= np.abs(air).max()
    pad = sum(np.sin(2 * np.pi * f * t + r.uniform(0, 6)) * (1 + .25 * np.sin(2 * np.pi * .4 * t + i)) / (1 + i * .35) for i, f in enumerate(chord)) / len(chord)
    return air * .06 + pad * .42


L1, L2 = (1.90, 2.86), (2.94, 4.10)
N = SR * 3
near, far = crowd(N, [(.30, L1), (1.65, L2)], 11, 4, .55)
thumps = np.zeros(N); q = np.arange(int(.2 * SR)) / SR
for at in np.arange(.2, 2.9, .323): put(thumps, np.sin(2 * np.pi * 75 * q) * np.exp(-q * 26), at, .16)
master(near + far + bed(N, (110, 164.8, 220, 277.2, 329.6), 1) * np.linspace(.6, 1.1, N) + birds(N, (.05, 2.2)) + thumps, far * .30 + near * .1, 'shot15', -15, .06, .05)
near, far = crowd(N, [(.25, L1), (1.75, L2)], 9, 9, 0.)
master(band(far, 150, 1400) * .55 + bed(N, (110, 146.8, 220, 277.2, 370), 2) + birds(N, (.1, 1.2, 2.2)) * 1.3, far * .30, 'shot16', -18, .05, .10)
