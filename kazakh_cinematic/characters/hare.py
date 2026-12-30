"""Hare head and shoulders for foreground, facing +Y (towards the wolf)."""
import numpy as np
from . import sdf
from .fur import groom
from .wolf import smooth


def body_fn(p):
    q = p.copy()
    q[..., 0] = np.abs(q[..., 0])
    d = sdf.ellipsoid(q, (0, 0, 0), (.20, .27, .21))
    d = sdf.union(d, sdf.ellipsoid(q, (0, .235, -.055), (.112, .175, .115)), .09)
    d = sdf.union(d, sdf.ellipsoid(q, (.11, .15, -.09), (.08, .1, .08)), .06)
    d = sdf.union(d, sdf.ellipsoid(q, (.185, .10, .06), (.05, .07, .055)), .04)
    return sdf.union(d, sdf.capsule(q, (0, -.12, -.18), (0, -.25, -.75), .17, .34), .15)


def ear_fn(p):
    z = np.clip(p[..., 2] / .74, 0, 1)
    w = .135 * np.maximum(np.sin(np.pi * np.clip(z * .86 + .14, 0, 1)), 0) ** .7 + .012
    d = (np.linalg.norm(np.stack([p[..., 0] / w, p[..., 1] / (w * .5)], -1), axis=-1) - 1) * w * .5
    d = np.maximum(d, np.maximum(-p[..., 2] - .05, p[..., 2] - .73))
    q = np.stack([p[..., 0] / (w * .8), (p[..., 1] - w * .35) / (w * .5)], -1)
    return sdf.carve(d, (np.linalg.norm(q, axis=-1) - 1) * w * .4, .01)


def eye_dist(p):
    return np.linalg.norm(p - np.stack([np.sign(p[:, 0]) * .19, 0 * p[:, 1] + .117, 0 * p[:, 2] + .063], 1), axis=1)


def build(quality=1.0, seed=3):
    rng = np.random.default_rng(seed)
    n = lambda k: int(k * quality)
    v, f = sdf.mesh(body_fn, (-.65, -.7, -1.2), (.65, .5, .3), .022)
    P, r = groom(v, f, n(70000), lambda p: np.stack([p[:, 0] * .6, -1 + 0 * p[:, 0], -.9 * smooth(-p[:, 2], -.1, .25)], 1),
                 lambda p: (.045 + .10 * smooth(-p[:, 1], -.12, .2)) * (.12 + .88 * smooth(eye_dist(p), .060, .125)), lambda p: np.full(len(p), .22), rng, clump=40,
                 density=lambda c: (np.linalg.norm(c - np.stack([np.sign(c[:, 0]) * .205, 0 * c[:, 1] + .115, 0 * c[:, 2] + .062], 1), axis=1) > .050) * 1.)
    belly = smooth(-r[:, 2], .02, .2)[:, None] * smooth(r[:, 1], -.1, .1)[:, None]
    rust, dark, pale = np.array([.225, .098, .043]), np.array([.05, .022, .012]), np.array([.42, .27, .16])
    streak = (rng.random((len(r), 1)) < .25)
    eye = np.stack([np.sign(r[:, 0]) * .205, 0 * r[:, 1] + .115, 0 * r[:, 2] + .062], 1)
    ring = np.exp(-((np.linalg.norm(r - eye, axis=1) - .066) / .016) ** 2)[:, None] * .8       # pale eye ring
    lip = smooth(r[:, 1], .27, .38)[:, None] * smooth(-r[:, 2], .02, .09)[:, None]             # pale muzzle
    belly = np.maximum(np.maximum(belly, ring), lip)
    base = np.where(streak, dark, rust * .75) * (1 - belly) + pale * .7 * belly
    out = {'body': dict(v=v, f=f, P=P, base=base, tip=rust * 1.5 * (1 - belly) + pale * belly)}
    v, f = sdf.mesh(ear_fn, (-.2, -.14, -.08), (.2, .14, .78), .010)
    P, r = groom(v, f, n(20000), lambda p: np.stack([p[:, 0], 0 * p[:, 0], 1 + 0 * p[:, 0]], 1),
                 lambda p: np.where((p[:, 1] > 0) & (np.abs(p[:, 0]) < .07), .012, .032), lambda p: np.full(len(p), .18), rng, clump=25, droop=0)
    t = np.maximum(smooth(r[:, 2], .50, .68), .75 * smooth(np.abs(r[:, 0]), .085, .115))[:, None]
    inner = ((r[:, 1] > .0) & (np.abs(r[:, 0]) < .075))[:, None]
    base = np.where(inner, [.40, .135, .115], rust * .8) * (1 - t) + dark * .4 * t
    out['ear'] = dict(v=v, f=f, P=P, base=base, tip=base * 1.5)
    return out
