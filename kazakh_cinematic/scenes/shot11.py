"""Shot 11, 3 s: the chase. The camera runs alongside while the wolf's jaws snap at the hero's tail."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401
from .shot03 import GROUND

DUR = 3.0
BACKDROP = dict(seed=41, moon=(.70, .19), moon_r=.13)
MOUTH = [0] * 999
SPEED, HARE, WOLF = 6.6, 2.75, 4.0                # units a second; units a bound
SNAPS = (.95, 2.05)


def pose(t):
    x = SPEED * t
    snap = max(math.exp(-((t - s) / .16) ** 2) for s in SNAPS)
    gape = max(math.exp(-((t - s + .22) / .15) ** 2) for s in SNAPS)
    dodge = sum(ease(t, s - .12, s + .20) for s in SNAPS)
    hx = x + .30 * dodge; g = hx / HARE + .1
    hare = dict(at=(hx, -.45 - .25 * math.sin(math.pi * dodge), GROUND + 1.08 * .95), turn=math.pi / 2, size=.95, lean=0,
                gait='run', walk=g, cycle=HARE / .95, yaw=-.05, pitch=.03 * math.sin(2 * math.pi * g + 1), roll=0, jaw=.05, look_x=-.35, look_z=0, open=.92, frown=.30,
                ears=[(1.12 + .10 * math.sin(2 * math.pi * g), .12), (1.05 + .10 * math.sin(2 * math.pi * g + .8), .14)], wind=None)
    lunge = .75 * ease(t, .2, .9) - .55 * ease(t, 1.0, 1.5) + .60 * ease(t, 1.45, 2.0) - .45 * ease(t, 2.1, 2.7)
    wx = x - 3.35 + lunge; w = wx / WOLF
    wolf = dict(at=(wx, .45, 0), turn=math.pi / 2, size=1., gait='gallop', walk=w, cycle=WOLF, breath=0,
                head_at=(0, -.12 - .15 * snap, -.22 + .06 * math.sin(2 * math.pi * w)), yaw=-.22, pitch=-.10 + .10 * gape - .14 * snap, roll=.06 * snap,
                jaw=.10 + .42 * gape - .12 * snap, lid=.22, gaze_x=.05, gaze_z=-.25, ear_l=(0, -.15), ear_r=(0, .25), wind=t * 2.4)
    return dict(hare=hare, wolf=wolf, x=x, t=t, cam=0.)


def dust(t, w, h):
    """Earth and dry grass thrown up where the paws strike; the clouds stay behind as the camera runs on."""
    yy, xx = np.mgrid[0:h, 0:w].astype('f'); out = np.zeros((h, w), 'f'); rng = np.random.default_rng(6)
    px = .0885 * w                                                # pixels per unit at the animals' distance
    for who, cycle, back, r0, k0 in (('wolf', WOLF, (.3, 2.3), .050, .34), ('hare', HARE, (.3, .9), .026, .26)):
        for n in range(-2, int(t * SPEED / cycle) + 2):
            for side, land in enumerate((.50, 1.0)):
                u = rng.uniform(-1, 1, 6)
                t0 = (n + land + .10) * cycle / SPEED; a = t - t0
                if not 0 < a < .9:
                    continue
                p = pose(max(t0, 0))[who]; x = p['at'][0] - back[side] + .15 * u[0]
                cx = w / 2 + (x - (SPEED * t - 2.55)) * px; cy = h * (.715 if who == 'wolf' else .755) - h * (.05 * a - .03 * a * a) * (1 + .3 * u[1])
                for j in range(3):
                    r = h * (r0 * (.5 + 1.9 * a ** .6)) * (1 + .25 * u[2 + j]); ox = (j - 1) * r * .8
                    out += k0 * np.exp(-(((xx - cx - ox) / (r * 1.35)) ** 2 + ((yy - cy + r * .25 * u[3 + j % 3]) / (r * .70)) ** 2)) * min(a * 14, 1) * (1 - a / .9) ** 1.6 * (.8 + .3 * u[j])
    return np.clip(out, 0, .55)


def pan(t):
    return 140 * t / DUR


def stage(quality):
    from environments import ground, log
    from rigs import hare_rig, kit, wolf_rig
    wolf = wolf_rig.make(quality * .9, full=True, profile=True)
    hare = hare_rig.make('hero', 'young', quality * .6, 21, 1.35, full=True)
    ground.make(GROUND, -9, 28.5, [(-7.6, -1.6, 33000, .38, .010), (-1.6, 1.6, 23000, .22, .009), (1.6, 6.5, 27000, .40, .012)])
    rng = np.random.default_rng(8)
    for i, x in enumerate(np.arange(-7, 28, 2.6)):
        y = 2.9 + 2.6 * (i % 2) + rng.uniform(-.3, .3)
        log.trunk((x + rng.uniform(-.5, .5), y, GROUND - .1), (x + rng.uniform(-.7, .7), y, 4.6), rng.uniform(.26, .42), seed=40 + i, name=f'tree{i}')
    kit.lamp('teal_world', 'SUN', .55, (.45, .72, .80), (-4, -8, 5), (0, 0, 0))
    rig = [kit.lamp('moon_rim', 'AREA', 5200, (1, .58, .26), (1.0, 6.5, 4.6), (-1.2, 0, -.8), 1.8),
           kit.lamp('moon_top', 'AREA', 1500, (1, .66, .36), (-4.0, 4.5, 4.8), (-1, 0, -.8), 1.8),
           kit.lamp('face_key', 'AREA', 300, (.95, .82, .70), (3.6, -7.0, 1.8), (-.6, 0, -1.0), 2.4)]
    home = [o.location.copy() for o in rig]
    kit.world((.03, .09, .11), .40)
    kit.depth_fog(1.4, 6.6, (.014, .055, .066), .92)
    cam = kit.camera(46, 5.6)

    def apply(p):
        wolf(dict(p['wolf'], floor=ground.height)); hare(dict(p['hare'], floor=ground.height))
        x, t = p['x'], p['t']
        for o, h in zip(rig, home):
            o.location.x = h.x + x
        jx, jz = .035 * math.sin(t * 19) + .02 * math.sin(t * 31), .040 * math.sin(t * 23 + 1)
        kit.aim(cam, (x - 2.45 + jx, -11.6, -.52 + jz), (x - 2.60 + jx, 0, -.74 + jz), (x - 1.5, -.2, -1.))

    return apply
