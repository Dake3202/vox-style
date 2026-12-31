"""Hero hare bust for dialogue shots. Faces -Y, +X is screen right, Z up. Head about 0.45 wide.

`look` presets keep each character identical in every shot.
"""
import numpy as np
from . import sdf
from .fur import groom
from .hare import ear_fn
from .wolf import smooth

HINGE = np.array([0, -.03, -.095])
EYE = np.array([.126, -.132, .088])
EYE_R = .058

RUST, DARK, PALE = np.array([.225, .098, .043]), np.array([.05, .022, .012]), np.array([.46, .32, .20])
LOOKS = {
    'young': dict(coat=RUST * 1.05, pale=PALE, star=True, iris=((.62, .115, .040), (.24, .030, .012)), lid=(.19, .088, .040)),
    'elder': dict(coat=np.array([.150, .088, .056]), pale=np.array([.36, .29, .22]), star=False, iris=((.50, .130, .045), (.19, .038, .014)), lid=(.130, .076, .048)),
    'old': dict(coat=np.array([.105, .092, .084]), pale=np.array([.42, .39, .36]), star=False, iris=((.34, .17, .075), (.13, .055, .025)), lid=(.115, .092, .080)),
}


def mirror(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q


def head_fn(p):
    q = mirror(p)
    d = sdf.ellipsoid(q, (0, .02, .09), (.200, .235, .195))
    d = sdf.union(d, sdf.capsule(q, (0, -.13, .015), (0, -.345, -.050), .148, .088, (1, 1, .95)), .10)
    d = sdf.union(d, sdf.ellipsoid(q, (.105, -.09, -.055), (.085, .13, .10)), .08)
    d = sdf.union(d, sdf.ellipsoid(q, (.040, -.375, -.078), (.052, .066, .046)), .03)
    d = sdf.union(d, sdf.capsule(q, (.085, -.195, .160), (.165, -.10, .178), .030, .032), .06)
    d = sdf.carve(d, sdf.ellipsoid(q, EYE + [.012, -.03, 0], (.066, .060, .052)), .03)
    roof = q[..., 2] + .122
    return np.where(q[..., 1] < -.10, sdf.carve(d, roof, .015), d)


def jaw_fn(p):
    d = sdf.capsule(p, (0, -.05, -.150), (0, -.335, -.148), .082, .040, (1.1, 1, .85))
    return sdf.carve(d, sdf.capsule(p, (0, -.08, -.105), (0, -.33, -.112), .058, .026), .012)


def body_fn(p, forelegs=True):
    q = mirror(p)
    d = sdf.capsule(q, (0, .06, -.02), (0, .14, -.62), .165, .235)
    d = sdf.union(d, sdf.ellipsoid(q, (0, .24, -.98), (.32, .37, .50)), .18)
    d = sdf.union(d, sdf.ellipsoid(q, (.235, .13, -1.14), (.125, .27, .26)), .05)          # haunch
    d = sdf.union(d, sdf.capsule(q, (.27, .06, -1.42), (.275, -.24, -1.42), .062, .056), .03)
    if forelegs:
        d = sdf.union(d, sdf.capsule(q, (.115, .0, -.60), (.110, -.155, -1.34), .100, .056), .045)
        d = sdf.union(d, sdf.ellipsoid(q, (.110, -.215, -1.41), (.064, .110, .046)), .03)
    return d


def limb(p):
    """1 on the forelegs of a sitting hare, 0 elsewhere."""
    k = np.clip((-p[:, 2] - .60) / .74, 0, 1)
    d = np.hypot(np.abs(p[:, 0]) - .112, p[:, 1] + .155 * k)
    return (1 - smooth(d, .075, .115)) * smooth(-p[:, 2], .72, .88)


def eye_dist(p):
    return np.linalg.norm(p - np.stack([np.sign(p[:, 0]) * EYE[0], 0 * p[:, 1] + EYE[1], 0 * p[:, 2] + EYE[2]], 1), axis=1)


def build(look, quality=1., seed=21, back=False, forelegs=True):
    L = LOOKS[look]
    coat, pale = L['coat'], L['pale']
    rng = np.random.default_rng(seed)
    out = {}

    def colour(r, w):
        streak = rng.random((len(r), 1)) < .22
        w = np.clip(w, 0, 1)[:, None]
        return np.where(streak, DARK, coat * .75) * (1 - w) + pale * .7 * w, coat * 1.5 * (1 - w) + pale * w

    v, f = sdf.mesh(head_fn, (-.32, -.50, -.22), (.32, .32, .34), .009)
    P, r = groom(v, f, int(70000 * quality),
                 lambda p: np.stack([p[:, 0] * 1.6, 1 + 0 * p[:, 0], .25 - 1.2 * smooth(p[:, 1], -.15, .1) * smooth(-p[:, 2], -.05, .1)], 1),
                 lambda p: (.016 + .038 * smooth(p[:, 1], -.30, -.05) + .045 * smooth(np.abs(p[:, 0]), .13, .19) * smooth(-p[:, 2], -.03, .06))
                 * (.12 + .88 * smooth(eye_dist(p), .060, .100)) * smooth(np.linalg.norm(p - [0, -.435, -.040], axis=1), .022, .05)
                 * np.where((p[:, 2] < -.117) & (p[:, 1] < -.12), .06, 1) + .001,
                 lambda p: np.full(len(p), .20), rng, clump=40, density=lambda c: (eye_dist(c) > .054) * (1 + 1. * (c[:, 1] < -.1)))
    ed = eye_dist(r)
    w = np.exp(-((ed - .082) / .016) ** 2) * .85
    w = np.maximum(w, smooth(-r[:, 2], .015, .07) * smooth(-r[:, 1], .02, .2))
    w = np.maximum(w, .9 * smooth(-r[:, 1], .33, .40) * smooth(-r[:, 2], .0, .05))
    if L['star']:
        w = np.maximum(w, 1.1 * (np.abs(r[:, 0]) / .028 + np.abs(r[:, 2] - .185) / .062 < 1) * (r[:, 1] < 0))
    b, t = colour(r, w)
    bridge = (smooth(-r[:, 1], .16, .28) * (1 - smooth(np.abs(r[:, 0]), .03, .08)) * smooth(r[:, 2], -.02, .03) * .45)[:, None]
    out['head'] = dict(v=v, f=f, P=P, base=b * (1 - bridge), tip=t * (1 - bridge))
    v, f = sdf.mesh(jaw_fn, (-.16, -.42, -.27), (.16, .08, -.06), .007)
    P, r = groom(v, f, int(12000 * quality), lambda p: np.stack([p[:, 0], .9 + 0 * p[:, 0], -.5 + 0 * p[:, 0]], 1),
                 lambda p: (.014 + .035 * smooth(p[:, 1], -.34, -.1)) * smooth(-p[:, 2], .118, .140) + .001, lambda p: np.full(len(p), .2), rng, clump=30)
    b, t = colour(r, np.full(len(r), .95))
    out['jaw'] = dict(v=v, f=f, P=P, base=b, tip=t)
    v, f = sdf.mesh(lambda p: body_fn(p, forelegs), (-.62, -.45, -1.7), (.62, .75, .22), .022)
    P, r = groom(v, f, int(90000 * quality), lambda p: np.stack([p[:, 0] * .7, .05 + 0 * p[:, 0], -1 + 0 * p[:, 0]], 1),
                 lambda p: (.075 + .075 * smooth(-p[:, 2], .1, .5)) * (1 - .72 * np.maximum(limb(p), smooth(-p[:, 2], 1.32, 1.38))), lambda p: np.full(len(p), .30), rng, clump=45, frizz=.10,
                 density=lambda c: np.ones(len(c)) if back else (c[:, 1] < .5) * 1.)          # the back is bare unless a camera sees it
    b, t = colour(r, np.maximum(.85 * smooth(-r[:, 1], -.02, .10) * (1 - smooth(np.abs(r[:, 0]), .05, .15)) * (1 - limb(r)), .45 * smooth(-r[:, 2], 1.30, 1.40)))
    gap = (.55 * smooth(-r[:, 2], .85, 1.0) * (1 - limb(r)) * (np.abs(r[:, 0]) < .20) * (r[:, 1] < .15))[:, None]      # shade behind the forelegs
    b, t = b * (1 - gap), t * (1 - gap)
    out['body'] = dict(v=v, f=f, P=P, base=b, tip=t)
    if back:
        v, f = sdf.mesh(lambda p: sdf.ellipsoid(p, (0, .60, -1.22), (.11, .12, .13)), (-.2, .4, -1.45), (.2, .8, -1.), .02)
        P, r = groom(v, f, int(5000 * quality), lambda p: p - [0, .45, -1.25], lambda p: np.full(len(p), .11), lambda p: np.full(len(p), .7), rng, clump=20)
        b, t = colour(r, np.full(len(r), .9))
        out['tail'] = dict(v=v, f=f, P=P, base=b, tip=t)
    v, f = sdf.mesh(ear_fn, (-.2, -.14, -.08), (.2, .14, .78), .010)
    P, r = groom(v, f, int(20000 * quality), lambda p: np.stack([p[:, 0], 0 * p[:, 0], 1 + 0 * p[:, 0]], 1),
                 lambda p: np.where((p[:, 1] > -.034) & (np.abs(p[:, 0]) < .085), .010, .034), lambda p: np.full(len(p), .18), rng, clump=25, droop=0)
    k = np.maximum(smooth(r[:, 2], .50, .68), .55 * smooth(np.abs(r[:, 0]), .095, .120))[:, None]
    inner = ((r[:, 1] > -.034) & (np.abs(r[:, 0]) < .085))[:, None]
    b = np.where(inner, [.34, .120, .100], coat * .8) * (1 - k) + DARK * .4 * k
    out['ear'] = dict(v=v, f=f, P=P, base=b, tip=b * 1.5)
    return out
