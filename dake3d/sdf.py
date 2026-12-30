"""Procedural modelling core: signed-distance shapes -> clean quad meshes.

A shape is a function: points (N,3) -> distance (N,), negative inside.
Shapes are blended with smooth unions, so a head, cheeks and muzzle become one
continuous sculpted surface instead of separate spheres. Only needs numpy,
which ships with Blender.
"""
import numpy as np


def v(*a):
    return np.array(a, dtype=np.float32)


def ellipsoid(c, r):
    c, r = v(*c), v(*r)

    def f(p):
        q = (p - c) / r
        k0 = np.sqrt((q * q).sum(1)) + 1e-6
        q = q / r
        return k0 * (k0 - 1) / (np.sqrt((q * q).sum(1)) + 1e-6)
    return f


def capsule(a, b, ra, rb=None):
    """Rounded cone from a to b."""
    a, b = v(*a), v(*b)
    rb = ra if rb is None else rb
    d = b - a

    def f(p):
        t = np.clip(((p - a) @ d) / (d @ d), 0, 1)
        return np.linalg.norm(p - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)
    return f


def torus(c, rx, ry, tube, tilt=0.0):
    """Elliptic ring around the vertical axis. tilt lowers the front (-Y)."""
    c = v(*c)

    def f(p):
        q = p - c
        z = q[:, 2] - tilt * q[:, 1]
        k = np.sqrt((q[:, 0] / rx) ** 2 + (q[:, 1] / ry) ** 2)
        return np.sqrt(((k - 1) * min(rx, ry)) ** 2 + z ** 2) - tube
    return f


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def union(k, *fs):
    def f(p):
        d = fs[0](p)
        for g in fs[1:]:
            d = smin(d, g(p), k)
        return d
    return f


def cut(k, f, g):
    """Smoothly remove g from f."""
    return lambda p: -smin(-f(p), g(p), k)


def step(x, a=0.0, b=1.0):
    t = np.clip((np.asarray(x, dtype=np.float64) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def gradient(f, p, e=1e-3):
    g = np.empty_like(p)
    for i in range(3):
        o = np.zeros(3, np.float32)
        o[i] = e
        g[:, i] = (f(p + o) - f(p - o)) / (2 * e)
    return g


def polygonize(f, lo, hi, h):
    """Naive surface nets. Returns (verts, quads) with outward-facing quads."""
    ax = [np.arange(lo[i], hi[i] + h, h, dtype=np.float32) for i in range(3)]
    shape = tuple(len(a) for a in ax)
    grid = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    d = np.concatenate([f(c) for c in np.array_split(grid, len(grid) // 200000 + 1)])
    d = d.reshape(shape)
    s = d < 0
    corners = np.array([(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)])
    n = tuple(x - 1 for x in shape)
    count = np.zeros(n, np.int8)
    for i, j, k in corners:
        count += s[i:i + n[0], j:j + n[1], k:k + n[2]]
    cells = np.argwhere((count > 0) & (count < 8))
    if not len(cells):
        raise ValueError("The shape does not cross the grid; check lo/hi")
    index = np.full(n, -1, np.int64)
    index[tuple(cells.T)] = np.arange(len(cells))
    total = np.zeros((len(cells), 3), np.float64)
    hits = np.zeros(len(cells))
    for a in range(8):
        for b in range(a + 1, 8):
            if np.abs(corners[a] - corners[b]).sum() != 1:
                continue
            da = d[tuple((cells + corners[a]).T)]
            db = d[tuple((cells + corners[b]).T)]
            m = (da < 0) != (db < 0)
            t = da[m] / (da[m] - db[m])
            total[m] += corners[a] + t[:, None] * (corners[b] - corners[a])
            hits[m] += 1
    verts = ((cells + total / hits[:, None]) * h + v(*lo)).astype(np.float32)
    quads = []
    for axis in range(3):
        u, w = (axis + 1) % 3, (axis + 2) % 3
        a = np.moveaxis(s, axis, 0)
        e = np.argwhere(np.moveaxis(a[:-1] != a[1:], 0, axis))
        e = e[(e[:, u] > 0) & (e[:, w] > 0) & (e[:, u] < n[u]) & (e[:, w] < n[w])]
        du, dw = np.eye(3, dtype=int)[u], np.eye(3, dtype=int)[w]
        q = np.stack([index[tuple(c.T)] for c in (e - du - dw, e - dw, e, e - du)], 1)
        flip = ~s[tuple(e.T)]
        q[flip] = q[flip][:, ::-1]
        quads.append(q)
    for _ in range(3):  # pull the vertices exactly onto the surface
        g = gradient(f, verts)
        move = f(verts)[:, None] * g / np.maximum((g * g).sum(1), 0.25)[:, None]
        verts = verts - np.clip(move, -h / 2, h / 2)
    return verts, np.concatenate(quads)
