"""Fur groom: scatter roots on a mesh, grow clumped strands along a flow field."""
import numpy as np
from scipy.spatial import cKDTree

K = 6  # points per strand


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-6)


def scatter(v, f, n, rng, density=None):
    t = v[f]
    cr = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    w = np.linalg.norm(cr, axis=1)
    if density is not None:
        w = w * density(t.mean(1))
    i = rng.choice(len(f), n, p=w / w.sum())
    a, b = rng.random((2, n, 1))
    m = a + b > 1
    a, b = np.where(m, 1 - a, a), np.where(m, 1 - b, b)
    t = t[i]
    return (t[:, 0] + a * (t[:, 1] - t[:, 0]) + b * (t[:, 2] - t[:, 0])).astype('f'), unit(cr[i]).astype('f')


def groom(v, f, n, flow, length, lift, rng, clump=40, density=None, droop=.25, frizz=.05, pull=.8):
    """Returns strand points (n, K, 3) and roots. flow/length/lift are functions of position."""
    root, nor = scatter(v, f, n, rng, density)
    d = flow(root)
    d = unit(d - (d * nor).sum(1, keepdims=True) * nor)
    li = lift(root)[:, None]
    L = (length(root) * rng.uniform(.65, 1.15, n))[:, None]
    s = np.linspace(0, 1, K, dtype='f')[None, :, None]
    d0 = unit(d * (1 - li) + nor * li + rng.normal(0, frizz, (n, 3)))
    d1 = unit(d0 * .75 + d * .45 + np.array([0, 0, -droop]))
    P = root[:, None] + L[:, None] * (d0[:, None] * s + (d1 - d0)[:, None] * s * s * .5)
    # tufts: strands lean to the tip of a leader strand, giving pointed locks
    lead = rng.choice(n, max(n // clump, 1), replace=False)
    _, j = cKDTree(root[lead]).query(root)
    own = rng.uniform(.35, 1, (n, 1, 1))          # uneven pull keeps locks from looking like feathers
    P += (P[lead][j] - P) * (s ** 1.8) * pull * own * np.clip(L[:, None] / .12, .15, 1)
    P[:, 1:] += (np.cumsum(rng.normal(0, 1, (n, K - 1, 3)), 1) * L[:, None] * .022)
    return P.astype('f'), root
