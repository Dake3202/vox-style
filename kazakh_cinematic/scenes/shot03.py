"""Shot 03, 3.8 s: the wolf walks along the line of hares, camera drifting with him, then turns his eye on them."""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.8
BACKDROP = dict(seed=41, moon=(.47, .17), moon_r=.125)
GROUND = -2.45
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot03_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999
_lips = _env.with_name(_env.name.replace('_mouth', '_lips'))
LIPS = json.loads(_lips.read_text()) if _lips.exists() else [(0, 0)] * 999
_r = np.random.default_rng(12)
ROW = [dict(x=-4.15 + .74 * i + _r.uniform(-.07, .07), y=-1.95 + _r.uniform(-.12, .12), size=s, look=k, turn=_r.uniform(-.35, .25), ph=_r.uniform(0, 6))
       for i, (s, k) in enumerate([(.74, 'elder'), (.55, 'young'), (.52, 'young'), (.68, 'young'), (.75, 'elder'), (.71, 'young'), (.77, 'elder'), (.69, 'young'), (.74, 'young'), (.76, 'elder'), (.70, 'young'), (.73, 'elder')])]


def walk_x(t):
    """Wolf head position along the row: steady pace that eases to a stop."""
    return -2.05 + 1.02 * (t - .55 * max(0., t - 2.3) ** 2 / 1.5 if t < 3.6636 else 2.9818)


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    x = walk_x(t)
    br, turn = np.sin(2 * np.pi * t / 2.6), ease(t, 1.35, 2.5)
    step = (x - walk_x(9.)) / 1.95 + 4.63                                # halts with the paws on the ground
    wolf = dict(at=(x, .75, 0), turn=math.pi / 2, size=1., gait='walk', walk=step, cycle=1.95, settle=ease(t, 3.1, 3.7), breath=br,
                head_at=(0, .05, -.22 - .06 * turn + .03 * np.cos(4 * np.pi * step)), yaw=-.16 - .94 * turn, pitch=-.10 - .06 * turn + .02 * br + .012 * m, roll=.05 * turn,
                jaw=-.045 + .36 * m, lips=LIPS[min(int(round(t * FPS)), len(LIPS) - 1)], lid=np.clip(.16 + max(blink(t, 1.45), 0), 0, 1), gaze_x=-.10 - .30 * (1 - turn), gaze_z=-.30,
                ear_l=(.2 * blink(t, .8, .25), .10), ear_r=(-.2 * blink(t, 2.0, .25), .10), wind=t)
    row = []
    for i, h in enumerate(ROW):
        near = math.exp(-((x + 1.0 - h['x']) / 1.0) ** 2)                 # fear peaks as the muzzle passes above
        side = np.clip((x + .8 - h['x']) / 2.5, -1, 1)
        sh = .010 * near * math.sin(t * 43 + h['ph'])
        row.append(dict(at=(h['x'], h['y'], GROUND + 1.42 * h['size'] + .003 * math.sin(t * 4 + h['ph'])), turn=h['turn'], size=h['size'], lean=.05 * near,
                        yaw=.30 * side * (1 - near) + sh, pitch=-.12 - .30 * near, roll=.04 * math.sin(h['ph']), jaw=-.02, look_x=.35 * side, look_z=.12 - .4 * near,
                        open=.95 - .55 * near - blink(t, .4 + h['ph'] * .5) * .9, frown=.12 + .15 * near,
                        ears=[(.15 + .75 * near, .20 + .10 * near), (.12 + .75 * near, .22 + .10 * near)], wind=None))
    return dict(wolf=wolf, row=row, cam=x, t=t)


def pan(t):
    """Backdrop drift in pixels, following the tracking camera."""
    return 62 * (.55 * (walk_x(t) + 2.05))


BREATH_DIR = 1
_LIPS = ([0, 8, 16, 24, 32, 40, 48, 56, 64, 72, 80, 88], [.478, .47, .46, .49, .51, .49, .50, .53, .52, .51, .52, .52],
         [.475, .50, .52, .53, .555, .57, .55, .52, .54, .55, .56, .57])      # frame, y, x of the lips on screen


def mouth_px(p):
    w, h = SIZE
    f = p['t'] * FPS
    return w * np.interp(f, *_LIPS[::2]), h * np.interp(f, *_LIPS[:2])


def stage(quality):
    from environments import ground
    from rigs import hare_rig, kit, wolf_rig
    wolf = wolf_rig.make(quality, full=True, profile=True)
    hares = [hare_rig.make(f'hare{i}', h['look'], quality * .26, 21 if h['look'] == 'young' else 33, 1.9) for i, h in enumerate(ROW)]
    ground.make(GROUND, -9, 11, [(-5.6, -2.7, 8000, .55, .010), (-2.7, 1.2, 9000, .32, .009), (1.2, 6.5, 10000, .40, .012)])
    kit.lamp('moon_rim', 'AREA', 5200, (1, .58, .26), (1.0, 6.5, 4.2), (0, 0, -.4), 1.8)
    kit.lamp('moon_top', 'AREA', 1500, (1, .66, .36), (-4.0, 4.5, 4.5), (-1, 0, -.4), 1.8)
    kit.lamp('teal_fill', 'AREA', 520, (.45, .72, .80), (-4.0, -7.5, 3.0), (0, 0, -.8), 5)
    kit.lamp('face_key', 'AREA', 200, (.95, .82, .70), (4.2, -6.5, 2.2), (.8, 0, -.6), 2.4)
    kit.world((.03, .09, .11), .40)
    cam = kit.camera(50, 5.6)

    def apply(p):
        wolf(dict(p['wolf'], floor=ground.height))
        for h, q in zip(hares, p['row']):
            h(q)
        x = -.95 + .55 * (p['cam'] + 2.05)
        kit.aim(cam, (x, -10.6, -.55), (x, 0, -.72), (x, .2, 0))

    return apply
