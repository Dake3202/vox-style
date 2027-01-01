"""Shot 19, 4 s: the vixen comes out of the dark with her pack: «Қасқыр жоқ па? Қандай тамаша...»"""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401
from .shot03 import GROUND

DUR = 4.0
BACKDROP = dict(seed=101, moon=(.5, -.8), moon_r=.1)
HAZE = ('#1D4249', '#3A5F63')
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot19_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999
PACK = [(-3.3, 1.7, .62, .45, 0.), (-2.15, 3.0, .60, .30, 2.), (2.35, 2.2, .62, -.40, 1.), (3.6, 1.5, .64, -.55, 3.)]


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    stop = ease(t, .7, 1.25); d = 2.1 * (1 - min(t, 1.2) / 1.2) ** 1.35      # distance still to go along her heading
    br = math.sin(2 * math.pi * t / 2.4)
    fox = dict(at=(.35 + .41 * d, .91 * d, 0), turn=-.42 + .06 * stop, size=1., gait='walk', walk=.63 - d / 1.9, cycle=1.9, settle=ease(t, .8, 1.25), breath=br, head_at=(0, .10, .34 + .10 * stop + .015 * br), yaw=.30 + .10 * math.sin(1.1 * t - .4), pitch=-.05 - .10 * ease(t, 1.9, 2.5) + .03 * m,
               roll=.04 + .09 * ease(t, 2.0, 2.7), jaw=-.075 + .24 * m, lid=.42 + .14 * ease(t, 2.0, 2.6) + .5 * blink(t, 1.75), gaze_x=.05, gaze_z=-.10, cross=.24, ear_l=(.1 * blink(t, .9, .3), .02), ear_r=(-.12 * blink(t, 2.9, .3), .02), wind=t)
    pack = [dict(at=(x + .25 * math.copysign(1, -x) * ease(t, 0, 3), yy - .35 * ease(t, 0, 3.), GROUND * (1 - s)), turn=a, size=s, gait='walk', walk=.43 * ease(t, 0, 3) / s + i * .3, cycle=1., settle=ease(t, 2.4, 3.), breath=math.sin(3 * t + i), head_at=(0, -.05, -.50 + .04 * math.sin(2 * t + i)), yaw=.15 * math.sin(.9 * t + i * 2), pitch=.02, roll=0,
                 jaw=.03 + .03 * math.sin(3 * t + i), lid=.28, gaze_x=0, gaze_z=-.05, ear_l=(0, .25), ear_r=(0, .2), wind=t) for (x, yy, s, a, i) in PACK]
    return dict(fox=fox, pack=pack, cam=ease(t, -.2, 4.3))


def stage(quality):
    from environments import ground, log
    from rigs import kit, wolf_rig
    fox = wolf_rig.make(quality, full=True, look='fox')
    pack = [wolf_rig.make(quality * .28, full=True, look='fox') for _ in PACK]
    ground.make(GROUND, -8, 8, [(-3.5, 0, 9000, .40, .010), (0, 6.5, 14000, .44, .012)])
    rng = np.random.default_rng(3)
    for i, (x, y, r) in enumerate(((-4.9, 3.0, .50), (-1.2, 5.4, .44), (1.6, 5.8, .46), (4.9, 3.6, .55), (-3.4, 6.2, .42), (3.6, 6.4, .42))):
        log.trunk((x, y, GROUND - .1), (x + rng.uniform(-.4, .4), y, 5.2), r, seed=90 + i, name=f'tree{i}')
    kit.lamp('moon_rim', 'AREA', 1500, (.70, .86, .95), (3.0, 6.0, 4.0), (0, 0, -.6), 1.8)
    kit.lamp('moon_left', 'AREA', 1500, (1, .66, .36), (-4.6, 4.0, 3.6), (0, 0, -.6), 1.6)
    kit.lamp('teal_fill', 'AREA', 260, (.45, .72, .80), (-3.4, -6.5, 2.6), (0, 0, -.6), 4)
    kit.lamp('face_key', 'AREA', 210, (1, .84, .68), (3.0, -5.6, 1.8), (.1, 0, -.1), 1.8)
    kit.world((.03, .09, .11), .40)
    kit.depth_fog(1.6, 8.0, (.012, .048, .058), .92)
    cam = kit.camera(46, 4.5)

    def apply(p):
        fox(dict(p['fox'], floor=ground.height))
        for h, q in zip(pack, p['pack']):
            h(dict(q, floor=ground.height))
        c = p['cam']
        kit.aim(cam, (-.1, -8.6 + 1.9 * c, -.55 + .15 * c), (.02, 0, -.98 + .42 * c), (.2, p['fox']['at'][1] - .6, 0))

    return apply
