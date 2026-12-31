"""Shot 21, 5 s: her muzzle by his ear, the vixen whispers her price."""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 5.0
BACKDROP = dict(seed=52, moon=(.86, .13), moon_r=.12)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot21_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    near, br = ease(t, 0, .9), math.sin(2 * math.pi * t / 2.6)
    fox = dict(at=(-.68 + .10 * near, .24, .10 + .008 * br), turn=math.pi / 2 - .52, size=.86, walk=0, stride=0, breath=br, head_at=(0, 0, .02 + .01 * br), yaw=.06 + .05 * math.sin(.9 * t), pitch=-.10 + .03 * m, roll=.10 + .05 * math.sin(.8 * t),
               jaw=-.080 + .20 * m, lid=.44 + .10 * ease(t, 2.4, 3.0) + .45 * max(blink(t, .55), blink(t, 2.35)), gaze_x=.12, gaze_z=-.05, ear_l=(0, .05), ear_r=(0, .05 + .1 * blink(t, 2.3, .3)), wind=t)
    fear = .006 * math.sin(t * 39)
    hare = dict(at=(.66, -.06, -.06), turn=.42, size=.94, lean=0, yaw=.16 + fear, pitch=-.20 - .06 * ease(t, 2.6, 3.4), roll=.05 + fear, jaw=0, look_x=-.30 + .24 * ease(t, 2.7, 3.2), look_z=-.05 - .15 * ease(t, 2.9, 3.6),
                open=.95 - .85 * max(blink(t, 1.3), blink(t, 3.9)), frown=-.24, ears=[(.62 + .15 * m, .20), (.80, .24)], wind=t)
    return dict(fox=fox, hare=hare, cam=ease(t, -.2, 5.3))


def stage(quality):
    from rigs import hare_rig, kit, wolf_rig
    fox = wolf_rig.make(quality * 1.1, full=True, look='fox')
    hare = hare_rig.make('hero', 'young', quality * 1.1, 21)
    kit.lamp('moon_rim', 'AREA', 700, (1, .62, .30), (1.4, 3.0, 2.2), (0, 0, 0), 1.0)
    kit.lamp('moon_top', 'AREA', 420, (.70, .86, .95), (-2.0, 2.6, 2.4), (-.3, 0, 0), 1.0)
    kit.lamp('teal_fill', 'AREA', 60, (.45, .72, .80), (-2.4, -3.2, 1.0), (0, 0, 0), 2.0)
    kit.lamp('face_key', 'AREA', 70, (1, .84, .68), (1.4, -3.4, 1.2), (-.1, 0, 0), 1.2)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(60, 3.6)

    def apply(p):
        fox(p['fox']); hare(p['hare'])
        c = p['cam']
        kit.aim(cam, (.05 - .06 * c, -4.5 + .65 * c, .12), (.05 - .06 * c, 0, .10), (0, -.35, .05))

    return apply
