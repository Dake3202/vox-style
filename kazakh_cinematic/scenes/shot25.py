"""Shot 25, 3.6 s: a leveret throws himself in front of the old hare: «Оған тиме!»"""
import json
import math
import pathlib
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.6
BACKDROP = dict(seed=83, moon=(.86, .12), moon_r=.10)
GROUND = -1.42
_env = pathlib.Path(__file__).parents[1] / 'audio' / 'shot25_mouth.json'
MOUTH = json.loads(_env.read_text()) if _env.exists() else [0] * 999
LAND = .62


def pose(t):
    m = MOUTH[min(int(round(t * FPS)), len(MOUTH) - 1)]
    q = min(t / LAND, 1); land = math.exp(-max(t - LAND, 0) * 9) * (t >= LAND)
    up = ease(t, LAND + .08, 1.12); s = .62
    leap = dict(at=(-1.9 + 1.95 * q, -.75, GROUND + 1.08 * s + .40 * q * (1 - q) - .17 * ease(q, .55, 1.)), turn=1.5 - .75 * ease(q, .5, 1.), size=s, lean=0, gait='run', walk=.14 + .81 * q, cycle=2.4 / s * .62, yaw=0, pitch=.05, roll=0, jaw=.05, look_x=0, look_z=0,
                open=.95, frown=.30, ears=[(.95 - .3 * q, .16), (1.0 - .3 * q, .18)], wind=None)        # one real bound, then he rears up in front of her
    rear = ease(t, LAND - .02, LAND + .42); stoop = .72 * (1 - rear)                # he lands low, trunk level, and straightens from there
    kid = dict(at=(.05, -.75, GROUND + 1.42 * s * math.cos(stoop) - .02 * (1 - rear)), turn=.70 * (1 - ease(t, LAND, LAND + .45)) + .05, size=s, lean=stoop - .04 * up, yaw=.03 * math.sin(3 * t), pitch=.05 + .95 * stoop + .07 * m + .05 * up, roll=.02 * math.sin(7 * t) * up, jaw=.05 - .03 * up + .36 * m,
               look_x=0, look_z=.18, open=.92 - blink(t, 2.9) * .9, frown=.30 + .04 * up, ears=[(.65 - .45 * up, .16 + .04 * up), (.70 - .45 * up, .18 + .04 * up)],
               arms=((.35 + 1.20 * up + .05 * math.sin(6 * t), .10), (.35 + 1.20 * up - .05 * math.sin(6 * t + 1), .10)), wind=t * 1.4)
    old = dict(at=(.42, .55, .0 + .004 * math.sin(2.5 * t)), turn=-.22, size=.98, lean=.14, yaw=-.12 + .16 * ease(t, .6, 1.2), pitch=-.26 - .14 * ease(t, .7, 1.5), roll=-.05, jaw=0, look_x=-.05, look_z=-.25 * ease(t, .6, 1.2),
               open=.50 + .30 * ease(t, .55, .9) - blink(t, 2.2) * .7, frown=-.30, ears=[(.85, .32), (.95, .36)], wind=t)
    side = [dict(at=(x, 1.5, GROUND + 1.42 * z), turn=a, size=z, lean=0, yaw=.25 * ease(t, .7, 1.3) * (1 if x < 0 else -1), pitch=-.16, roll=0, jaw=0, look_x=0, look_z=0, open=.8 - blink(t, 1 + abs(x)) * .8, frown=-.12, ears=[(.4, .2), (.45, .22)], wind=None)
            for x, z, a in ((-1.75, .80, .15), (-.85, .74, .10), (1.85, .78, -.2))]
    return dict(leap=leap, air=t < LAND, kid=kid, old=old, side=side, cam=ease(t, .1, 3.8), land=land)


def stage(quality):
    from environments import ground
    from rigs import hare_rig, kit
    before = set(kit.bpy.data.objects)
    kid = hare_rig.make('kid', 'young', quality, 21, 1.1, arms=True)
    sitting = set(kit.bpy.data.objects) - before; before |= sitting
    leap = hare_rig.make('leap', 'young', quality * .7, 21, 1.2, full=True)
    leaping = set(kit.bpy.data.objects) - before
    old = hare_rig.make('old', 'old', quality * .9, 33, 1.)
    side = [hare_rig.make(f's{i}', k, quality * .4, 21 if k == 'young' else 33, 1.6) for i, k in enumerate(('elder', 'young', 'elder'))]
    ground.make(GROUND, -5, 5, [(-2.6, .4, 12000, .20, .006), (.4, 6.5, 9000, .36, .009)])
    kit.lamp('moon_rim', 'AREA', 620, (1, .58, .26), (1.9, 3.0, 2.4), (0, 0, -.4), .9)
    kit.lamp('moon_top', 'AREA', 360, (1, .66, .36), (-2.0, 2.8, 2.4), (0, 0, -.4), .9)
    kit.lamp('teal_fill', 'AREA', 72, (.45, .72, .80), (-2.4, -3.8, 1.0), (0, 0, -.5), 2.0)
    kit.lamp('face_key', 'AREA', 74, (.98, .82, .66), (1.5, -3.8, .8), (0, -.4, -.6), 1.0)
    kit.world((.03, .09, .11), .35)
    kit.depth_fog(1.0, 6.5, (.016, .062, .072), .85)
    cam = kit.camera(50, 4.0)

    def apply(p):
        kid(p['kid']); leap(p['leap'])
        for o in sitting if p['air'] else leaping:
            o.hide_render = True
        for o in leaping if p['air'] else sitting:
            o.hide_render = False if o.name.split('.')[0] not in ('tear', 'shine', 'glint') else o.hide_render
        old(p['old'])
        for h, q in zip(side, p['side']):
            h(q)
        c = p['cam']
        kit.aim(cam, (.02, -4.9 + .75 * c, -.55 + .02 * p['land']), (.05, 0, -.42 - .10 * c), (0, -.85, -.5))

    return apply
