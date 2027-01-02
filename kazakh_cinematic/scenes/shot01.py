"""Shot 01, 8 s: the wolf leans out of the dark above two hares and speaks.

Everything the animator changes over time lives in `pose(t)`.
"""
import json
import pathlib
import numpy as np

FPS, DUR, SIZE = 24, 8.0, (960, 720)
FADE_IN = True
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot01_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999
_lips = _env.with_name(_env.name.replace('_mouth', '_lips'))
LIPS = json.loads(_lips.read_text()) if _lips.exists() else [(0, 0)] * 999


def ease(t, a, b):
    x = np.clip((t - a) / (b - a), 0, 1)
    return float(x * x * x * (x * (6 * x - 15) + 10))


def blink(t, at, w=.13):
    return float(max(0, 1 - abs(t - at) / w))


def pose(t):
    i = min(int(round(t * FPS)), len(MOUTH) - 1)
    m = MOUTH[i]
    br = np.sin(2 * np.pi * t / 3.4)
    lean = ease(t, .2, 2.4)
    tilt = ease(t, 3.6, 4.7)
    look = ease(t, 2.7, 3.1) - 2 * ease(t, 4.9, 5.35) + ease(t, 6.5, 6.9)
    snarl = ease(t, 6.4, 7.0)
    return dict(
        yaw=-.10 + .06 * lean + .10 * look, pitch=-.06 - .10 * lean + .02 * br + .015 * m, roll=.10 * tilt - .03 * look,
        y=.38 * (1 - lean), z=.10 * (1 - lean) + .012 * br, breath=br,
        jaw=-.045 + .36 * m + .20 * snarl, lips=LIPS[min(i, len(LIPS) - 1)],
        lid=np.clip(.10 + .22 * tilt + max(blink(t, 1.55), blink(t, 4.85)), 0, 1),
        gaze_x=.30 * look, gaze_z=-.20,
        ear_l=(.35 * blink(t, 3.0, .22), .15 * snarl), ear_r=(-.3 * blink(t, 5.2, .22), .15 * snarl),
        hare_l=(.20 * blink(t, 2.0, .3) + .25 * ease(t, 6.5, 6.9), .012 * np.sin(t * 9)),
        hare_r=(.18 * blink(t, 3.4, .3) + .30 * ease(t, 6.55, 6.95), .012 * np.sin(t * 8 + 1)),
        cam=ease(t, 0, 8.0), wind=t)


def mouth_px(p):
    """Approximate mouth position on screen, for breath effects."""
    w, h = SIZE
    return w * (.5 + .45 * p['yaw']), h * (.70 - .10 * p['z'] - .35 * p['pitch'])


def stage(quality):
    """Build cast, lights and camera; returns apply(pose)."""
    from rigs import hare_back, kit, wolf_rig
    cast = [wolf_rig.make(quality), hare_back.make(quality)]
    kit.lamp('moon_rim', 'AREA', 3000, (1, .58, .26), (3.0, 1.9, 2.0), (0, 0, 0), 1.2)
    kit.lamp('moon_top', 'AREA', 900, (1, .66, .36), (-.9, 3.2, 3.2), (0, 0, .2), 1.2)
    kit.lamp('teal_fill', 'AREA', 170, (.45, .72, .80), (-3.2, -4.0, 1.6), (0, -.4, 0), 3.5)
    kit.lamp('low_fog', 'AREA', 26, (.25, .60, .62), (0, -2.5, -3.0), (0, -.5, -.3), 3)
    kit.lamp('face_key', 'AREA', 62, (.95, .82, .70), (1.8, -4.4, 1.7), (0, -.6, 0), 1.6)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(62, 2.0)

    def apply(p):
        for c in cast:
            c(p)
        c = p['cam']
        kit.aim(cam, (.05 * c, -4.95 + .50 * c, -.42 + .08 * c), (0, 0, -.13), (0, -.55 + p['y'], 0))

    return apply
