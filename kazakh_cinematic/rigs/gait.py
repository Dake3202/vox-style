"""Animal locomotion: planted feet, two-bone leg IK and a flexing spine. Pure numpy; angles are rotations about X.

A gait is described over one cycle w. The body travels `cycle` units per cycle and every paw stays nailed to the
spot where it lands until it lifts off, so nothing skates. Bodies face -Y; "forward" offsets are positive.
"""
import numpy as np
from scipy.interpolate import CubicSpline


def smooth(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def curve(*keys):
    """Smooth periodic curve through (phase, value) keys."""
    k = sorted(keys)
    f = CubicSpline([a for a, _ in k] + [k[0][0] + 1], [b for _, b in k] + [k[0][1]], bc_type='periodic')
    return lambda w: float(f(k[0][0] + (w - k[0][0]) % 1))


ZERO = lambda w: 0.
# land: phase at which the (left, right) paw touches down; duty: share of the cycle it carries weight
# surge, rise, pitch (+ nose down), arch (+ rump tucked under): the body's own movement around its steady travel
HOP = dict(front=dict(land=(.40, .47), duty=(.68, .66), lift=.17, push=.75, fold=1.25), hind=dict(land=(.80, .82), duty=(.55, .54), lift=.20, push=1.05, fold=1.15),
           surge=curve((0, -.10), (.22, -.02), (.42, .06), (.62, .05), (.82, -.04)), rise=curve((0, -.13), (.18, -.05), (.36, .05), (.52, -.02), (.68, .02), (.84, -.07)),
           pitch=curve((0, -.04), (.20, -.24), (.38, -.06), (.55, .13), (.72, .22), (.87, .08)), arch=curve((0, .62), (.20, .15), (.36, -.12), (.52, .05), (.70, .60), (.86, .78)))
# reach: how far a paw swings out past its next (front) or last (hind) print while in the air, in cycles
RUN = dict(front=dict(land=(.44, .53), duty=(.22, .22), lift=.34, push=.90, fold=1.60, reach=.085), hind=dict(land=(.94, .98), duty=(.22, .22), lift=.26, push=1.25, fold=1.3, reach=.10),
           surge=ZERO, rise=curve((0, -.10), (.14, -.06), (.32, .17), (.50, -.06), (.64, -.05), (.82, .11)),
           pitch=curve((0, .02), (.15, -.24), (.32, -.06), (.50, .19), (.66, .17), (.84, .08)), arch=curve((0, .90), (.18, .02), (.33, -.34), (.50, -.05), (.70, .62), (.86, 1.10)))
WALK = dict(front=dict(land=(.25, .75), duty=(.64, .64), lift=.26, push=.60, fold=1.15), hind=dict(land=(.0, .5), duty=(.64, .64), lift=.20, push=.55, fold=.75),
            surge=ZERO, rise=lambda w: .028 * np.cos(4 * np.pi * (w - .07)), pitch=lambda w: .012 * np.sin(4 * np.pi * (w - .05)), arch=lambda w: .03 * np.sin(4 * np.pi * w))
GALLOP = dict(front=dict(land=(.45, .57), duty=(.25, .25), lift=.62, push=.90, fold=1.55, reach=.075), hind=dict(land=(.95, .04), duty=(.26, .26), lift=.48, push=.95, fold=1.05, reach=.085),
              surge=ZERO, rise=curve((0, -.20), (.20, -.04), (.37, .20), (.56, -.17), (.72, -.02), (.86, .15)),
              pitch=curve((0, .04), (.18, -.19), (.36, -.07), (.56, .17), (.74, .16), (.88, .08)), arch=curve((0, .60), (.20, .0), (.36, -.28), (.56, .0), (.76, .55), (.90, .82)))
GAITS = dict(hop=HOP, run=RUN, walk=WALK, gallop=GALLOP)


def rot(a, y, z):
    c, s = np.cos(a), np.sin(a)
    return np.array([y * c - z * s, y * s + z * c])


class Spine:
    """Torso bent in its own profile between y0 and y1; the front stays where it is."""

    def __init__(self, y0, y1, z0, end):
        self.y0, self.y1, self.z0 = y0, y1, z0
        self.g = np.linspace(y0, end, 160)
        self.set(0.)

    def set(self, arch):
        a = -arch * smooth((self.g - self.y0) / (self.y1 - self.y0)); d = np.diff(self.g)
        m = .5 * (a[1:] + a[:-1])
        self.a, self.cy, self.cz = a, self.y0 + np.r_[0, np.cumsum(np.cos(m) * d)], np.r_[0, np.cumsum(np.sin(m) * d)]

    def __call__(self, y, z, ref=None):
        """Bent positions; `ref` holds the spine station each point is attached to (default: its own y)."""
        ref = y if ref is None else ref
        a = np.interp(ref, self.g, self.a, left=0.); r = np.clip(ref, self.y0, self.g[-1])
        cy, cz = np.interp(r, self.g, self.cy), np.interp(r, self.g, self.cz)
        dy, dz = y - r, z - self.z0; c, s = np.cos(a), np.sin(a)
        return cy + dy * c - dz * s, self.z0 + cz + dy * s + dz * c


class Leg:
    def __init__(self, L, toe, sole, top=9.):
        """toe: contact point beyond the ankle's foot vector; sole: height of that point above the ground at rest;
        top: highest the knee may rise above the hip, so that it never comes out through the flank."""
        self.at, self.U, self.L = np.array(L['at'], float), np.array(L['upper'][1:], float), np.array(L['lower'][1:], float)
        self.F = np.array(L['foot'][1:], float) + toe; self.sole, self.top = sole, top
        self.u, self.l = np.linalg.norm(self.U), np.linalg.norm(self.L)
        self.bend = np.sign(self.U[0] * self.L[1] - self.U[1] * self.L[0])
        self.rest = self.at[1:] + self.U + self.L + self.F

    def solve(self, hip, toe, phi):
        """Joint angles that put the toe on its mark with the foot at absolute pitch phi; the heel rises if the leg is too short."""
        for _ in range(28):
            D = toe - rot(phi, *self.F) - hip; d = np.linalg.norm(D)
            if d < .992 * (self.u + self.l):
                break
            phi += .05
        d = np.clip(d, abs(self.u - self.l) + .02 * self.u, .992 * (self.u + self.l))
        a = np.arctan2(D[1], D[0]); k = np.arccos(np.clip((self.u ** 2 + d * d - self.l ** 2) / (2 * self.u * d), -1, 1))
        au = a - self.bend * k
        knee = hip + self.u * np.array([np.cos(au), np.sin(au)]); A = hip + d * np.array([np.cos(a), np.sin(a)])
        if knee[1] > hip[1] + self.top:
            knee = hip + [-np.sqrt(self.u ** 2 - self.top ** 2), self.top]; au = np.arctan2(*(knee - hip)[::-1])
        w = lambda x: (x + np.pi) % (2 * np.pi) - np.pi
        t1 = w(au - np.arctan2(self.U[1], self.U[0])); t2 = w(np.arctan2(*(A - knee)[::-1]) - np.arctan2(self.L[1], self.L[0]))
        return t1, w(t2 - t1), w(phi - t2)


def step(G, kind, side, w):
    """Where a paw is in its cycle: (forward offset in cycles from under the hip, lift 0..1, foot pitch)."""
    P = G[kind]; land, duty = P['land'][side], P['duty'][side]
    n = np.floor(w - land); s = (w - land - n) / duty                 # 0..1 on the ground
    mark = n + land + duty / 2                                       # world position of the print, in cycles
    if s <= 1:
        return mark - w, 0., P['push'] * smooth((s - .55) / .45) ** 1.3
    q = (s - 1) * duty / (1 - duty)
    lift = np.sin(np.pi * q ** .85) ** 1.15
    phi = np.interp(q, [0, .30, .55, .82, 1], [P['push'], P['fold'], .55 * P['fold'], -.18, 0])
    out = P.get('reach', 0.) * 6.75 * (q * q * (1 - q) if kind == 'front' else -q * (1 - q) ** 2)
    return mark + smooth(q * 1.04) + out - w, lift, phi


class Mover:
    """Whole-body solver. frame(p) -> root offset (y, z), pitch, and per leg: hip (y, z) and the three joint angles."""

    def __init__(self, front, hind, spine, ground, pivot, scapula):
        self.legs, self.spine, self.ground, self.pivot, self.scapula = dict(front=front, hind=hind), spine, ground, np.array(pivot, float), scapula

    def frame(self, gait, w, cycle, still=0., settle=0., crouch=0., floor=None):
        """still: 0 moving, 1 standing square; settle: puts a raised paw down where it is, for a halt in mid-stride."""
        G, m = GAITS[gait], 1 - still
        pitch, arch = m * G['pitch'](w), m * G['arch'](w) + still * crouch
        off = np.array([-m * G['surge'](w) * cycle, m * G['rise'](w) - crouch * .12])
        self.spine.set(arch)
        shift = self.pivot - rot(pitch, *self.pivot) + off             # root origin moves so that the trunk turns about its middle
        legs = {}
        for kind, L in self.legs.items():
            hy, hz = self.spine(np.array([L.at[1]]), np.array([L.at[2]])); hip = np.array([hy[0], hz[0]])
            for side in (0, 1):
                f, lift, phi = step(G, kind, side, w)
                f, lift, phi = f * m * cycle, lift * m * (1 - settle) * G[kind]['lift'], phi * m * (1 - settle)
                toe = np.array([L.rest[0] - f, self.ground + L.sole + lift])
                if floor:
                    toe[1] += floor((2 * side - 1) * L.at[0], toe[0])
                h = hip + [-self.scapula * f, 0] if kind == 'front' else hip
                legs[kind, side] = (h, L.solve(h, rot(-pitch, *(toe - shift)), phi - pitch))
        return shift, pitch, legs


def hops(n, rest=.28):
    """Cycle count for n hops of time: each bound is one smooth effort, then the hare sits a moment."""
    k = np.floor(n)
    return float(k + smooth((n - k) / (1 - rest)))
