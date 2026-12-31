"""Running hare: torso and four two-joint legs behind the head of characters.hare_hero. Body runs along +Y."""
import numpy as np
from . import sdf
from .fur import groom
from .hare_hero import DARK, LOOKS
from .wolf import smooth

GROUND = -1.08
FRONT = dict(at=np.array([.115, .40, -.36]), upper=np.array([0, .08, -.32]), lower=np.array([0, -.07, -.36]))
HIND = dict(at=np.array([.150, 1.08, -.30]), upper=np.array([0, -.30, -.30]), lower=np.array([0, .30, -.38]))


def torso_fn(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0])
    d = sdf.capsule(q, (0, .05, -.03), (0, .36, -.20), .150, .215)
    d = sdf.union(d, sdf.ellipsoid(q, (0, .48, -.24), (.225, .34, .245)), .10)
    d = sdf.union(d, sdf.ellipsoid(q, (0, .98, -.16), (.255, .42, .270)), .16)
    d = sdf.union(d, sdf.ellipsoid(q, (.150, 1.08, -.26), (.130, .25, .24)), .08)
    return sdf.union(d, sdf.ellipsoid(q, (0, 1.42, -.06), (.075, .105, .090)), .05)


def upper_fn(seg, r0, r1):
    return lambda p: sdf.capsule(p, (0, 0, .03), tuple(seg), r0, r1, (.8, 1, 1))


def foot_fn(seg, r, paw):
    def fn(p):
        _, y, z = seg
        d = sdf.capsule(p, (0, 0, 0), (0, y, z), r, r * .72, (.9, 1, 1))
        d = sdf.union(d, sdf.capsule(p, (0, y + .01, z), (0, y - paw, z - .035), r * .78, r * .70, (1.1, 1, .8)), .03)
        return d
    return fn


def build(look, quality=1., seed=23):
    L = LOOKS[look]; coat, pale = L['coat'], L['pale']
    rng = np.random.default_rng(seed)
    out = {}

    def colour(r, w):
        streak = rng.random((len(r), 1)) < .22
        w = np.clip(w, 0, 1)[:, None]
        return np.where(streak, DARK, coat * .75) * (1 - w) + pale * .7 * w, coat * 1.5 * (1 - w) + pale * w

    v, f = sdf.mesh(torso_fn, (-.36, -.18, -.62), (.36, 1.62, .22), .020)
    P, r = groom(v, f, int(100000 * quality), lambda p: np.stack([p[:, 0] * .3, 1 + 0 * p[:, 0], -.45 * smooth(-p[:, 2], .0, .4)], 1),
                 lambda p: .060 + .045 * smooth(-p[:, 2], .15, .45) + .05 * smooth(p[:, 1], 1.32, 1.42), lambda p: np.full(len(p), .24), rng, clump=45, frizz=.09)
    b, t = colour(r, .85 * smooth(-r[:, 2], .33, .46) + .95 * smooth(r[:, 1], 1.36, 1.44) * smooth(-r[:, 2], .02, .08))
    out['torso'] = dict(v=v, f=f, P=P, base=b, tip=t)
    for name, S, r0, r1, rf, paw in (('front', FRONT, .080, .050, .046, .07), ('hind', HIND, .125, .062, .052, .20)):
        for part, fn, seg, n, ln in ((f'{name}_upper', upper_fn(S['upper'], r0, r1), S['upper'], 14000, .045), (f'{name}_foot', foot_fn(S['lower'], rf, paw), S['lower'], 14000, .026)):
            lo, hi = np.minimum(0, seg) - [.16, .30, .16], np.maximum(0, seg) + [.16, .16, .18]
            v, f = sdf.mesh(fn, lo, hi, .012)
            P, r = groom(v, f, int(n * quality), lambda p, s=seg: np.tile(np.array(s, float) + [0, .10, 0], (len(p), 1)), lambda p, ln=ln: np.full(len(p), ln), lambda p: np.full(len(p), .18), rng, clump=35)
            b, t = colour(r, np.full(len(r), .10) if 'upper' in part else .25 + .45 * smooth(-r[:, 2], .25, .4))
            out[part] = dict(v=v, f=f, P=P, base=b, tip=t)
    return out
