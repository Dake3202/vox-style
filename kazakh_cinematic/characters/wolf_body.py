"""Wolf torso and legs in the head's units: the head of characters.wolf sits at the front, body runs along +Y."""
import numpy as np
from . import sdf
from .fur import groom
from .wolf import CHAR, DARK, GREY, PALE, smooth

GROUND = -2.45
# joint positions (x for the right side): hip, knee (stifle / elbow) and ankle (hock / wrist); paws end on GROUND
FRONT = dict(at=np.array([.37, 1.42, -.50]), upper=np.array([0, .20, -.60]), lower=np.array([0, -.12, -.88]), foot=np.array([0, -.07, -.32]))
HIND = dict(at=np.array([.33, 3.30, -.22]), upper=np.array([0, -.34, -.80]), lower=np.array([0, .60, -.58]), foot=np.array([0, -.10, -.70]))


def blunt(p):
    """Warp head points for a full wolf: a shorter, deeper muzzle than the foreshortened bust needs."""
    q = np.array(p, float)
    y, z = q[..., 1].copy(), q[..., 2].copy()
    over = np.maximum(z - np.interp(-y, [.30, .42, .58, .75], [.50, .215, .140, .115]), 0)      # in profile the brows must run into the bridge of the nose
    z = z - .78 * over
    k = smooth(-y, .35, .75)
    q[..., 1] = np.where(y < -.46, -.46 + (y + .46) * .70, y)
    q[..., 0] *= 1 + .10 * k
    q[..., 2] = z + k * (.22 * np.clip(z + .22, 0, 1) + .20 * np.clip(z + .33, -1, 0))
    s = smooth(-y, .70, 1.0) * (z < -.29)                                # the chin tapers and rounds
    q[..., 2] += s * .45 * (-.30 - np.minimum(q[..., 2], -.30))
    return q


def profile(T):
    """Reshape a built torso so its outline reads as a wolf from the side: level withers, a smooth nape and a short throat ruff."""
    def low(p):
        q = np.array(p, float); z = q[..., 2]
        q[..., 2] = np.where(z > .28, .28 + (z - .28) * (1 - .55 * smooth(q[..., 1], .5, 1.1) * (1 - smooth(q[..., 1], 2.0, 2.8))), z)
        return q
    r = T['P'][:, :1]
    top = smooth(r[..., 2], .25, .50) * (1 - smooth(r[..., 1], 2.6, 3.4)); throat = (1 - smooth(r[..., 1], .7, 1.3)) * smooth(-r[..., 2], .0, .3)
    hair = r + (T['P'] - r) * (1 - .60 * top - .62 * throat)[..., None]
    return dict(T, v=low(T['v']), P=low(hair).astype('f'))


def torso_fn(p):
    q = p.copy(); q[..., 0] = np.abs(q[..., 0])
    d = sdf.capsule(q, (0, .22, -.06), (0, 1.35, -.06), .47, .62, (.90, 1, 1))      # thick neck, level with the withers
    d = sdf.union(d, sdf.ellipsoid(q, (0, 1.50, -.36), (.56, .84, .78)), .25)
    d = sdf.union(d, sdf.capsule(q, (0, 1.7, -.10), (0, 2.75, .04), .66, .49, (.86, 1, 1)), .25)
    d = sdf.union(d, sdf.ellipsoid(q, (0, 3.22, .02), (.44, .66, .52)), .2)
    d = sdf.union(d, sdf.ellipsoid(q, (.34, 1.44, -.26), (.25, .40, .62)), .13)      # shoulder blades
    d = sdf.union(d, sdf.ellipsoid(q, (.28, 3.20, -.28), (.24, .46, .58)), .14)      # thighs
    d = sdf.union(d, sdf.capsule(q, (0, 3.70, .18), (0, 4.45, -.42), .13, .15), .12)
    return sdf.union(d, sdf.capsule(q, (0, 4.45, -.42), (0, 4.95, -1.15), .15, .05), .10)


def upper_fn(seg, r0, r1):
    return lambda p: sdf.capsule(p, (0, 0, .05), tuple(seg), r0, r1, (.62, 1, 1))


def lower_fn(seg, r0, r1):
    """Forearm or shin: the muscle sits high, the joint below is lean."""
    seg = np.asarray(seg, float)
    return lambda p: sdf.union(sdf.capsule(p, (0, 0, 0), tuple(seg), r0 * .82, r1, (.80, 1, 1)),
                               sdf.capsule(p, (0, .02, 0), tuple(seg * .45), r0, r1, (.72, 1, 1)), .06)


def foot_fn(seg, r):
    """Pastern or hind cannon plus a broad paw: toes point to -Y, a heel pad behind, claws in front."""
    def fn(p):
        _, y, z = seg
        d = sdf.capsule(p, (0, 0, 0), (0, y, z), r, r * .92, (.84, 1, 1))
        d = sdf.union(d, sdf.ellipsoid(p, (0, y - .07, z - .02), (.150, .20, .115)), .06)
        for i in (-1.5, -.5, .5, 1.5):
            d = sdf.union(d, sdf.ellipsoid(p, (i * .080, y - .25 + .045 * abs(i), z - .045), (.058, .125, .082)), .025)
        return d
    return fn


def paint(root, w):
    w = np.clip(w, 0, 1)[:, None]
    return DARK * (1 - w) + (CHAR * .4 + GREY * .6) * w, CHAR * 1.15 * (1 - w) + PALE * .8 * w


def shade(part, k):
    """The coat pales evenly down the leg (k: 0 at the upper joint, 1 at the lower one), so the joints leave no seam."""
    a, b = dict(upper=(.10, .16), lower=(.16, .27), foot=(.27, .42))[part.split('_')[1]]
    return a + (b - a) * smooth(k, 0., 1.)


def build(quality=1., seed=17, torso_fn=torso_fn):
    rng = np.random.default_rng(seed)
    out = {}
    v, f = sdf.mesh(torso_fn, (-.95, -.25, -1.45), (.95, 5.1, 1.05), .045)
    ridge = lambda p: smooth(p[:, 2], .25, .60) * (1 - smooth(np.abs(p[:, 0]), .10, .38))
    ruff = lambda p: 1 - smooth(p[:, 1], 1.1, 1.9)
    tail = lambda p: smooth(p[:, 1], 3.8, 4.1)
    P, r = groom(v, f, int(170000 * quality),
                 lambda p: np.stack([p[:, 0] * .25, 1 + 0 * p[:, 0], -.55 * smooth(-p[:, 2], -.2, .5) - .7 * tail(p)], 1),
                 lambda p: .16 + .22 * ruff(p) * (1 - .35 * smooth(p[:, 2], .10, .45)) * (1 - .45 * smooth(-p[:, 1], -.75, -.35)) + (.04 + .10 * (1 - smooth(p[:, 1], 1.4, 2.6))) * ridge(p) * (1 - tail(p)) + .08 * smooth(-p[:, 2], .35, .8) + .30 * tail(p),
                 lambda p: .18 + (.05 + .12 * (1 - smooth(p[:, 1], 1.4, 2.6))) * ridge(p) + .08 * ruff(p) + .10 * tail(p), rng, clump=95, droop=.25, frizz=.13, pull=.85)
    w = .42 * smooth(-r[:, 2], .30, .85) + .30 * ruff(r) * smooth(-r[:, 2], -.05, .45) + .14 * (rng.random(len(r)) < .2)
    b, t = paint(r, w)
    out['torso'] = dict(v=v, f=f, P=P, base=b, tip=t)
    for name, L, r0, r1, l0, l1, rf in (('front', FRONT, .30, .19, .175, .118, .112), ('hind', HIND, .42, .20, .200, .125, .118)):
        for part, fn, seg, n, ln in ((f'{name}_upper', upper_fn(L['upper'], r0, r1), L['upper'], 26000, .15), (f'{name}_lower', lower_fn(L['lower'], l0, l1), L['lower'], 22000, .115),
                                     (f'{name}_foot', foot_fn(L['foot'], rf), L['foot'], 16000, .045)):
            lo, hi = np.minimum(0, seg) - [.42, .50, .50], np.maximum(0, seg) + [.42, .46, .46]
            v, f = sdf.mesh(fn, lo, hi, .022)
            down = np.asarray(seg, float) / np.linalg.norm(seg)
            P, r = groom(v, f, int(n * quality), lambda p: down + [0, .30, 0] + 0 * p,
                         lambda p, ln=ln, z=seg[2]: ln * (.6 + .4 * smooth(p[:, 2], -.6, -.1)) + (.075 * smooth(p[:, 2], z * .75, z * .05) if 'foot' in part else 0) + (.11 if 'foot' not in part else .02) * smooth(p[:, 1] - seg[1] * np.clip(p[:, 2] / seg[2], 0, 1), .03, .16),      # feathering behind
                         lambda p: np.full(len(p), .20), rng, clump=45)
            b, t = paint(r, shade(part, r[:, 2] / seg[2]) + .14 * (rng.random(len(r)) < .2))
            out[part] = dict(v=v, f=f, P=P, base=b, tip=t)
    return out
