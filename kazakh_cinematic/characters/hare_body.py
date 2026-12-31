"""Running hare: torso and four two-joint legs behind the head of characters.hare_hero. Body runs along +Y."""
import numpy as np
from . import sdf
from .fur import groom
from .hare_hero import DARK, LOOKS
from .wolf import smooth

GROUND = -1.08
FRONT = dict(at=np.array([.115, .40, -.36]), upper=np.array([0, .08, -.32]), lower=np.array([0, -.07, -.30]), foot=np.array([0, -.03, -.05]))
HIND = dict(at=np.array([.165, 1.06, -.26]), upper=np.array([0, -.27, -.32]), lower=np.array([0, .36, -.33]), foot=np.array([0, -.05, -.13]))


def short(p):
    """Warp head points of a running hare: a shorter muzzle for profile views."""
    q = np.array(p, float); y = q[..., 1]
    q[..., 1] = np.where(y < -.20, -.20 + (y + .20) * .70, y)
    return q


def bluff(p):
    """Warp head points of a sitting hare: a blunter, deeper muzzle, so the profile never reads as a bill."""
    q = np.array(p, float); y = q[..., 1].copy()
    q[..., 1] = np.where(y < -.20, -.20 + (y + .20) * .74, y)
    q[..., 2] = -.05 + (q[..., 2] + .05) * (1 + .24 * smooth(-y, .18, .34))
    return q


def torso_fn(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0])
    d = sdf.capsule(q, (0, .06, .01), (0, .38, -.18), .165, .215)
    d = sdf.union(d, sdf.ellipsoid(q, (0, .48, -.24), (.225, .34, .245)), .10)
    d = sdf.union(d, sdf.ellipsoid(q, (0, .95, -.15), (.235, .43, .255)), .16)
    d = sdf.union(d, sdf.ellipsoid(q, (.140, 1.06, -.22), (.120, .23, .20)), .08)
    return sdf.union(d, sdf.ellipsoid(q, (0, 1.42, -.06), (.075, .105, .090)), .05)


def upper_fn(seg, r0, r1):
    def fn(p):
        d = sdf.capsule(p, (0, 0, .03), tuple(seg), r0, r1, (.8, 1, 1))
        return sdf.union(d, sdf.ellipsoid(p, (0, .04, .0), (.115, .225, .235)), .08) if r0 > .1 else d     # haunch
    return fn


def lower_fn(seg, r0, r1):
    return lambda p: sdf.capsule(p, (0, 0, 0), tuple(seg), r0, r1, (.85, 1, 1))


def foot_fn(seg, r, paw):
    """Paw from the ankle: a short one in front, the long hare's foot behind."""
    def fn(p):
        _, y, z = seg
        d = sdf.capsule(p, (0, 0, 0), (0, y, z + .02), r, r * .95, (.9, 1, 1))
        d = sdf.union(d, sdf.capsule(p, (0, y + .01, z), (0, y - paw, z - .005), r * .95, r * .82, (1.1, 1, .8)), .03)
        for i in (-1, 0, 1):
            d = sdf.union(d, sdf.ellipsoid(p, (i * r * .55, y - paw - .035 + .012 * abs(i), z - .006), (r * .40, .040, r * .52)), .012)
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
                 lambda p: .060 + .045 * smooth(-p[:, 2], .15, .45) + .05 * (1 - smooth(p[:, 1], .10, .40)) + .05 * smooth(p[:, 1], 1.32, 1.42), lambda p: np.full(len(p), .24), rng, clump=45, frizz=.09)
    b, t = colour(r, .95 * smooth(-r[:, 2], .30, .42) + .9 * smooth(-r[:, 2], .06, .20) * (1 - smooth(r[:, 1], .22, .42)) * (1 - smooth(np.abs(r[:, 0]), .08, .17)) + .95 * smooth(r[:, 1], 1.36, 1.44) * smooth(-r[:, 2], .02, .08))
    k = (smooth(r[:, 2], -.02, .06) * (1 - smooth(np.abs(r[:, 0]), .03, .09)) * smooth(r[:, 1], .05, .2) * .8)[:, None]      # dark line down the back
    b, t = b * (1 - k) + DARK * k, t * (1 - k) + DARK * 2 * k
    out['torso'] = dict(v=v, f=f, P=P, base=b, tip=t)
    for name, S, r0, r1, l1, rf, paw in (('front', FRONT, .082, .052, .036, .040, .06), ('hind', HIND, .155, .072, .038, .044, .22)):
        for part, fn, seg, n, ln in ((f'{name}_upper', upper_fn(S['upper'], r0, r1), S['upper'], 14000, .045), (f'{name}_lower', lower_fn(S['lower'], r1 * 1.05, l1), S['lower'], 11000, .032), (f'{name}_foot', foot_fn(S['foot'], rf, paw), S['foot'], 9000, .020)):
            lo, hi = np.minimum(0, seg) - [.16, .32, .20], np.maximum(0, seg) + [.16, .32, .28]
            v, f = sdf.mesh(fn, lo, hi, .012)
            P, r = groom(v, f, int(n * quality), lambda p, s=seg: np.tile(np.array(s, float) / np.linalg.norm(s) + [0, .20, 0], (len(p), 1)), lambda p, ln=ln: np.full(len(p), ln), lambda p: np.full(len(p), .18), rng, clump=35)
            b, t = colour(r, np.full(len(r), dict(upper=.10, lower=.22, foot=.55)[part.split('_')[1]]))
            out[part] = dict(v=v, f=f, P=P, base=b, tip=t)
    return out
