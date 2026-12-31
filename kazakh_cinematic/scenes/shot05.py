"""Shot 05, 3.6 s: the young hare breaks out of the line and shouts at the wolf; the wolf's shadow falls on him."""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.6
BACKDROP = dict(seed=53, moon=(.80, .20), moon_r=.12)
GROUND = -1.42
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot05_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999
BACK = [dict(x=-1.62, y=1.45, size=1.02, look='elder', ph=.3), dict(x=-.80, y=1.60, size=.80, look='young', ph=1.9),
        dict(x=.88, y=1.55, size=1.05, look='elder', ph=3.1), dict(x=1.72, y=1.40, size=.92, look='young', ph=4.4)]


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    out, dread = ease(t, .30, 1.15), ease(t, 2.45, 3.1)
    hop = .06 * abs(math.sin(2 * math.pi * out)) if 0 < out < 1 else 0.      # two bounds out of the line
    br = math.sin(2 * math.pi * t / .9)
    tremble = .004 * math.sin(t * 47) * (.4 + dread)
    hero = dict(at=(.04 * out, 1.35 - 1.95 * out + .10 * dread, GROUND + 1.42 * .92 + hop + .005 * br), turn=-.10 * out, size=.92,
                lean=.10 * math.sin(math.pi * out) - .07 * ease(t, 1.1, 1.5) - .05 * dread,
                yaw=.22 * (1 - out) - .16 * out + tremble, pitch=-.12 + .24 * out + .05 * m + .08 * dread, roll=-.04 * out,
                jaw=-.02 + .42 * m + .05 * dread, look_x=.20 * (1 - out) - .16 * out, look_z=.02 + .16 * out + .10 * dread,
                open=.92 + .10 * out + .10 * dread - max(blink(t, .25), blink(t, 2.42)) * 1.05, frown=.12 + .26 * out - .22 * dread,
                ears=[(.10 + .42 * out + .30 * dread, .18 + .10 * dread), (.14 + .42 * out + .30 * dread, .20 + .10 * dread)], wind=t)
    row = []
    for h in BACK:
        gasp = ease(t, .7 + .1 * h['ph'], 1.1 + .1 * h['ph'])
        side = -np.sign(h['x'])
        row.append(dict(at=(h['x'], h['y'], GROUND + 1.42 * h['size'] + .004 * math.sin(t * 5 + h['ph'])), turn=.10 * side, size=h['size'],
                        yaw=.45 * side * gasp + .004 * math.sin(t * 43 + h['ph']), pitch=-.22 + .14 * gasp - .12 * dread, roll=0, jaw=-.02 + .10 * gasp, look_x=.25 * side * gasp, look_z=-.15,
                        open=.70 + .38 * gasp - blink(t, .4 + h['ph'] * .55) * .95, frown=.16,
                        ears=[(.30 + .25 * dread, .22), (.25 + .30 * dread, .24)], wind=None))
    return dict(hero=hero, row=row, cam=ease(t, .1, 3.4), shadow=dread)


def shade(t, w, h):
    """The wolf's shadow slides down over the hare."""
    yy = np.mgrid[0:h, 0:w][0] / h
    return 1 - .42 * np.clip(1.7 * ease(t, 2.4, 3.2) - yy, 0, 1) ** .8


def stage(quality):
    from environments import ground
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality, 21)
    row = [hare_rig.make(f'back{i}', h['look'], quality * .45, 21 if h['look'] == 'young' else 33, 1.5) for i, h in enumerate(BACK)]
    ground.make(GROUND, -6, 6, [(-1.6, .9, 6500, .40, .007), (.9, 5.5, 9000, .36, .009)])
    kit.lamp('moon_rim', 'AREA', 900, (1, .58, .26), (2.6, 4.2, 2.6), (0, 0, -.1), 1.2)
    kit.lamp('moon_top', 'AREA', 380, (1, .66, .36), (-2.0, 3.6, 2.8), (0, 0, .1), 1.2)
    kit.lamp('teal_fill', 'AREA', 110, (.45, .72, .80), (-2.4, -3.6, 1.2), (0, 0, -.2), 2.2)
    kit.lamp('face_key', 'AREA', 105, (.98, .80, .62), (1.7, -3.4, 1.5), (0, 0, 0), 1.1)
    kit.world((.03, .09, .11), .35)
    cam = kit.camera(55, 2.4)

    def apply(p):
        hero(p['hero'])
        for h, q in zip(row, p['row']):
            h(q)
        c = p['cam']
        kit.aim(cam, (0, -5.0 + .55 * c, .10 - .12 * c), (0, 0, -.22 + .10 * c), (0, p['hero']['at'][1] - .3, 0))

    return apply
