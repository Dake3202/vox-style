"""Signed-distance sculpting: smooth-blended primitives -> triangle mesh."""
import numpy as np
from skimage.measure import marching_cubes


def ellipsoid(p, c, r):
    q = (p - np.asarray(c, 'f')) / np.asarray(r, 'f')
    k = np.linalg.norm(q, axis=-1)
    return (k - 1) * min(r)


def capsule(p, a, b, ra, rb, squash=(1, 1, 1)):
    s = np.asarray(squash, 'f')
    p, a, b = p / s, np.asarray(a, 'f') / s, np.asarray(b, 'f') / s
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return (np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)) * min(squash)


def union(a, b, k=.1):
    h = np.clip(.5 + .5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def carve(a, b, k=.03):
    return -union(-a, b, k)


def mesh(fn, lo, hi, step):
    ax = [np.arange(l, h + step, step, dtype='f') for l, h in zip(lo, hi)]
    g = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    v, f, _, _ = marching_cubes(fn(g), 0, spacing=(step,) * 3)
    return (v + np.asarray(lo)).astype('f'), f.astype('i')  # winding already faces outward for a negative-inside SDF
