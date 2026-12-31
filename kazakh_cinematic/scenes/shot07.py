"""Shot 07, 4 s: the old hare gives the hero the only advice he knows."""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 4.0
BACKDROP = dict(seed=67, moon=(-.10, .10), moon_r=.13)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot07_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    turn, give = ease(t, .15, .8), ease(t, 2.75, 3.6)
    br = math.sin(2 * math.pi * t / 2.4)
    old = dict(at=(-.36, .02, -.36 + .004 * br - .03 * give), turn=.18, size=1.02, lean=.06 + .05 * give,
               yaw=.05 + .30 * turn - .30 * give, pitch=-.10 + .06 * turn + .03 * m - .22 * give, roll=.05 + .05 * turn, jaw=-.02 + .30 * m,
               look_x=.24 * turn - .20 * give, look_z=-.10 - .15 * give, open=.56 - .20 * give - max(blink(t, .55, .2), blink(t, 2.15, .2)) * .56, frown=-.20,
               ears=[(.55 + .20 * give, .42 + .25 * give), (.95 + .15 * give, 1.05 + .20 * give + .02 * br)], wind=t)
    hero = dict(at=(.34, .06, -.32 + .004 * math.sin(2 * math.pi * t / 1.3)), turn=-.12, size=1.0, lean=0,
                yaw=-.12 + .10 * ease(t, 1.6, 2.3), pitch=-.14 - .05 * give + .01 * br, roll=-.02, jaw=-.03, look_x=-.10 + .16 * ease(t, 1.6, 1.9), look_z=-.10 - .10 * give,
                open=.82 - .10 * give - max(blink(t, 1.55), blink(t, 3.5)) * .9, frown=.36, ears=[(.22, .16), (.30 + .10 * give, .22)], wind=t + 2, tears=.40 * ease(t, 1.8, 3.8))
    return dict(old=old, hero=hero, cam=ease(t, 0, 4.2))


def stage(quality):
    from rigs import hare_rig, kit
    old = hare_rig.make('old', 'old', quality, 47)
    hero = hare_rig.make('hero', 'young', quality, 21)
    kit.lamp('moon_rim', 'AREA', 420, (1, .58, .26), (-2.3, 1.9, 1.5), (0, 0, -.1), .8)
    kit.lamp('moon_top', 'AREA', 210, (1, .66, .36), (1.4, 2.2, 1.9), (0, 0, .1), .8)
    kit.lamp('teal_fill', 'AREA', 44, (.45, .72, .80), (1.9, -2.6, 1.0), (0, 0, -.1), 1.8)
    kit.lamp('face_key', 'AREA', 40, (.98, .80, .62), (-1.3, -2.8, 1.1), (0, 0, 0), 1.0)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(70, 2.6)

    def apply(p):
        old(p['old']); hero(p['hero'])
        c = p['cam']
        kit.aim(cam, (.02 * c, -4.10 + .22 * c, -.04), (0, 0, -.11), (0, -.25, 0))

    return apply
