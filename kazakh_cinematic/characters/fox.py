"""Vixen: the wolf's sculpt re-proportioned (narrow muzzle, tall ears, light body) under a red coat with black stockings."""
import numpy as np
from . import sdf, wolf, wolf_body
from .wolf import DARK, smooth

RED = np.array([.300, .062, .014])
WHITE = np.array([.60, .50, .40])


def slim(p):
    """Warp points of head and jaw: the muzzle tapers, the skull narrows a little."""
    q = np.array(p, float)
    q[..., 0] *= .90 - .20 * smooth(-q[..., 1], .30, .85)
    y = q[..., 1]
    q[..., 1] = np.where(y < -.46, -.46 + (y + .46) * .78, y)
    z = q[..., 2]                                             # a thin lower jaw instead of the wolf's heavy one
    q[..., 2] = np.where(z < -.30, -.30 + (z + .30) * (1 - .74 * smooth(-y, .05, .40)), z)
    return q


def lithe(p):
    q = np.array(p, float); q[..., 0] *= .74
    q[..., 2] = np.where(q[..., 2] < 0, q[..., 2] * .86, q[..., 2] * .80)
    return q


def paint(w, dark=0., red=1.):
    w, k = np.clip(w, 0, 1)[:, None], np.clip(dark, 0, 1)
    k = np.broadcast_to(np.asarray(k, float), len(w))[:, None]
    base, tip = RED * .62 * red * (1 - w) + WHITE * .7 * w, RED * 1.35 * red * (1 - w) + WHITE * w
    return base * (1 - k) + DARK * k, tip * (1 - k) + DARK * 1.6 * k


def build(quality=1., seed=7):
    out = wolf.build(quality * 1.25, seed, scar=False)
    for part in ('head', 'jaw'):
        o = out[part]; r = o['P'][:, 0].copy(); x, y, z = np.abs(r[:, 0]), r[:, 1], r[:, 2]
        if part == 'jaw':
            w, k = smooth(-y, .62, .92), .35 * (1 - smooth(-y, .55, .85))     # only the chin is white; the rest melts into the throat
        else:
            w = smooth(x, .10, .19) * smooth(-z, -.03, .10) + smooth(-z, .16, .22)
            k = .55 * np.exp(-((x - .17) / .045) ** 2 - ((z - .02) / .06) ** 2) * (y < -.35)          # dark line from eye to muzzle
        o['base'], o['tip'] = paint(w, k)
        if part == 'head':                                    # shorter cheek ruff, no mane between the ears
            L = (.80 - .35 * smooth(z, .1, .3) * smooth(y, -.1, .3))[:, None, None]
            o['P'] = o['P'][:, :1] + (o['P'] - o['P'][:, :1]) * L
        else:                                                 # the chin wears real fur, not down
            o['P'] = o['P'][:, :1] + (o['P'] - o['P'][:, :1]) * (1 + .9 * smooth(-y, .4, .8))[:, None, None]
            for a in ('P', 'v'):                              # narrow, so the lips cover it from the side
                q = np.array(o[a], float); q[..., 0] *= .74; o[a] = q
        o['P'], o['v'] = slim(o['P']).astype('f'), slim(o['v'])
    o = out['ear']; r = o['P'][:, 0]
    inner = (r[:, 1] < 0) & (np.abs(r[:, 0]) < .13)
    o['base'], o['tip'] = paint(np.where(inner, .8, 0), np.where(inner, 0, smooth(r[:, 2], .10, .30)))
    for k in ('P', 'v'):
        q = np.asarray(o[k], float) * [.92, 1.0, 1.32]
        q[..., 0] *= .55 + .45 * smooth(q[..., 2], -.10, .16)    # the base tucks into the skull
        o[k] = q.astype('f')
    return out


def build_body(quality=1., seed=17):
    out = wolf_body.build(quality, seed)
    rng = np.random.default_rng(seed)
    o = out['torso']; r = o['P'][:, 0]
    tail = smooth(r[:, 1], 3.8, 4.1)
    w = smooth(-r[:, 2], .42, .80) * (1 - .6 * smooth(r[:, 1], 1.5, 2.4)) + smooth(r[:, 1], 4.72, 4.80) + smooth(-r[:, 2], .15, .40) * (1 - smooth(r[:, 1], .5, .95)) * (1 - smooth(np.abs(r[:, 0]), .28, .42))
    o['base'], o['tip'] = paint(w, .10 * (rng.random(len(r)) < .25))
    L = (.72 - .25 * smooth(r[:, 2], .25, .60) * (1 - tail) + .55 * tail)[:, None, None]
    o['P'] = lithe(o['P'][:, :1] + (o['P'] - o['P'][:, :1]) * L).astype('f'); o['v'] = lithe(o['v'])
    for part in ('front_upper', 'front_lower', 'front_foot', 'hind_upper', 'hind_lower', 'hind_foot'):
        o = out[part]; r = o['P'][:, 0]
        k = np.ones(len(r)) if 'upper' not in part else smooth(-r[:, 2], .35, .75) * (1. if 'front' in part else .7)
        o['base'], o['tip'] = paint(np.zeros(len(r)), k)
        for a in ('P', 'v'):
            o[a] = np.asarray(o[a] * [.72, .80 if 'upper' in part else 1., 1.], 'f')
    return out
