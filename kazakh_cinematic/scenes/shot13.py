"""Shot 13, 5 s: hanging from the far edge, the wolf asks who will stop the rest now."""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401
from .shot03 import GROUND

DUR = 5.0
BACKDROP = dict(seed=63, moon=(.24, .20), moon_r=.17)
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot13_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999
_lips = _env.with_name(_env.name.replace('_mouth', '_lips'))
LIPS = json.loads(_lips.read_text()) if _lips.exists() else [(0, 0)] * 999
EDGE = 0.
FOG = (.020, .078, .090)
SLIPS = (1.62, 4.55)


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    br = math.sin(2 * math.pi * t / 1.3)
    slip = .10 * ease(t, SLIPS[0], SLIPS[0] + .14) + .55 * ease(t, SLIPS[1], DUR) ** 2
    shake = .012 * math.sin(t * 34) * math.sin(t * 7)
    kick = math.sin(2 * math.pi * t * 1.1)
    legs = dict(front=((-1.42 - .20 * slip, .80 - .2 * slip), (-1.30 + .06 * math.sin(t * 2), .72)), hind=((-.30 + .22 * kick, .60 - .3 * kick), (.10 - .22 * kick, .45 + .3 * kick)))
    wolf = dict(at=(EDGE - .20, .05, GROUND + 1.22 + .03 * br - slip), turn=math.pi / 2 - .42, tilt=-.95, size=1., walk=0, still=1., breath=br, hold=1., legs=legs, paws=(1.05, .2),
                head_at=(0, -.06, .02 * br), yaw=-.10 + .03 * math.sin(t * .9), pitch=-.56 + .03 * m + .10 * ease(t, 2.0, 3.0), roll=.05 + shake, jaw=-.03 + .36 * m, lips=LIPS[min(int(round(t * FPS)), len(LIPS) - 1)],
                lid=.16 + .7 * blink(t, 1.9), gaze_x=.10, gaze_z=.16, ear_l=(.05, .45), ear_r=(.05, .5), wind=t * 1.3)
    hare = dict(at=(EDGE + 2.55, .55, GROUND + 1.42 * .95 - .03 + .004 * br), turn=-math.pi / 2 + .62, size=.95, lean=.10, yaw=0, pitch=-.12 + .10 * ease(t, 3.0, 4.0), roll=-.03, jaw=.0, look_x=-.10, look_z=-.18,
                open=.66 + .22 * ease(t, 2.6, 3.6) - .8 * max(blink(t, 1.1), blink(t, 3.4)), frown=.40 - .42 * ease(t, 2.6, 3.6), ears=[(.25 + .35 * ease(t, 2.6, 3.8), .16), (.22 + .45 * ease(t, 2.8, 4.0), .18)], wind=t)
    return dict(wolf=wolf, hare=hare, cam=ease(t, 0, 5.2))


def stage(quality):
    from environments import cliff, log
    from rigs import hare_rig, kit, wolf_rig
    wolf = wolf_rig.make(quality, full=True, profile=True)
    hare = hare_rig.make('hero', 'young', quality * .9, 21, 1.1)
    cliff.make((EDGE + 6.0, 1.0), (6.0, 3.6), GROUND, 14, seed=8, grass=26000, blade=.24)
    for i, (x, y) in enumerate(((3.6, 3.5), (5.8, 2.6), (7.6, 3.9))):
        log.trunk((x, y, GROUND - .1), (x + .3, y, 4.5), .34, seed=70 + i, name=f'tree{i}')
    kit.lamp('teal_world', 'SUN', .45, (.45, .72, .80), (-4, -8, 5), (0, 0, 0))
    kit.lamp('moon_rim', 'AREA', 2600, (1, .58, .26), (-2.6, 5.5, 2.6), (.6, 0, -1.4), 1.6)
    kit.lamp('moon_top', 'AREA', 1100, (1, .66, .36), (2.2, 4.4, 3.4), (1.0, 0, -1.4), 1.4)
    kit.lamp('face_key', 'AREA', 270, (.95, .82, .70), (3.2, -5.2, .6), (.8, 0, -1.4), 1.6)
    kit.world((.03, .09, .11), .40)
    kit.depth_fog(1.2, 6.0, FOG, .85)
    kit.depth_fog(-3.6, -8.5, FOG, .95, 'Z')
    cam = kit.camera(50, 4.5)

    def apply(p):
        wolf(p['wolf']); hare(p['hare'])
        c = p['cam']
        kit.aim(cam, (.95, -8.0 + .8 * c, -.95), (.98, 0, -1.62 + .05 * c), (.7, -.6, -1.4))

    return apply
