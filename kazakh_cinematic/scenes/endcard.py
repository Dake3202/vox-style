"""End card, 5 s: the wolf himself orders the viewer to follow. scripts/endcard.py lays the icon and button on top."""
import json
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR, TAP = 5.25, 3.80
FADE_IN = True
BACKDROP = dict(seed=17, moon=(.76, .27), moon_r=.20)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'endcard_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999
_lips = _env.with_name(_env.name.replace('_mouth', '_lips'))
LIPS = json.loads(_lips.read_text()) if _lips.exists() else [(0, 0)] * 999


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    br = np.sin(2 * np.pi * t / 3.2)
    lean, down = ease(t, .1, 1.2), ease(t, TAP - .45, TAP - .05) - ease(t, TAP + .5, TAP + .9)
    return dict(
        yaw=.05 - .05 * lean, pitch=-.02 - .06 * lean - .07 * down + .02 * br + .015 * m, roll=.07 * ease(t, 1.2, 2.2),
        y=.22 * (1 - lean), z=.06 * (1 - lean) + .012 * br, breath=br,
        jaw=-.045 + .36 * m, lips=LIPS[min(int(round(t * FPS)), len(LIPS) - 1)], lid=np.clip(.12 + .10 * down + max(blink(t, .75), blink(t, TAP + .75)), 0, 1),
        gaze_x=0., gaze_z=-.12 - .34 * down,                 # glances down at the button
        ear_l=(.3 * blink(t, 2.3, .22), 0), ear_r=(-.3 * blink(t, 3.9, .22), 0), cam=ease(t, 0, DUR), wind=t)


def stage(quality):
    from rigs import kit, wolf_rig
    wolf = wolf_rig.make(quality)
    kit.lamp('moon_rim', 'AREA', 3000, (1, .58, .26), (3.0, 1.9, 2.0), (0, 0, 0), 1.2)
    kit.lamp('moon_top', 'AREA', 900, (1, .66, .36), (-.9, 3.2, 3.2), (0, 0, .2), 1.2)
    kit.lamp('teal_fill', 'AREA', 170, (.45, .72, .80), (-3.2, -4.0, 1.6), (0, -.4, 0), 3.5)
    kit.lamp('face_key', 'AREA', 62, (.95, .82, .70), (1.8, -4.4, 1.7), (0, -.6, 0), 1.6)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(62, 2.8)

    def apply(p):
        wolf(p)
        kit.aim(cam, (0, -5.95 + .25 * p['cam'], -.30), (0, 0, -.41), (0, -.6 + p['y'], 0))

    return apply
