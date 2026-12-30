"""Shot 02, 4 s: the elder hare warns the young one while the wolf's shadow crosses them."""
import json
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 4.2
BACKDROP = dict(seed=29, moon=(.17, .20), moon_r=.13)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot02_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    br = np.sin(2 * np.pi * t / 1.5)                      # quick, frightened breath
    shiver = .004 * np.sin(t * 41) + .003 * np.sin(t * 57)
    warn, drop = ease(t, .35, 1.0), ease(t, 2.0, 2.8)
    young = dict(at=(-.30, -.10, -.42 + .003 * br), turn=.16, size=.92, lean=0,
                 yaw=-.10 + .30 * ease(t, .7, 1.3) - .28 * drop + shiver, pitch=.05 - .20 * drop + .01 * br, roll=.03 * drop,
                 jaw=-.02, look_x=.32 * ease(t, .5, .8) - .30 * drop, look_z=.10 - .38 * drop,
                 open=1.12 - .30 * drop - max(blink(t, .55), blink(t, 2.15)) * 1.05, frown=.10 + .16 * drop,
                 ears=[(.10 + .35 * drop + .15 * blink(t, 1.2, .2), .22 + .12 * drop), (.05 + .35 * drop, .20 + .12 * drop)], wind=t)
    elder = dict(at=(.30, .10, -.20 + .004 * br), turn=-.20, size=1.10, lean=.05 * warn,
                 yaw=.12 - .42 * warn + .16 * ease(t, 3.0, 3.6) + shiver, pitch=-.02 - .10 * warn + .02 * m, roll=-.07 * warn,
                 jaw=-.02 + .34 * m, look_x=-.26 * warn + .42 * ease(t, 2.9, 3.1), look_z=-.08,
                 open=.92 + .14 * ease(t, 2.9, 3.1) - max(blink(t, .25), blink(t, 2.95)) * .95, frown=.22,
                 ears=[(.12 + .22 * warn, .18), (.28 + .25 * warn + .2 * blink(t, 2.0, .2), .30)], wind=t + 3)
    return dict(young=young, elder=elder, cam=ease(t, 0, 4.0), shadow=float(np.exp(-((t - 3.05) / .55) ** 2)))


def shade(t, w, h):
    """Soft shadow of the wolf sliding over the frame from right to left."""
    yy, xx = np.mgrid[0:h, 0:w] / h
    cx = 1.95 - 1.15 * (t - 2.1)
    d = np.abs(xx - cx - .18 * (yy - .5))
    return 1 - .62 * np.clip(1.25 - d / .55, 0, 1) ** 1.5 * ease(t, 2.0, 2.6)


def stage(quality):
    from rigs import hare_rig, kit
    young = hare_rig.make('young', 'young', quality, 21)
    elder = hare_rig.make('elder', 'elder', quality, 33)
    rim = [kit.lamp('moon_rim', 'AREA', 420, (1, .58, .26), (2.2, 1.9, 1.5), (0, 0, -.1), .8),
           kit.lamp('moon_top', 'AREA', 170, (1, .66, .36), (-1.2, 2.2, 1.9), (0, 0, .1), .8)]
    full = [o.data.energy for o in rim]
    kit.lamp('teal_fill', 'AREA', 40, (.45, .72, .80), (-1.9, -2.6, 1.0), (0, 0, -.1), 1.8)
    kit.lamp('face_key', 'AREA', 30, (.98, .80, .62), (1.5, -2.7, 1.1), (0, 0, 0), 1.0)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(70, 2.4)

    def apply(p):
        young(p['young']); elder(p['elder'])
        for o, e in zip(rim, full):
            o.data.energy = e * (1 - .85 * p['shadow'])
        c = p['cam']
        kit.aim(cam, (-.04 + .05 * c, -3.80 + .16 * c, .04), (0, 0, .0), (0, -.25, 0))

    return apply
