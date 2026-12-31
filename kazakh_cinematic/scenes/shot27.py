"""Shot 27, 4.2 s: the leveret's fear hardens into the anger the leader once had. The circle closes."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 4.2
BACKDROP = dict(seed=88, moon=(.10, .14), moon_r=.13)
MOUTH = [0] * 999


def pose(t):
    a = ease(t, 1.35, 2.5); sh = .006 * a * math.sin(t * 38)
    kid = dict(at=(0, 0, .005 * math.sin(3 * t) * (1 + a)), turn=0, size=1., lean=.04 * a, yaw=.10 * (1 - a) + sh, pitch=.05 * (1 - a) - .20 * a, roll=.05 * (1 - a) + sh, jaw=.06 * (1 - a) + .055 * a, look_x=.05 * (1 - a), look_z=.04 + .16 * a,
               open=.90 - .20 * a - .9 * max(blink(t, .6), blink(t, 1.45, .22)), frown=-.30 + .92 * a, tears=.35 + .30 * t, ears=[(.18 + .70 * a, .22), (.22 + .66 * a, .24)], wind=t)
    return dict(kid=kid, cam=ease(t, 0, 4.4))


def stage(quality):
    from rigs import hare_rig, kit
    kid = hare_rig.make('kid', 'young', quality * 1.4, 21, .8)
    kit.lamp('moon_rim', 'AREA', 400, (1, .58, .26), (-1.7, 2.0, 1.6), (0, 0, 0), .8)
    kit.lamp('moon_top', 'AREA', 260, (1, .62, .32), (1.6, 1.9, 1.7), (0, 0, 0), .8)
    kit.lamp('teal_fill', 'AREA', 40, (.45, .72, .80), (-1.9, -2.6, .8), (0, 0, 0), 1.8)
    kit.lamp('face_key', 'AREA', 42, (.98, .80, .62), (1.3, -2.8, .8), (0, 0, 0), .9)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(62, 2.8)

    def apply(p):
        kid(p['kid'])
        c = p['cam']
        kit.aim(cam, (0, -3.3 + 1.25 * c, .02), (0, 0, .10 - .02 * c), (0, -.27, .05))

    return apply
