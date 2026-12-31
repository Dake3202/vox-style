"""Shot 08, 3.8 s: extreme close-up of the hero; grief hardens into an oath while the camera pushes in."""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.8
BACKDROP = dict(seed=83, moon=(1.12, .16), moon_r=.20)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot08_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    lift, oath = ease(t, .3, 1.3), ease(t, 1.1, 2.0)
    br = math.sin(2 * math.pi * t / 1.7)
    hero = dict(at=(0, 0, .004 * br), turn=.10, size=1.0, lean=0, yaw=.30 - .10 * lift + .003 * math.sin(t * 45), pitch=-.26 + .20 * lift + .03 * m, roll=.05 - .07 * lift,
                jaw=-.03 + .36 * m, look_x=-.26 * lift, look_z=-.24 + .24 * lift,
                open=.62 + .10 * lift - max(blink(t, .45, .16), blink(t, 3.25)) * .9, frown=.06 + .40 * oath,
                ears=[(.45 + .25 * oath, .20), (.50 + .25 * oath, .24)], wind=t, tears=.30 + 1.55 * t / DUR)
    return dict(hero=hero, cam=ease(t, .2, 3.9))


def stage(quality):
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality * 1.6, 21, .8)
    kit.lamp('moon_rim', 'AREA', 300, (1, .58, .26), (2.0, 1.7, 1.3), (0, 0, 0), .8)
    kit.lamp('moon_top', 'AREA', 100, (1, .66, .36), (-1.0, 2.0, 1.8), (0, 0, .1), .8)
    kit.lamp('teal_fill', 'AREA', 26, (.45, .72, .80), (-1.7, -2.2, .8), (0, 0, 0), 1.6)
    kit.lamp('face_key', 'AREA', 21, (.98, .80, .62), (1.3, -2.3, .9), (0, 0, 0), .9)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(85, 4.5)

    def apply(p):
        hero(p['hero'])
        c = p['cam']
        kit.aim(cam, (.03, -2.75 + .62 * c, .02), (.03, 0, .06 - .03 * c), (0, -.22, 0))

    return apply
