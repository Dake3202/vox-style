"""Shot 11, 3 s: the chase. The camera runs alongside while the wolf's jaws snap at the hero's tail."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401
from .shot03 import GROUND

DUR = 3.0
BACKDROP = dict(seed=41, moon=(.70, .19), moon_r=.13)
MOUTH = [0] * 999
SPEED, HARE, WOLF = 5.2, 2.5, 1.65                 # units a second; bounds a second
SNAPS = (.95, 2.05)


def pose(t):
    x = SPEED * t
    snap = max(math.exp(-((t - s) / .16) ** 2) for s in SNAPS)
    gape = max(math.exp(-((t - s + .22) / .15) ** 2) for s in SNAPS)
    dodge = sum(ease(t, s - .12, s + .20) for s in SNAPS)
    g, w = HARE * t + .1, WOLF * t
    air = .5 - .5 * math.cos(4 * math.pi * g + .4)
    hare = dict(at=(x + .30 * dodge - .10 * math.cos(2 * math.pi * g), -.45 - .25 * math.sin(math.pi * dodge), GROUND + 1.08 * .95 + .13 * air), turn=math.pi / 2, size=.95, lean=.05 * math.sin(2 * math.pi * g),
                run=g, stretch=1., yaw=-.05, pitch=.03 * math.sin(2 * math.pi * g + 1), roll=0, jaw=.05, look_x=-.35, look_z=0, open=.92, frown=.30,
                ears=[(1.12 + .10 * math.sin(4 * math.pi * g), .12), (1.05 + .10 * math.sin(4 * math.pi * g + .8), .14)], wind=None)
    lunge = .75 * ease(t, .2, .9) - .55 * ease(t, 1.0, 1.5) + .60 * ease(t, 1.45, 2.0) - .45 * ease(t, 2.1, 2.7)
    wolf = dict(at=(x - 3.35 + lunge, .45, .06 * math.sin(2 * math.pi * w + .5) - .05), turn=math.pi / 2, size=1., walk=w, stride=.62, gallop=1., breath=0,
                head_at=(0, -.12 - .15 * snap, -.50 + .06 * math.sin(2 * math.pi * w)), yaw=-.22, pitch=-.10 + .10 * gape - .14 * snap, roll=.06 * snap,
                jaw=.10 + .42 * gape - .12 * snap, lid=.22, gaze_x=.05, gaze_z=-.25, ear_l=(0, .30), ear_r=(0, .36), wind=t * 2.4)
    return dict(hare=hare, wolf=wolf, x=x, t=t, cam=0.)


def pan(t):
    return 110 * t / DUR


def stage(quality):
    from environments import ground, log
    from rigs import hare_rig, kit, wolf_rig
    wolf = wolf_rig.make(quality * .9, full=True)
    hare = hare_rig.make('hero', 'young', quality * .6, 21, 1.35, full=True)
    ground.make(GROUND, -9, 24, [(-5.8, -1.6, 21000, .38, .010), (-1.6, 1.6, 20000, .22, .009), (1.6, 6.5, 24000, .40, .012)])
    rng = np.random.default_rng(8)
    for i, x in enumerate(np.arange(-7, 23, 2.6)):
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
        wolf(p['wolf']); hare(p['hare'])
        x, t = p['x'], p['t']
        for o, h in zip(rig, home):
            o.location.x = h.x + x
        jx, jz = .035 * math.sin(t * 19) + .02 * math.sin(t * 31), .040 * math.sin(t * 23 + 1)
        kit.aim(cam, (x - 1.55 + jx, -9.1, -.72 + jz), (x - 1.70 + jx, 0, -1.02 + jz), (x - 1.5, -.2, -1.))

    return apply
