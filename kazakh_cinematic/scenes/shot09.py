"""Shot 09, 2 s: by night the hero gnaws through the trunk that bridges the gorge; splinters fly."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 2.0
BACKDROP = dict(seed=59, moon=(.20, .24), moon_r=.21)
MOUTH = [0] * 999
BITES = (.18, .52, .86, 1.20, 1.54, 1.84)
NOTCH = (.02, -.34, -.24)


def pose(t):
    d = min((t - b for b in BITES if t >= b), default=.3)
    nxt = min((b - t for b in BITES if b > t), default=.3)
    bite = max(math.exp(-d * 11), max(0, 1 - nxt / .12) ** 2)               # teeth in the wood
    pull = math.sin(min(d / .20, 1) * math.pi) * .8
    hero = dict(at=(-.30 - .05 * pull, .02, .06 + .05 * (1 - bite)), turn=.86, size=1.0, lean=.42, yaw=.10 + .10 * pull, pitch=-.42 - .16 * bite + .10 * pull, roll=.14 * pull,
                jaw=.40 * (1 - bite) + .05, look_x=.10, look_z=-.20, open=.70 - .28 * bite, frown=.46, ears=[(.75 + .12 * bite, .22), (.70 + .14 * bite, .26)], wind=t * 1.4)
    return dict(hero=hero, t=t, bite=bite, cam=ease(t, -.3, 2.3))


def stage(quality):
    from environments import log
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality * 1.2, 21, .9)
    log.trunk((-1.9, .10, -1.02), (2.3, -.10, .22), .30, notch=(.455, .13, .24, .85))
    chips = log.chips(NOTCH, BITES)
    kit.lamp('moon_rim', 'AREA', 520, (1, .58, .26), (-1.6, 2.2, 1.6), (0, 0, -.1), .8)
    kit.lamp('moon_top', 'AREA', 260, (1, .66, .36), (1.4, 2.0, 1.9), (0, 0, -.1), .8)
    kit.lamp('teal_fill', 'AREA', 50, (.45, .72, .80), (-1.9, -2.6, 1.0), (0, 0, -.1), 1.8)
    kit.lamp('face_key', 'AREA', 46, (.98, .80, .62), (1.7, -2.5, 1.0), (0, 0, -.1), 1.0)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(60, 3.4)

    def apply(p):
        hero(p['hero']); chips(p['t'])
        shake = .004 * p['bite']
        kit.aim(cam, (.10, -3.15 + .18 * p['cam'], .16 + shake), (.02, 0, -.08 + shake), (0, -.3, 0))

    return apply
