"""Shot 04, 2.2 s: against a huge moon the wolf raises his eyes, picks one hare and names it."""
import json
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 2.2
BREATH_SIDE = 1.6
BACKDROP = dict(seed=29, moon=(.53, .40), moon_r=.40)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot04_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999
_lips = _env.with_name(_env.name.replace('_mouth', '_lips'))
LIPS = json.loads(_lips.read_text()) if _lips.exists() else [(0, 0)] * 999


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    br = np.sin(2 * np.pi * t / 3.0)
    look, snarl = ease(t, .10, .70), ease(t, 1.55, 2.1)
    return dict(
        yaw=.30 - .12 * look, pitch=-.12 - .05 * look + .015 * br + .015 * m, roll=.02 + .08 * look,
        y=.10 * (1 - look), z=.012 * br, breath=br,
        jaw=-.045 + .36 * m + .05 * snarl, lips=LIPS[min(int(round(t * FPS)), len(LIPS) - 1)], lid=np.clip(.30 - .14 * look + .12 * snarl + blink(t, .22), 0, 1),
        gaze_x=.30 - .42 * look, gaze_z=-.26,
        ear_l=(.25 * blink(t, .55, .22), .10 * snarl), ear_r=(-.25 * blink(t, 1.75, .22), .10 * snarl), cam=ease(t, -.6, 2.6), wind=t)


def mouth_px(p):
    w, h = SIZE
    return w * .60, h * .84


def stage(quality):
    from rigs import kit, wolf_rig
    wolf = wolf_rig.make(quality)
    kit.lamp('moon_rim', 'AREA', 3400, (1, .58, .26), (2.6, 2.4, 1.9), (0, 0, 0), 1.2)
    kit.lamp('moon_top', 'AREA', 1100, (1, .66, .36), (-1.4, 3.2, 3.0), (0, 0, .2), 1.2)
    kit.lamp('teal_fill', 'AREA', 160, (.45, .72, .80), (-3.2, -4.0, 1.6), (0, -.4, 0), 3.5)
    kit.lamp('face_key', 'AREA', 58, (.95, .82, .70), (1.8, -4.4, 1.7), (0, -.6, 0), 1.6)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(62, 2.8)

    def apply(p):
        wolf(p)
        kit.aim(cam, (.05, -5.0 + .8 * p['cam'], -.20), (.05, 0, -.08), (0, -.6 + p['y'], 0))

    return apply
