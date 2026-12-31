"""Shot 26, 5 s: he understands: «Енді түсіндім... ол неге біреуін ғана алғанын.»"""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 5.0
BACKDROP = dict(seed=37, moon=(.98, .20), moon_r=.17)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot26_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    away = ease(t, 2.0, 3.0)
    hero = dict(at=(0, 0, .005 * math.sin(2.4 * t)), turn=.42 + .20 * away, size=1., lean=.03, yaw=.06 + .22 * away + .02 * math.sin(1.3 * t), pitch=-.10 - .20 * away + .10 * ease(t, 4.0, 4.8) + .03 * m, roll=.05 - .05 * away, jaw=-.02 + .24 * m,
                look_x=-.10 + .16 * away, look_z=-.05 - .16 * away, open=.76 - .10 * away - .9 * max(blink(t, .35, .24), blink(t, 1.95, .20), blink(t, 4.45, .3)), frown=-.26 + .06 * away, tears=.55 + .42 * t if t < 3.3 else .55 + .42 * t - 1.0 * 0,
                ears=[(.42 + .25 * away, .20), (.48 + .25 * away, .22)], wind=t)
    return dict(hero=hero, cam=ease(t, -.2, 5.3))


def stage(quality):
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality * 1.3, 21, .85)
    kit.lamp('moon_rim', 'AREA', 420, (1, .58, .26), (1.7, 2.0, 1.5), (0, 0, 0), .8)
    kit.lamp('moon_top', 'AREA', 190, (1, .66, .36), (-1.4, 2.0, 1.9), (0, 0, 0), .8)
    kit.lamp('teal_fill', 'AREA', 44, (.45, .72, .80), (-1.9, -2.6, 1.0), (0, 0, 0), 1.8)
    kit.lamp('face_key', 'AREA', 40, (.98, .80, .62), (1.6, -2.6, .9), (0, 0, 0), 1.0)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(64, 2.8)

    def apply(p):
        hero(p['hero'])
        c = p['cam']
        kit.aim(cam, (.04, -2.95 + .55 * c, .03), (.05, 0, .06 - .03 * c), (0, -.27, .05))

    return apply
