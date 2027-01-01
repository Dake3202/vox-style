"""Vixen: the wolf's sculpt re-proportioned (narrow muzzle, tall ears, light body) under a red coat with black stockings."""
import numpy as np
from . import sdf, wolf, wolf_body
from .fur import groom
from .wolf import smooth

RED = np.array([.340, .080, .016])
WHITE = np.array([.60, .50, .40])
SOOT = np.array([.016, .011, .010])


HINGE = wolf.HINGE
EYE = np.array([.150, -.400, .085])
EYE_R = .072
CORNER = -.46                                                 # where the smile ends
NOSE_AT = (0, -1.128, -.128)


def lips(y):
    """Height of the mouth line: level along the muzzle, curling up at the corner."""
    return -.226 + .060 * smooth(y, -.80, CORNER)


def skull_fn(p):
    """Whole head with a closed mouth: a slender muzzle between broad cheeks."""
    q = np.array(p, 'f'); q[..., 0] = np.abs(q[..., 0])
    d = sdf.ellipsoid(q, (0, .05, .095), (.315, .40, .270))
    d = sdf.union(d, sdf.ellipsoid(q, (.165, .00, -.060), (.125, .28, .140)), .15)
    d = sdf.union(d, sdf.capsule(q, (0, -.28, -.015), (0, -1.05, -.168), .190, .064), .15)
    d = sdf.union(d, sdf.ellipsoid(q, (.036, -1.03, -.196), (.050, .11, .044)), .04)            # whisker pads
    d = sdf.union(d, sdf.capsule(q, (0, -.20, -.140), (0, -.975, -.240), .110, .036), .09)      # chin
    d = sdf.union(d, sdf.capsule(q, (.090, -.50, .120), (.195, -.39, .148), .014, .014), .11)    # brow
    return sdf.carve(d, sdf.ellipsoid(q, EYE + [.03, -.05, 0], (.060, .055, .036)), .035)


def head_fn(p):
    return sdf.carve(skull_fn(p), np.maximum(p[..., 2] - lips(p[..., 1]), p[..., 1] - CORNER), .008)


def jaw_fn(p):
    inset = .001 + .055 * smooth(p[..., 1], CORNER - .02, CORNER + .10)       # the rear end hides inside the cheeks
    return sdf.carve(skull_fn(p) + inset, lips(p[..., 1]) - .003 - p[..., 2], .005)


def cavity(p):
    """True on the cut faces between head and jaw, a little inside the lips."""
    return (skull_fn(p) < -.016) & (np.abs(p[..., 2] - lips(p[..., 1])) < .05) & (p[..., 1] < CORNER + .03)


def teeth():
    """(base, tip, radius, part): a fine sawtooth row just inside the lips, one longer fang each side."""
    X = np.linspace(0, .3, 301); T = []
    for i, y in enumerate(np.linspace(-1.035, -.56, 9)):
        z = lips(y); g = np.stack([X, 0 * X + y, 0 * X + z], 1)
        x = X[skull_fn(g) < 0].max() - .013
        for s in (-1, 1):
            fang = i == 1
            T.append(((s * x, y, z + .010), (s * x, y - .006, z - (.066 if fang else .026)), .016 if fang else .012, 'head'))
            T.append(((s * (x - .012), y + .028, z - .012), (s * (x - .012), y + .024, z + (.034 if fang else .016)), .013 if fang else .010, 'jaw'))
    for i in range(2):
        for s in (-1, 1):
            T.append(((s * (.010 + .017 * i), -1.092 + .008 * i, lips(-1.1) + .006), (s * (.010 + .017 * i), -1.096 + .008 * i, lips(-1.1) - .015), .008, 'head'))
    return T


NECK = np.array([0, 1.10, -.16])                              # where the neck leaves the shoulders


def torso_fn(p):
    """The wolf's trunk without its forward neck; neck_fn replaces it."""
    q = p.copy(); q[..., 0] = np.abs(q[..., 0])
    d = sdf.ellipsoid(q, (0, 1.42, -.24), (.52, .66, .72))
    d = sdf.union(d, sdf.capsule(q, (0, 1.7, -.12), (0, 2.75, .02), .60, .47, (.86, 1, 1)), .25)
    d = sdf.union(d, sdf.ellipsoid(q, (0, 3.22, .0), (.42, .64, .50)), .2)
    d = sdf.union(d, sdf.ellipsoid(q, (.32, 1.42, -.26), (.24, .38, .60)), .13)
    d = sdf.union(d, sdf.ellipsoid(q, (.28, 3.20, -.28), (.24, .46, .56)), .14)
    d = sdf.union(d, sdf.capsule(q, (0, 3.70, .18), (0, 4.45, -.42), .13, .15), .12)
    return sdf.union(d, sdf.capsule(q, (0, 4.45, -.42), (0, 4.95, -1.15), .15, .05), .10)


def neck_fn(p):
    """Slender neck along +Z, one unit long; the rig stretches it from the shoulders to the skull."""
    return sdf.capsule(p, (0, 0, -.05), (0, 0, .92), .38, .205, (.78, 1, 1))


def lithe(p):
    q = np.array(p, float); q[..., 0] *= .74
    q[..., 2] = np.where(q[..., 2] < 0, q[..., 2] * .86, q[..., 2] * .80)
    return q


def paint(w, dark=0., red=1.):
    w, k = np.clip(w, 0, 1)[:, None], np.clip(dark, 0, 1)
    k = np.broadcast_to(np.asarray(k, float), len(w))[:, None]
    base, tip = RED * .62 * red * (1 - w) + WHITE * .7 * w, RED * 1.35 * red * (1 - w) + WHITE * w
    return base * (1 - k) + SOOT * k, tip * (1 - k) + SOOT * 2.2 * k


def build(quality=1., seed=7):
    rng = np.random.default_rng(seed)
    out = wolf.build(quality * 1.25, seed, scar=False, only=('ear',))
    eye_dist = lambda p: np.linalg.norm(p - np.stack([np.sign(p[:, 0]) * EYE[0], 0 * p[:, 1] + EYE[1], 0 * p[:, 2] + EYE[2]], 1), axis=1)
    lip = lambda p: np.where((np.abs(p[:, 2] - lips(p[:, 1])) < .011) & (p[:, 1] < CORNER + .01), .06, 1)
    edge = lambda y: np.interp(y, [-1.1, -.75, -.45, -.10, .20], [-.165, -.110, -.065, -.075, -.20])        # white below this line

    v, f = sdf.mesh(head_fn, (-.55, -1.22, -.42), (.55, .60, .52), .014)

    def flow(p):
        back = smooth(p[:, 1], -.70, -.1)
        return np.stack([p[:, 0] * (1.2 + 1.4 * back), .9 + 0 * p[:, 0], .30 * smooth(p[:, 2], .1, .4) - .85 * back * smooth(-p[:, 2], -.10, .12)], 1)

    def length(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
        L = .020 + .060 * smooth(y, -.80, -.2) + .125 * smooth(y, -.36, -.02) * smooth(x, .17, .30) * smooth(-z, -.10, .06)
        L = L * (.10 + .90 * smooth(eye_dist(p), .072, .125)) * smooth(np.linalg.norm(p - NOSE_AT, axis=1), .055, .11)
        return L * lip(p) * (skull_fn(p) > -.010) + .0015

    P, r = groom(v, f, int(150000 * quality), flow, length, lambda p: .15 + .16 * smooth(p[:, 1], -.35, .1), rng, clump=45, density=lambda c: (eye_dist(c) > .060) * (1 + 1.3 * (c[:, 1] < -.2)))
    x, y, z = np.abs(r[:, 0]), r[:, 1], r[:, 2]
    w = smooth(edge(y) - z, -.012, .022)
    d = eye_dist(r)
    k = .80 * np.exp(-((d - .078) / .022) ** 2) * smooth(z - EYE[2], -.05, .02)                                 # dark liner over the eye
    tear = np.abs((z - EYE[2]) - .36 * (y - EYE[1]) + .02)
    k = np.maximum(k, .60 * (1 - smooth(tear, .010, .030)) * (y < EYE[1] - .04) * (y > EYE[1] - .26) * (w < .5))   # streak running to the muzzle
    k = np.maximum(k, .72 * smooth(z, .27, .345) * smooth(y, -.12, .02))                                       # the crown between the ears catches the full rim light
    base, tip = paint(w, k)
    out['head'] = dict(v=v, f=f, P=P, base=base, tip=tip)
    v, f = sdf.mesh(jaw_fn, (-.36, -1.08, -.42), (.36, .02, -.12), .010)
    P, r = groom(v, f, int(26000 * quality), lambda p: np.stack([p[:, 0] * 1.3, .9 + 0 * p[:, 0], -.45 + 0 * p[:, 0]], 1),
                 lambda p: (.020 + .070 * smooth(p[:, 1], -.90, -.4)) * lip(p) * smooth(lips(p[:, 1]) - .004 - p[:, 2], 0, .010) + .0015, lambda p: np.full(len(p), .2), rng, clump=35)
    base, tip = paint(np.ones(len(r)))
    out['jaw'] = dict(v=v, f=f, P=P, base=base, tip=tip)
    o = out['ear']; r = o['P'][:, 0]
    inner = (r[:, 1] < 0) & (np.abs(r[:, 0]) < .13)
    o['base'], o['tip'] = paint(np.where(inner, .8 * smooth(r[:, 2], .04, .20), 0), np.where(inner, 0, smooth(r[:, 2], .10, .30)))
    for k in ('P', 'v'):
        q = np.asarray(o[k], float) * [.92, 1.0, 1.32]
        q[..., 0] *= .40 + .60 * smooth(q[..., 2], -.10, .20)    # the base tucks into the skull
        o[k] = q.astype('f')
    return out


def build_body(quality=1., seed=17):
    out = wolf_body.build(quality, seed, torso_fn)
    rng = np.random.default_rng(seed)
    v, f = sdf.mesh(neck_fn, (-.45, -.55, -.55), (.45, .55, 1.25), .025)
    P, r = groom(v, f, int(60000 * quality), lambda p: np.stack([p[:, 0] * .5, -.15 + 0 * p[:, 0], -1 + 0 * p[:, 0]], 1),
                 lambda p: .13 + .10 * smooth(-p[:, 1], .0, .3) * smooth(-p[:, 2], -.6, .0), lambda p: np.full(len(p), .24), rng, clump=60, frizz=.10)
    b, t = paint(smooth(-r[:, 1], .02, .10) * (1 - smooth(np.abs(r[:, 0]), .13, .20)))          # white bib
    out['neck'] = dict(v=v, f=f, P=P, base=b, tip=t)
    o = out['torso']; r = o['P'][:, 0]
    tail = smooth(r[:, 1], 3.8, 4.1)
    w = smooth(-r[:, 2], .42, .80) * (1 - .6 * smooth(r[:, 1], 1.5, 2.4)) + smooth(r[:, 1], 4.72, 4.80) + smooth(-r[:, 2], -.05, .12) * (1 - smooth(r[:, 1], 1.0, 1.25)) * (1 - smooth(np.abs(r[:, 0]), .28, .42))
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
