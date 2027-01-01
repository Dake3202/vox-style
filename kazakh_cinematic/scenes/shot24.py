"""Shot 24, 2.4 s: from below, against the moon, the leader names one: «Сен»."""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 2.4
BACKDROP = dict(seed=29, moon=(.45, .36), moon_r=.31)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot24_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    o = ease(t, .55, .95)
    hero = dict(at=(-.12, 0, .004 * math.sin(3 * t)), turn=.20, size=1., lean=0, yaw=.08 + .06 * o, pitch=-.02 - .20 * o + .03 * m, roll=.02, jaw=-.02 + .26 * m, look_x=.10, look_z=-.22 * o,
                open=.04 + .60 * o - .5 * blink(t, 2.05), frown=.40, ears=[(.10, .14), (.13, .15)], wind=t)
    old = dict(at=(.80, -1.15, -.62), turn=math.pi - .55, size=.92, lean=.10, yaw=.10 + .008 * math.sin(t * 37), pitch=.06, roll=-.06, jaw=0, look_x=0, look_z=0, open=.6, frown=-.2, ears=[(.55 + .25 * ease(t, 1.3, 1.6), .30), (.60 + .25 * ease(t, 1.3, 1.6), .34)], wind=t)
    return dict(hero=hero, old=old, cam=ease(t, -.2, 2.6))


def stage(quality):
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality, 21)
    old = hare_rig.make('old', 'old', quality * .8, 33, 1.1, back=True)
    kit.lamp('moon_rim', 'AREA', 520, (1, .62, .32), (1.6, 2.2, 1.7), (0, 0, 0), .8)
    kit.lamp('moon_left', 'AREA', 420, (1, .64, .36), (-1.9, 2.0, 1.5), (0, 0, 0), .8)
    kit.lamp('teal_fill', 'AREA', 34, (.45, .72, .80), (-1.9, -2.8, .4), (0, 0, 0), 1.8)
    kit.lamp('face_key', 'AREA', 40, (.98, .84, .70), (1.5, -2.9, -.3), (0, 0, 0), .9)
    kit.world((.03, .09, .11), .30)
    cam = kit.camera(52, 3.2)

    def apply(p):
        hero(p['hero']); old(p['old'])
        kit.aim(cam, (.05, -3.9 + .35 * p['cam'], -.92), (.02, 0, .0 + .04 * p['cam']), (-.1, -.25, 0))

    return apply
