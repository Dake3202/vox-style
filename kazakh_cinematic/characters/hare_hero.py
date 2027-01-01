"""Hero hare bust for dialogue shots. Faces -Y, +X is screen right, Z up. Head about 0.45 wide.

`look` presets keep each character identical in every shot.
"""
import numpy as np
from . import sdf
from .fur import K, groom, scatter
from .hare import ear_fn
from .wolf import smooth

HINGE = np.array([0, -.03, -.085])
EYE = np.array([.091, -.136, .066])
EYE_R = .062
LIPS = -.104                                                  # height of the mouth line
BROW = np.array([.092, -.185, .124])
CORNER = -.240                                                # how far back the mouth is cut

RUST, DARK, PALE = np.array([.270, .110, .042]), np.array([.05, .022, .012]), np.array([.60, .45, .30])
LOOKS = {
    'young': dict(coat=RUST * 1.05, pale=PALE, star=True, iris=((.40, .125, .040), (.14, .034, .014)), lid=(.19, .088, .040)),
    'elder': dict(coat=np.array([.150, .088, .056]), pale=np.array([.36, .29, .22]), star=False, iris=((.50, .130, .045), (.19, .038, .014)), lid=(.130, .076, .048)),
    'old': dict(coat=np.array([.105, .092, .084]), pale=np.array([.42, .39, .36]), star=False, iris=((.34, .17, .075), (.13, .055, .025)), lid=(.115, .092, .080)),
}


def mirror(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q


def skull_fn(p):
    """Whole head with a closed mouth; head_fn and jaw_fn cut it in two along the lips."""
    q = mirror(p)
    d = sdf.ellipsoid(q, (0, .02, .085), (.158, .205, .155))
    d = sdf.union(d, sdf.capsule(q, (0, -.10, .036), (0, -.284, -.036), .127, .080), .08)       # deep, blunt muzzle
    d = sdf.union(d, sdf.ellipsoid(q, (0, -.225, .028), (.050, .125, .062)), .05)               # arched bridge of the nose
    d = sdf.union(d, sdf.ellipsoid(q, (.086, -.050, -.062), (.086, .140, .118)), .08)          # full cheek
    d = sdf.union(d, sdf.ellipsoid(q, (.031, -.322, -.074), (.046, .056, .042)), .025)         # whisker pads
    d = sdf.union(d, sdf.capsule(q, (0, -.08, -.125), (0, -.272, -.124), .082, .049), .04)     # rounded chin
    d = sdf.union(d, sdf.capsule(q, (.050, -.200, .118), (.120, -.130, .126), .012, .012), .08)  # brow
    return sdf.carve(d, sdf.ellipsoid(q, EYE + [.030, -.045, 0], (.050, .045, .036)), .03)


def head_fn(p):
    return sdf.carve(skull_fn(p), np.maximum(p[..., 2] - LIPS, p[..., 1] - CORNER), .006)


def jaw_fn(p):
    inset = .001 + .030 * smooth(p[..., 1], CORNER - .01, CORNER + .06)     # the rear end hides inside the cheeks
    inset = inset + .012 * smooth(-p[..., 1], .24, .34)                     # a small chin, set back under the upper lip
    return sdf.carve(skull_fn(p) + inset, LIPS - .002 - p[..., 2], .016)


def cavity(p):
    """True on the cut faces between head and jaw, a little inside the lips."""
    return (skull_fn(p) < -.010) & (p[..., 2] > LIPS - .022) & (np.abs(p[..., 2] - LIPS) < .09) & (p[..., 1] < CORNER + .02)


def nose_fn(p):
    """Soft triangle, wide on top, running into the split lip."""
    q = mirror(p)
    d = sdf.capsule(q, (0, -.366, -.028), (.019, -.360, -.026), .012, .010)
    d = sdf.union(d, sdf.capsule(q, (0, -.368, -.030), (0, -.374, -.050), .013, .0055), .012)
    return sdf.carve(d, sdf.ellipsoid(q, (.0135, -.376, -.034), (.0055, .008, .0036)), .003)


def body_fn(p, forelegs=True):
    q = mirror(p)
    d = sdf.capsule(q, (0, .065, -.04), (0, .120, -.40), .150, .205)
    d = sdf.union(d, sdf.ellipsoid(q, (0, .13, -.62), (.245, .245, .30)), .14)              # chest and shoulders
    d = sdf.union(d, sdf.ellipsoid(q, (0, .30, -1.00), (.280, .37, .45)), .16)
    d = sdf.union(d, sdf.ellipsoid(q, (.235, .15, -1.15), (.130, .29, .27)), .035)          # haunch
    d = sdf.union(d, sdf.capsule(q, (.25, .06, -1.42), (.265, -.26, -1.42), .056, .050), .03)
    if forelegs:
        d = sdf.union(d, sdf.capsule(q, (.120, .0, -.62), (.098, -.150, -1.34), .080, .044), .04)
        d = sdf.union(d, sdf.ellipsoid(q, (.098, -.205, -1.41), (.052, .100, .042)), .025)
    return d


def limb(p):
    """1 on the forelegs of a sitting hare, 0 elsewhere."""
    k = np.clip((-p[:, 2] - .60) / .74, 0, 1)
    d = np.hypot(np.abs(p[:, 0]) - .105, p[:, 1] + .155 * k)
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

    lip = lambda p: np.where((np.abs(p[:, 2] - LIPS) < .007) & (p[:, 1] < CORNER + .012), .05, 1)       # bare lip line

    def mask(p):
        """Pale lower face: a clean edge from the mouth pads below the eye to the throat."""
        edge = -.030 - .10 * smooth(p[:, 1], -.20, .06)
        return smooth(edge - p[:, 2], -.012, .022)

    v, f = sdf.mesh(head_fn, (-.27, -.44, -.22), (.27, .28, .30), .007)
    P, r = groom(v, f, int(80000 * quality),
                 lambda p: np.stack([p[:, 0] * 1.6, 1 + 0 * p[:, 0], .25 - 1.2 * smooth(p[:, 1], -.15, .1) * smooth(-p[:, 2], -.05, .1)], 1),
                 lambda p: (.012 + .028 * smooth(p[:, 1], -.28, -.05) + .040 * smooth(np.abs(p[:, 0]), .10, .15) * smooth(-p[:, 2], -.02, .06))
                 * (.10 + .90 * smooth(eye_dist(p), .064, .100)) * smooth(np.linalg.norm(p - [0, -.368, -.036], axis=1), .020, .045) * lip(p) * (skull_fn(p) > -.006) + .001,
                 lambda p: np.full(len(p), .18), rng, clump=40, density=lambda c: (eye_dist(c) > .052) * (1 + 1. * (c[:, 1] < -.1)))
    ed = eye_dist(r); x = np.abs(r[:, 0])
    w = np.exp(-((ed - .076) / .012) ** 2) * .75 * smooth(EYE[2] + .03 - r[:, 2], 0, .03)        # light under the eye
    w = np.maximum(w, mask(r))
    if L['star']:
        w = np.maximum(w, 1.1 * (x / .024 + np.abs(r[:, 2] - .170) / .055 < 1) * (r[:, 1] < 0))
    b, t = colour(r, w)
    bridge = smooth(-r[:, 1], .16, .28) * (1 - smooth(x, .02, .06)) * smooth(r[:, 2], -.02, .02) * .35
    k = bridge[:, None]
    out['head'] = dict(v=v, f=f, P=P, base=b * (1 - k), tip=t * (1 - k))
    q, n = scatter(v, f, int(60000 * quality), rng, density=lambda c: ((c[:, 1] < -.08) & (np.abs(c[:, 2] - .125) < .035)) * 1.)
    u = (np.abs(q[:, 0]) - BROW[0]) / .050                                                       # dark brow strokes, thick towards the nose
    keep = (np.abs(u) < 1) & (np.abs(q[:, 2] - BROW[2] + .010 * u ** 2) < .0055 * np.sqrt(np.clip(1 - u, 0, 2)) * np.sqrt(np.clip(1.15 + u, 0, 1)))
    q, n, u = q[keep], n[keep], u[keep]
    side = np.stack([np.sign(q[:, 0]), .35 + 0 * u, .10 + 0 * u], 1) + .45 * n + rng.normal(0, .10, q.shape)
    B = q[:, None] + n[:, None] * .003 + side[:, None] * .020 * np.linspace(0, 1, K)[None, :, None]
    out['brow'] = dict(P=B.astype('f'), base=np.tile(coat * .22, (len(q), 1)), tip=np.tile(coat * .38, (len(q), 1)))
    v, f = sdf.mesh(jaw_fn, (-.15, -.40, -.23), (.15, .04, -.07), .006)
    P, r = groom(v, f, int(14000 * quality), lambda p: np.stack([p[:, 0], .9 + 0 * p[:, 0], -.5 + 0 * p[:, 0]], 1),
                 lambda p: (.012 + .030 * smooth(p[:, 1], -.32, -.1)) * lip(p) * smooth(LIPS - .003 - p[:, 2], 0, .006) + .001, lambda p: np.full(len(p), .2), rng, clump=30)
    b, t = colour(r, np.full(len(r), .95))
    out['jaw'] = dict(v=v, f=f, P=P, base=b, tip=t)
    v, f = sdf.mesh(nose_fn, (-.045, -.40, -.07), (.045, -.33, -.005), .0016)
    out['nose'] = dict(v=v, f=f)
    v, f = sdf.mesh(lambda p: body_fn(p, forelegs), (-.62, -.45, -1.7), (.62, .75, .22), .022)
    P, r = groom(v, f, int(90000 * quality), lambda p: np.stack([p[:, 0] * .7, .05 + 0 * p[:, 0], -1 + 0 * p[:, 0]], 1),
                 lambda p: (.058 + .050 * smooth(-p[:, 2], .15, .5)) * (1 - .72 * np.maximum(limb(p), smooth(-p[:, 2], 1.32, 1.38))), lambda p: np.full(len(p), .30), rng, clump=45, frizz=.10,
                 density=lambda c: np.ones(len(c)) if back else (c[:, 1] < .5) * 1.)          # the back is bare unless a camera sees it
    b, t = colour(r, np.maximum(.95 * smooth(-r[:, 1], -.06, .02) * (1 - smooth(np.abs(r[:, 0]), .055, .115)) * (1 - limb(r)), .45 * smooth(-r[:, 2], 1.30, 1.40)))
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
                 lambda p: np.where((p[:, 1] > -.034) & (np.abs(p[:, 0]) < .085), .020, .034), lambda p: np.full(len(p), .18), rng, clump=25, droop=0)
    k = np.maximum(smooth(r[:, 2], .50, .68), .55 * smooth(np.abs(r[:, 0]), .095, .120))[:, None]
    inner = ((r[:, 1] > -.034) & (np.abs(r[:, 0]) < .085))[:, None]
    b = np.where(inner, coat * .35 + [.170, .075, .055], coat * .8) * (1 - k) + DARK * .4 * k
    out['ear'] = dict(v=v, f=f, P=P, base=b, tip=b * 1.5)
    return out
