"""Shot 17 sound: crickets, sleepers breathing, embers, the narrator: «Бір ай тыныш ұйықтады.»"""
import numpy as np
from sound import A, SR, band, env, load, master, put, rng

DUR = 3.0
N = int(SR * DUR); t = np.arange(N) / SR
v = load(str(A / 'narrator_voice.mp3'), 'atrim=start=0:end=1.92,asetpts=PTS-STARTPTS,highpass=f=70,afade=t=out:st=1.84:d=0.08')
voice = np.zeros(N); put(voice, np.tanh(v / np.abs(v).max() * 1.2) / np.tanh(1.2), .55)
air = band(rng.normal(0, 1, N), 150, 600); air /= np.abs(air).max()
fx = np.zeros(N)
for k in range(9):                                               # crickets
    q = np.arange(int(.16 * SR)) / SR; put(fx, np.sin(2 * np.pi * 4300 * q) * (.5 + .5 * np.sin(2 * np.pi * 42 * q)) * np.sin(np.pi * q / .16), .08 + k * .34, .030)
for at in rng.uniform(0, 2.9, 14):                               # embers
    q = np.arange(int(.015 * SR)) / SR; put(fx, rng.normal(0, 1, len(q)) * np.exp(-q * 400), at, .05)
for at in (.1, 1.3, 2.35):                                       # breath of the sleepers
    q = np.arange(int(.6 * SR)) / SR; b = band(rng.normal(0, 1, len(q)), 300, 1200); put(fx, b / np.abs(b).max() * env(q, 0, .25, .3, .6), at, .05)
pad = sum(np.sin(2 * np.pi * f * t + i) / (1 + i * .4) for i, f in enumerate((110, 164.8, 196, 246.9))) / 4
master(voice * .95 + air * .07 + pad * .16 + fx, voice * .07 + pad * .05, 'shot17', -17, .06, .06)
