"""Wolf torso and legs in the head's units: the head of characters.wolf sits at the front, body runs along +Y."""
import numpy as np
from . import sdf
from .fur import groom
from .wolf import CHAR, DARK, GREY, PALE, smooth

GROUND = -2.45
# joint positions (x for the right side), segment by segment; feet end on GROUND
FRONT = dict(at=np.array([.40, 1.42, -.55]), upper=np.array([0, .16, -.72]), lower=np.array([0, -.10, -.80]))
HIND = dict(at=np.array([.36, 3.42, -.30]), upper=np.array([0, -.36, -.98]), lower=np.array([0, .46, -.80]))


def torso_fn(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0])
    d = sdf.capsule(q, (0, .30, -.10), (0, 1.35, .16), .40, .62, (.92, 1, 1))
    d = sdf.union(d, sdf.ellipsoid(q, (0, 1.50, -.20), (.60, .85, .88)), .25)
    d = sdf.union(d, sdf.capsule(q, (0, 1.6, -.02), (0, 3.1, -.02), .66, .50, (.92, 1, 1)), .25)
    d = sdf.union(d, sdf.ellipsoid(q, (0, 3.30, -.06), (.50, .60, .60)), .2)
    d = sdf.union(d, sdf.ellipsoid(q, (.38, 1.42, -.28), (.26, .42, .58)), .15)      # shoulder blades
    d = sdf.union(d, sdf.ellipsoid(q, (.33, 3.32, -.30), (.26, .46, .52)), .15)      # thighs
    d = sdf.union(d, sdf.capsule(q, (0, 3.75, .10), (0, 4.45, -.45), .13, .17), .12)
    return sdf.union(d, sdf.capsule(q, (0, 4.45, -.45), (0, 4.90, -1.15), .17, .05), .08)


def upper_fn(seg, r0, r1):
    return lambda p: sdf.capsule(p, (0, 0, .05), tuple(seg), r0, r1, (.8, 1, 1))


def foot_fn(seg, r):
    """Shank plus paw with toes; ends at the ground, toes point to -Y."""
    def fn(p):
        x, y, z = seg
        d = sdf.capsule(p, (0, 0, 0), (0, y, z), r, r * .74, (.85, 1, 1))
        d = sdf.union(d, sdf.capsule(p, (0, y, z), (0, y - .06, z - .24), r * .74, r * .80), .05)
        for i in (-1.5, -.5, .5, 1.5):
            d = sdf.union(d, sdf.ellipsoid(p, (i * .070, y - .24 + .03 * abs(i), z - .30), (.052, .15, .085)), .035)
        return d
    return fn


def paint(root, w):
    w = np.clip(w, 0, 1)[:, None]
    return DARK * (1 - w) + (CHAR * .4 + GREY * .6) * w, CHAR * 1.15 * (1 - w) + PALE * .8 * w


def build(quality=1., seed=17):
    rng = np.random.default_rng(seed)
    out = {}
    v, f = sdf.mesh(torso_fn, (-.95, -.25, -1.45), (.95, 5.1, 1.05), .045)
    ridge = lambda p: smooth(p[:, 2], .25, .60) * (1 - smooth(np.abs(p[:, 0]), .10, .38))
    ruff = lambda p: 1 - smooth(p[:, 1], 1.1, 1.9)
    tail = lambda p: smooth(p[:, 1], 3.8, 4.1)
    P, r = groom(v, f, int(170000 * quality),
                 lambda p: np.stack([p[:, 0] * .25, 1 + 0 * p[:, 0], -.55 * smooth(-p[:, 2], -.2, .5) - .7 * tail(p)], 1),
                 lambda p: .15 + .26 * ruff(p) + .22 * ridge(p) * (1 - tail(p)) + .10 * smooth(-p[:, 2], .35, .8) + .22 * tail(p),
                 lambda p: .22 + .34 * ridge(p) + .15 * ruff(p), rng, clump=60, droop=.25, frizz=.13, pull=.85)
    w = .42 * smooth(-r[:, 2], .30, .85) + .18 * ruff(r) * smooth(-r[:, 2], 0, .5) + .14 * (rng.random(len(r)) < .2)
    b, t = paint(r, w)
    out['torso'] = dict(v=v, f=f, P=P, base=b, tip=t)
    for name, L, r0, r1, rf in (('front', FRONT, .27, .165, .150), ('hind', HIND, .33, .165, .135)):
        for part, fn, seg, n, ln in ((f'{name}_upper', upper_fn(L['upper'], r0, r1), L['upper'], 26000, .13), (f'{name}_foot', foot_fn(L['lower'], rf), L['lower'], 24000, .07)):
            lo, hi = np.minimum(0, seg) - [.42, .50, .50], np.maximum(0, seg) + [.42, .42, .42]
            v, f = sdf.mesh(fn, lo, hi, .024)
            P, r = groom(v, f, int(n * quality), lambda p: np.stack([0 * p[:, 0], .35 + 0 * p[:, 0], -1 + 0 * p[:, 0]], 1),
                         lambda p, ln=ln: ln * (.45 + .55 * smooth(p[:, 2], -.95, -.2)) + .05 * smooth(p[:, 1], .02, .16), lambda p: np.full(len(p), .2), rng, clump=40)
            b, t = paint(r, (.10 if 'upper' in part else .16 + .25 * smooth(-r[:, 2], .4, 1.0)) + .12 * (rng.random(len(r)) < .2))
            out[part] = dict(v=v, f=f, P=P, base=b, tip=t)
    return out
