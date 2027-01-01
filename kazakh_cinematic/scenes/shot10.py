"""Shot 10, 3 s: alone on the path at the next full moon, the hero offers himself."""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.0
BACKDROP = dict(seed=97, moon=(.655, .17), moon_r=.10)
GROUND = -1.42
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot10_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    br, up = math.sin(2 * math.pi * t / 2.0), ease(t, .1, .9)
    hero = dict(at=(0, 0, .004 * br), turn=0, size=1.0, lean=0, yaw=.02 * math.sin(t), pitch=-.22 + .18 * up + .03 * m, roll=.02, jaw=-.03 + .24 * m, look_x=0, look_z=-.10 + .12 * up,
                open=.60 + .14 * up - max(blink(t, .30), blink(t, 2.55)) * .8, frown=.42, ears=[(.14, .15 + .2 * blink(t, 2.2, .2)), (.16, .15)], wind=t)
    return dict(hero=hero, cam=ease(t, 0, 3.2))


def stage(quality):
    from environments import ground, log
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality, 21)
    ground.make(GROUND, -6, 6, [(-1.6, .9, 5200, .36, .007), (.9, 6.5, 12000, .46, .009)])
    for i, (x, y, r, k) in enumerate(((-1.75, 1.3, .30, -.20), (1.80, 1.5, .33, .24), (-2.7, 3.2, .34, .12), (2.75, 3.5, .32, -.15), (-1.55, 5.2, .24, .1), (1.6, 5.6, .24, -.1))):
        log.trunk((x, y, GROUND - .1), (x + k, y, 3.4), r, seed=20 + i, name=f'tree{i}')
    kit.lamp('moon_rim', 'AREA', 620, (1, .58, .26), (1.5, 3.0, 3.0), (0, 0, -.1), .9)
    kit.lamp('moon_top', 'AREA', 420, (1, .66, .36), (-1.7, 2.8, 2.8), (0, 0, .1), .9)
    kit.lamp('teal_fill', 'AREA', 70, (.45, .72, .80), (-2.4, -3.6, 1.2), (0, 0, -.2), 2.2)
    kit.lamp('face_key', 'AREA', 70, (.98, .80, .62), (1.2, -3.6, 1.7), (0, 0, 0), 1.1)
    kit.world((.03, .09, .11), .35)
    kit.depth_fog(.8, 7.5, (.012, .046, .055), .82)
    cam = kit.camera(48, 2.8)

    def apply(p):
        hero(p['hero'])
        kit.aim(cam, (0, -4.6 + .55 * p['cam'], -.18), (0, 0, -.16 + .06 * p['cam']), (0, -.3, 0))

    return apply
