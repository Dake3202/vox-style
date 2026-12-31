"""Wolf bust. Faces -Y, +X is screen right, Z up. Head about one unit wide.

Head, jaw and ears are separate parts so the rig can move them.
"""
import numpy as np
from . import sdf
from .fur import groom, unit

HINGE = np.array([0, -.12, -.24])
EYE = np.array([.192, -.424, .116])
EYE_R = .078


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def head_fn(p):
    q = p.copy()
    q[..., 0] = np.abs(q[..., 0])
    d = sdf.ellipsoid(q, (0, .05, .13), (.42, .55, .35))
    d = sdf.union(d, sdf.ellipsoid(q, (.25, -.03, -.10), (.245, .36, .27)), .15)
    d = sdf.union(d, sdf.capsule(q, (0, -.35, -.05), (0, -1.10, -.165), .225, .135, (1.0, 1, .9)), .14)
    d = sdf.union(d, sdf.ellipsoid(q, (.082, -1.06, -.21), (.095, .17, .08)), .06)   # whisker pads
    d = sdf.union(d, sdf.capsule(q, (.09, -.58, .165), (.30, -.42, .238), .050, .055), .10)  # brow, angry slant
    d = sdf.carve(d, sdf.ellipsoid(q, EYE + [0, -.035, 0], (.092, .085, .052)), .04)
    # flat roof of the mouth
    roof = -(q[..., 2] + .262 - .02 * np.cos(q[..., 1] * 5))
    d = np.where(q[..., 1] < -.15, sdf.carve(d, -roof, .03), d)
    return d


def neck_fn(p):
    d = sdf.capsule(p, (0, .32, -.15), (0, .62, -1.25), .50, .80)
    return sdf.union(d, sdf.ellipsoid(p, (0, 1.2, -1.2), (1.35, 1.0, .85)), .3)


def jaw_fn(p):
    d = sdf.capsule(p, (0, -.12, -.33), (0, -1.00, -.350), .150, .080, (1.15, 1, .85))
    d = sdf.carve(d, sdf.capsule(p, (0, -.2, -.235), (0, -1.00, -.272), .125, .054), .03)
    return d


def ear_fn(p):
    """One ear, base at origin, pointing +Z, opening towards -Y."""
    z = np.clip(p[..., 2] / .50, 0, 1)
    w = .250 * np.sqrt(np.clip(1 - z, 0, 1)) * (1 - .25 * z) + .012
    q = np.stack([p[..., 0] / w, p[..., 1] / (w * .72)], -1)
    d = (np.linalg.norm(q, axis=-1) - 1) * w * .7
    d = np.maximum(d, np.maximum(-p[..., 2] - .08, p[..., 2] - .50))
    q = np.stack([p[..., 0] / (w * .78), (p[..., 1] + w * .42) / (w * .72)], -1)
    return sdf.carve(d, (np.linalg.norm(q, axis=-1) - 1) * w * .6, .012)


def ear_matrix(side, tw=0., back=0.):
    """Ear placement; tw/back are rig controls in radians."""
    cz, sz = np.cos(side * (.32 + tw)), np.sin(side * (.32 + tw))
    cy, sy = np.cos(side * .30), np.sin(side * .30)
    cx, sx = np.cos(-.10 - back), np.sin(-.10 - back)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    return Ry @ Rx @ Rz, np.array([side * .285, .04, .40])


# ---------- coat colours, linear RGB ----------
DARK = np.array([.0075, .0072, .0095])
CHAR = np.array([.021, .019, .023])
GREY = np.array([.15, .135, .132])
PALE = np.array([.33, .295, .275])


def coat(root, part):
    x, y, z = np.abs(root[:, 0]), root[:, 1], root[:, 2]
    if part == 'ear':
        w = .60 * ((root[:, 1] < .0) & (x < .13))
    elif part == 'jaw':
        w = .62 + .2 * smooth(-y, .3, .9)
    elif part == 'neck':
        w = .22 * smooth(-z, .35, .8) * (1 - smooth(x, .15, .55))
    else:
        side = smooth(x, .09, .20) * smooth(-z, -.06, .10)            # cheeks and muzzle sides
        brow = np.exp(-(((x - .20) / .07) ** 2 + ((z - .30) / .035) ** 2)) * (y < -.2) * .55
        w = np.maximum(side * .85, brow)
    w = w[:, None]
    c = DARK * (1 - w) + (CHAR * .4 + GREY * .6) * w
    tip = CHAR * (1 - w) + PALE * w
    return c, tip


# ---------- scar across the eye on screen left ----------
SCAR = np.array([[-.120, .430], [-.150, .345], [-.172, .260], [-.205, .120], [-.232, .010], [-.262, -.070], [-.275, -.135]])  # x, z
SCAR_RGB = np.array([.115, .026, .030])


def scar_path(n=60):
    t = np.linspace(0, 1, n)
    s = np.linspace(0, 1, len(SCAR))
    w = .016 * np.sin(np.pi * np.clip(t * .96 + .02, 0, 1)) ** .7 * (1 + .30 * np.sin(t * 61) + .22 * np.sin(t * 107 + 1))     # half width, tapered at both ends
    return np.stack([np.interp(t, s, SCAR[:, 0]) + .004 * np.sin(t * 19), np.interp(t, s, SCAR[:, 1])], 1), w


def shave_scar(P, base, tip):
    """Part the fur along the scar and redden what is left at its edges."""
    c, w = scar_path()
    r = P[:, 0]
    d = np.linalg.norm(r[:, None, [0, 2]] - c[None], axis=2) - w[None]
    d = np.where(r[:, 1] < .05, d.min(1), 1)
    k = smooth(d, -.004, .026)[:, None]
    P = r[:, None] + (P - r[:, None]) * (.05 + .95 * k)[:, None]
    return P.astype('f'), base * k + SCAR_RGB * .6 * (1 - k), tip * k + SCAR_RGB * (1 - k)


def scar_mesh(v):
    """Raised ridge laid on the head surface, broken where the eye opens."""
    c, w = scar_path()
    front = v[v[:, 1] < .1]
    parts = []
    for keep in (c[:, 1] > EYE[2] + .062, c[:, 1] < EYE[2] - .062):
        pts, ws = c[keep], w[keep]
        V, m = [], 9
        for (x, z), r in zip(pts, ws):
            near = np.hypot(front[:, 0] - x, front[:, 2] - z) < .022
            y = front[near, 1].min() if near.any() else V[-1][1]
            for a in np.linspace(0, np.pi, m):
                V.append([x + r * np.cos(a), y + .004 - .005 * np.sin(a) * r / .016, z])
        V = np.array(V)
        y = V[:, 1].reshape(-1, m)
        ker = np.ones(5) / 5
        V[:, 1] = np.stack([np.convolve(np.pad(y[:, i], 2, 'edge'), ker, 'valid') for i in range(m)], 1).ravel()
        F = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(len(pts) - 1) for j in range(m - 1)]
        parts.append((V, np.array(F)))
    return parts


def part_groom(name, v, f, n, rng):
    if name == 'ear':
        inner = lambda p: (p[:, 1] < -.0) & (np.abs(p[:, 0]) < .15)
        P, r = groom(v, f, n, lambda p: np.stack([p[:, 0] * 1.2, p[:, 1] * 0, np.ones(len(p))], 1),
                     lambda p: np.where(inner(p) & (p[:, 2] < .25), .13, .05), lambda p: np.full(len(p), .22),
                     rng, clump=30, droop=0)
        return P, r
    if name == 'jaw':
        return groom(v, f, n, lambda p: np.stack([p[:, 0] * 1.5, .8 + p[:, 1] * 0, -.6 + p[:, 1] * 0], 1),
                     lambda p: (.03 + .17 * smooth(p[:, 1], -.95, -.3)) * smooth(-p[:, 2], .275, .33) + .004,
                     lambda p: np.full(len(p), .25), rng, clump=35)
    if name == 'neck':
        return groom(v, f, n, lambda p: np.stack([p[:, 0] * .9, .05 + p[:, 1] * 0, -1 + p[:, 1] * 0], 1),
                     lambda p: .34 + .16 * smooth(-p[:, 2], 0, 1), lambda p: np.full(len(p), .42),
                     rng, clump=60, droop=.35, frizz=.17, pull=.8, density=lambda c: (c[:, 1] < 1.0) * 1.)

    def flow(p):
        x = p[:, 0]
        back = smooth(p[:, 1], -.75, -.1)
        return np.stack([x * (1.2 + 1.6 * back), .9 + 0 * x, .35 * smooth(p[:, 2], .1, .4) - .75 * back * smooth(-p[:, 2], -.12, .15)], 1)

    def length(p):
        y, x, z = p[:, 1], np.abs(p[:, 0]), p[:, 2]
        L = .022 + .085 * smooth(y, -.85, -.2) + .42 * smooth(y, -.38, -.05) * smooth(x, .26, .44) * smooth(-z, -.25, .0)
        L = L + .12 * smooth(y, -.05, .4)
        e = np.linalg.norm((p * [1, 1, 1] - np.stack([np.sign(p[:, 0]) * EYE[0], 0 * y + EYE[1], 0 * y + EYE[2]], 1)), axis=1)
        L = np.where(e < .17, np.minimum(L, .018 + .1 * np.clip(e - .1, 0, 1)), L)
        nose = np.linalg.norm(p - [0, -1.20, -.10], axis=1)
        L = L * smooth(nose, .10, .2)
        return np.where((z < -.245) & (y < -.2) & (x < .16), .003, L) + .002

    return groom(v, f, n, flow, length, lambda p: .16 + .2 * smooth(p[:, 1], -.35, .1), rng, clump=45,
                 density=lambda c: 1 + 1.3 * (c[:, 1] < -.2))


def build(quality=1.0, seed=7, scar=True, only=None):
    """Return {part: dict(v, f, P, root, tip)} in rest pose."""
    rng = np.random.default_rng(seed)
    out = {}
    spec = {
        'head': (head_fn, (-.7, -1.42, -.5), (.7, .75, .7), .018, 130000),
        'jaw': (jaw_fn, (-.35, -1.2, -.6), (.35, .15, -.15), .012, 20000),
        'neck': (neck_fn, (-1.7, -.5, -2.0), (1.7, 1.5, .6), .05, 140000),
        'ear': (ear_fn, (-.26, -.2, -.1), (.26, .2, .6), .011, 18000),
    }
    for name, (fn, lo, hi, st, n) in spec.items():
        if only and name not in only:
            continue
        v, f = sdf.mesh(fn, lo, hi, st)
        P, r = part_groom(name, v, f, int(n * quality), rng)
        base, tip = coat(r, name)
        if name == 'head' and scar:
            P, base, tip = shave_scar(P, base, tip)
        out[name] = dict(v=v, f=f, P=P, base=base, tip=tip)
    return out


def teeth():
    """(base, tip, radius, part) for each tooth."""
    T = []
    for s in (-1, 1):
        T.append(((s * .088, -1.110, -.235), (s * .092, -1.140, -.350), .025, 'head'))
        T.append(((s * .068, -1.030, -.300), (s * .074, -1.060, -.190), .021, 'jaw'))
        for i in range(3):
            T.append(((s * (.018 + .024 * i), -1.175 + .012 * i, -.235), (s * (.018 + .024 * i), -1.183 + .012 * i, -.256), .011, 'head'))
            T.append(((s * (.013 + .019 * i), -1.075 + .008 * i, -.300), (s * (.013 + .019 * i), -1.080 + .008 * i, -.262), .010, 'jaw'))
        for i in range(5):
            y = -.93 + .105 * i
            x = .098 + .010 * i
            T.append(((s * x, y, -.225), (s * x, y - .01, -.285 - .01 * (i % 2)), .024, 'head'))
            T.append(((s * (x - .028), y + .03, -.29), (s * (x - .028), y + .02, -.232), .020, 'jaw'))
    return T
