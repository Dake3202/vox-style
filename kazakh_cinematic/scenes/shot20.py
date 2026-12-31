"""Shot 20, 2 s: the hero understands who has come."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 2.0
BACKDROP = dict(seed=52, moon=(.82, .20), moon_r=.15)
MOUTH = [0] * 999


def pose(t):
    f = ease(t, .25, .75)
    sh = .007 * f * math.sin(t * 41)
    hero = dict(at=(0, .06 * f, .004 * math.sin(3 * t)), turn=.30, size=1., lean=-.05 * f, yaw=-.12 + sh, pitch=-.04 + .06 * f, roll=.03 + sh, jaw=.0 + .09 * ease(t, .4, .9), look_x=-.12 - .05 * math.sin(5 * t) * f, look_z=.04,
                open=.72 + .15 * f - blink(t, .22) * .8, frown=.10 - .30 * f, ears=[(.12 + .45 * f, .15 + .12 * f), (.14 + .50 * f, .16 + .12 * f)], wind=t * 1.5)
    return dict(hero=hero, cam=ease(t, -.1, 2.2))


def stage(quality):
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality * 1.2, 21, .9)
    kit.lamp('moon_rim', 'AREA', 420, (1, .58, .26), (1.7, 2.2, 1.7), (0, 0, 0), .8)
    kit.lamp('moon_top', 'AREA', 210, (1, .66, .36), (-1.4, 2.0, 1.9), (0, 0, 0), .8)
    kit.lamp('teal_fill', 'AREA', 46, (.45, .72, .80), (-1.9, -2.6, 1.0), (0, 0, 0), 1.8)
    kit.lamp('face_key', 'AREA', 40, (.98, .84, .70), (1.5, -2.7, .9), (0, 0, 0), 1.0)
    kit.lamp('green', 'AREA', 7, (.35, 1, .45), (-1.4, -2.4, -.6), (0, 0, 0), .7)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(62, 3.2)

    def apply(p):
        hero(p['hero'])
        kit.aim(cam, (.02, -3.3 + .55 * p['cam'], .06), (.03, 0, .10), (0, -.25, .05))

    return apply
