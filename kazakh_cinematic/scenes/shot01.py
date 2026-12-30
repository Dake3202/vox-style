"""Shot 01, 8 s: the wolf leans out of the dark above two hares and speaks.

Everything the animator changes over time lives in `pose(t)`.
"""
import json
import pathlib
import numpy as np

FPS, DUR, SIZE = 24, 8.0, (960, 720)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot01_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999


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
        yaw=-.10 + .06 * lean + .10 * look, pitch=-.06 - .10 * lean + .02 * br + .035 * m, roll=.10 * tilt - .03 * look,
        y=.38 * (1 - lean), z=.10 * (1 - lean) + .012 * br, breath=br,
        jaw=-.045 + .40 * m + .20 * snarl,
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
