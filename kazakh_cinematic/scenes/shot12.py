"""Shot 12, 4 s: over the gorge. The hero crosses the gnawed trunk; it snaps under the wolf, who claws at the far edge."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401
from .shot03 import GROUND

DUR = 4.0
BACKDROP = dict(seed=63, moon=(.50, .24), moon_r=.17)
MOUTH = [0] * 999
EDGE, BREAK, GRAB = 4.0, 1.95, 2.85
FOG = (.020, .078, .090)
HANG = dict(front=((-1.42, .80), (-1.30, .72)), hind=((-.35, .75), (.25, .20)))
TILT = -.95


def pose(t):
    g = 2.6 * t
    run = 1 - ease(t, 1.95, 2.35)
    hx = -5.6 + 6.0 * min(t, 1.95) + (ease(t, 1.95, 2.45) * .9 if t > 1.95 else 0)
    hare = dict(at=(hx, -.05, GROUND + 1.08 * .95 + .08 + run * .12 * (.5 - .5 * math.cos(4 * math.pi * g + .4))), turn=math.pi / 2 - (math.pi + .1) * ease(t, 2.10, 3.0), size=.95, lean=.05 * run * math.sin(2 * math.pi * g),
                run=g, stretch=run, yaw=0, pitch=.03 - .20 * ease(t, 2.6, 3.0), roll=0, jaw=.05, look_x=0, look_z=-.2 * ease(t, 2.6, 3.), open=.92, frown=.32,
                ears=[(1.1 - .8 * ease(t, 2.4, 2.9), .14), (1.05 - .8 * ease(t, 2.4, 2.9), .16)], wind=None)
    w = 1.75 * min(t, BREAK) + .5 * max(t - BREAK, 0)
    x0 = -11.0 + 6.0 * min(t, BREAK)
    q = min(max(t - BREAK, 0), GRAB - BREAK) / (GRAB - BREAK)
    slip = .22 * ease(t, GRAB, GRAB + .35)
    hit = math.exp(-max(t - GRAB, 0) * 7) if t >= GRAB else 0
    x = x0 + (EDGE - .25 - (-11 + 6 * BREAK)) * (1.25 * q - .25 * q * q)
    z = (.06 * math.sin(2 * math.pi * 1.75 * t + .5) - .13) * (1 - q) + .55 * q - (.55 + 1.15) * q * q - slip + .10
    k = ease(q, .15, 1.) if q else 0.
    wolf = dict(at=(x, .10, z), turn=math.pi / 2, tilt=TILT * k, size=1., walk=w, stride=.62 * (1 - .5 * k), gallop=1., breath=0, hold=k, legs=HANG, paws=(1.05, .2),
                head_at=(0, -.06, -.26 * (1 - k)), yaw=-.15, pitch=-.10 * (1 - k) - .62 * k + .10 * hit, roll=0, jaw=.12 + .30 * ease(t, BREAK, 2.3) - .15 * hit,
                lid=.20 - .15 * k, gaze_x=.05, gaze_z=-.2 + .3 * k, ear_l=(0, .3), ear_r=(0, .36), wind=t * 2.2)
    return dict(hare=hare, wolf=wolf, t=t, fall=max(t - BREAK, 0), jolt=math.exp(-max(t - BREAK, 0) * 6) * (t >= BREAK) + hit, cam=ease(t, 1.6, 3.6))


def stage(quality):
    from environments import cliff, log
    from rigs import hare_rig, kit, wolf_rig
    wolf = wolf_rig.make(quality * .8, full=True)
    hare = hare_rig.make('hero', 'young', quality * .5, 21, 1.5, full=True)
    cliff.make((-EDGE - 6.0, 1.0), (6.0, 3.6), GROUND, 16, seed=3)
    cliff.make((EDGE + 6.0, 1.0), (6.0, 3.6), GROUND, 16, seed=8)
    zl, cut = GROUND - .42, -.45
    halves = []
    for s, end, notch in ((1, -EDGE - 1.3, (.94, .16, .42, .9)), (-1, EDGE + 1.3, (.965, .12, .34, 2.2))):
        pivot = kit.add('pivot', None); pivot.location = (-s * EDGE, 0, zl)
        o = log.trunk((end, 0, zl), (cut - .05 * s, 0, zl), .52, notch=notch, seed=6 + s, name=f'half{s}', snapped=.42)
        o.parent = pivot; o.location = (end + s * EDGE, 0, 0)
        halves.append((pivot, s))
    chips = log.chips((cut, -.2, zl + .4), [BREAK, BREAK + .04, BREAK + .09], n=14, size=.085, speed=2.3)
    rng = np.random.default_rng(2)
    for i, (x, y) in enumerate(((-6.4, 3.4), (-8.6, 1.9), (6.6, 3.2), (8.9, 2.2), (-10.8, 3.5), (11., 3.6))):
        log.trunk((x, y, GROUND - .1), (x + rng.uniform(-.8, .8), y, 6.5), rng.uniform(.28, .42), seed=60 + i, name=f'tree{i}')
    kit.lamp('teal_world', 'SUN', .5, (.45, .72, .80), (-4, -8, 5), (0, 0, 0))
    kit.lamp('moon_rim', 'AREA', 8200, (1, .58, .26), (1.5, 9.0, 5.0), (0, 0, -1.8), 2.2)
    kit.lamp('moon_top', 'AREA', 3000, (1, .66, .36), (-4.5, 5.5, 6.0), (0, 0, -1.8), 2.0)
    kit.lamp('face_key', 'AREA', 900, (.95, .82, .70), (6.0, -11.0, 3.0), (1.5, 0, -2.0), 3.0)
    kit.world((.03, .09, .11), .40)
    kit.depth_fog(1.2, 7.0, FOG, .85)
    kit.depth_fog(-4.2, -10.5, FOG, .97, 'Z')
    cam = kit.camera(42, 8)

    def apply(p):
        wolf(p['wolf']); hare(p['hare']); chips(p['t'])
        q = p['fall']
        for o, s in halves:
            a = min(1.9 * q * q, 1.25) if s > 0 else min(2.6 * q * q, 1.35)
            o.rotation_euler = (0, s * a, 0)
            o.location.z = zl - 5.5 * max(q - .55, 0) ** 2; o.location.x = -s * EDGE + s * .5 * max(q - .5, 0)
        c, j = p['cam'], p['jolt']
        jx, jz = .07 * j * math.sin(p['t'] * 61), .09 * j * math.sin(p['t'] * 47 + 1)
        kit.aim(cam, (.2 + 1.8 * c + jx, -17.5 + 3.6 * c, -.9 + jz), (.2 + 2.1 * c + jx, 0, -2.3 + jz), (0, 0, -2))

    return apply
