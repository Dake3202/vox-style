"""Lip sync for the wolf: every sound of every line, when it starts, and the mouth it needs.

The times come from a forced alignment of the recordings with their text; "_" closes the mouth.
"""
import json
import numpy as np
from sound import A, FPS

LINES = {
    'moon': 'а0.00 й0.31 _0.40 т0.40 о0.52 л0.57 д0.73 ы0.81 _1.26 б1.73 ү1.85 г1.96 і2.00 н2.07 _2.32 к2.87 і2.90 м2.97 н3.04 і3.09 ң3.12 _3.20 к3.20 е3.25 з3.29 е3.39 г3.45 і3.55 _3.59',
    'well': 'а0.00 л0.21 _0.32',
    'who': 'к0.00 і0.06 м0.10 _0.19 ш0.19 ы0.28 ғ0.31 а0.34 д0.40 ы0.48 _0.64',
    'you': 'с0.08 е0.38 н0.54 _0.65',
    'fool': 'а0.11 қ0.36 ы0.51 м0.54 а0.72 қ0.79 _1.19 е1.75 н1.83 д1.92 і1.96 _2.00 қ2.00 а2.13 л2.16 ғ2.24 а2.29 н2.34 д2.42 а2.47 р2.50 ы2.54 н2.57 _2.67 к2.67 і2.82 м2.86 _3.00 т3.00 о3.04 қ3.10 т3.16 а3.21 т3.27 а3.33 д3.40 ы3.47 _3.73',
    'follow': 'қ0.18 а0.32 з0.45 і0.59 р0.65 _0.71 п1.49 а1.57 р1.65 а1.73 қ1.78 ш1.87 а1.98 ғ2.04 а2.08 т2.19 і2.24 р2.30 к2.36 е2.44 л2.58 _2.72',
}
VOWEL = dict(а=1., ә=.95, е=.66, э=.66, о=.66, ө=.60, ы=.46, і=.38, и=.38, ұ=.34, ү=.32, у=.28)
ROUND = dict(о=1., ө=.95, ұ=.9, ү=.9, у=1., ш=.45, ж=.4)
TONGUE = dict(т=1., д=1., л=1., н=.9, р=.8, з=.5, с=.5, й=.5, і=.35, е=.25)
NARROW = dict(м=0., б=0., п=0., в=.08, ф=.08, ш=.18, ж=.18, с=.13, з=.13, т=.20, д=.20, н=.20, л=.26, р=.30, й=.28)


def lips(name, parts, dur, lead=.035):
    """Jaw, lip rounding and tongue for each frame; parts = [(line, start time)]. The jaw runs a touch ahead of the sound."""
    K = [(0., 0., 0., 0.)]
    for line, at in parts:
        seq = [(w[0], at - lead + float(w[1:])) for w in LINES[line].split()]
        K += [(seq[0][1] - .09, 0., 0., 0.), (seq[-1][1] + .24, 0., 0., 0.)]        # shut until just before the line, and again after it
        for i, (c, a) in enumerate(seq):
            b = seq[i + 1][1] if i + 1 < len(seq) else a + .2
            if c == '_':
                K.append((a + .09, .05 if b - a < .25 else 0., 0., 0.))
                if b - a >= .25:
                    K.append((b - .07, 0., 0., 0.))
                continue
            o, r, g = VOWEL.get(c, NARROW.get(c, .34)), ROUND.get(c, 0.), TONGUE.get(c, 0.)
            if c not in VOWEL and c not in 'мбп':               # a heavy jaw does not snap shut for every consonant: it stays near its vowels
                near = [VOWEL[seq[j][0]] for j in (i - 1, i + 1) if 0 <= j < len(seq) and seq[j][0] in VOWEL]
                o += .42 * (sum(near) / len(near) - o) if near else 0.
            if c in 'мбп':                                     # lips stay pressed for at least two frames
                m = (a + b) / 2; h = max(b - a, .085) / 2; K += [(m - h, 0., 0., 0.), (m + h, 0., 0., 0.)]
            elif b - a > .16:                                  # a held vowel opens, then eases
                K += [(a + .07, o, r, g), (b - .05, o * .74, r, g)]
            else:
                K.append(((a + b) / 2, o, r, g))
    K = sorted(K); T, V = np.array([k[0] for k in K]), np.array([k[1:] for k in K])
    fine = np.arange(int(dur * 240)) / 240
    out = np.stack([np.interp(fine, T, V[:, j]) for j in range(3)], 1)
    w = np.hanning(27); w /= w.sum()
    out = np.stack([np.convolve(np.pad(out[:, j], 13, 'edge'), w, 'valid') for j in range(3)], 1)
    for a, b in zip(K, K[1:]):                                 # smoothing must not prise pressed lips open
        if a[1] == b[1] == 0:
            q = (fine >= a[0]) & (fine <= b[0]); out[q, 0] *= .15
    frames = out[np.minimum((np.arange(int(dur * FPS)) * 240 / FPS).astype(int), len(out) - 1)]
    (A / f'{name}_mouth.json').write_text(json.dumps([round(float(x), 3) for x in frames[:, 0]]))
    (A / f'{name}_lips.json').write_text(json.dumps([[round(float(x), 3) for x in f[1:]] for f in frames]))
    return frames[:, 0]
