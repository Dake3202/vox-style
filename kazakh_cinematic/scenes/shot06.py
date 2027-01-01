"""Shot 06, 3 s: the wolf walks off into the fog with his catch; the hares keep their heads down, only the hero looks back."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401
from .shot03 import GROUND

DUR = 3.0
BACKDROP = dict(seed=41, moon=(.40, .19), moon_r=.125)
MOUTH = [0] * 999
FOG = (.030, .105, .118)
_r = np.random.default_rng(5)
ROW = [dict(x=-3.7 + .82 * i + _r.uniform(-.06, .06), y=-2.0 + _r.uniform(-.12, .12), size=s, look=k, turn=_r.uniform(-.25, .25), ph=_r.uniform(0, 6))
       for i, (s, k) in enumerate([(.74, 'elder'), (.55, 'young'), (.70, 'young'), (.76, 'elder'), (.74, 'young'), (.75, 'elder'), (.56, 'young'), (.73, 'young'), (.77, 'elder'), (.70, 'young')])]
HERO, HEAD = 4, .80 * math.pi                     # the hero's place in the row; the wolf's heading


def pose(t):
    d = 1.25 * t
    step = d / 1.95
    wolf = dict(at=(.75 + math.sin(HEAD) * d, 2.5 - math.cos(HEAD) * d, 0), turn=HEAD, size=1., gait='walk', walk=step, cycle=1.95, breath=0.,
                head_at=(0, .05, -.10 + .03 * np.cos(4 * np.pi * step)), yaw=-.25 + .10 * ease(t, 0, 2), pitch=-.05, roll=0., jaw=.17, lid=.2, gaze_x=0., gaze_z=-.1,
                ear_l=(0, -.10), ear_r=(0, .05), wind=t * 1.2)
    sway = math.sin(4 * math.pi * step - .8)
    prey = dict(at=(.02, -.80, -.45), turn=1.25, size=.44, lean=.10 * sway, yaw=.3, pitch=-.45, roll=.25 + .08 * sway, jaw=.02, look_x=0, look_z=-.3, open=.05, frown=0,
                ears=[(1.15, .35), (1.05, .30)], wind=None)
    row = []
    for i, h in enumerate(ROW):
        b = .003 * math.sin(t * 4 + h['ph'])
        q = dict(at=(h['x'], h['y'], GROUND + 1.42 * h['size'] + b), turn=h['turn'], size=h['size'], lean=.10, yaw=.10 * math.sin(h['ph']), pitch=-.48 + .02 * math.sin(t * 1.5 + h['ph']),
                 roll=.05 * math.sin(h['ph'] * 2), jaw=-.02, look_x=0, look_z=-.4, open=.40 - blink(t, .5 + h['ph'] * .4) * .4, frown=.05, ears=[(.85, .30), (.80, .34)], wind=None)
        if i == HERO:
            k = ease(t, .5, 1.5)
            q.update(turn=.35 + .95 * k, lean=.02, yaw=.25 + .55 * k, pitch=-.20 + .24 * k, open=.95 - blink(t, .9) * .95, frown=.30, look_x=.3 * k, look_z=0, ears=[(.30, .18), (.35, .20)])
        row.append(q)
    return dict(wolf=wolf, prey=prey, row=row, t=t, cam=ease(t, -.3, 3.3))


def stage(quality):
    import bpy
    from environments import ground
    from rigs import hare_rig, kit, wolf_rig
    wolf = wolf_rig.make(quality * .8, full=True, profile=True)
    prey = hare_rig.make('prey', 'young', quality * .26, 21, 1.9)
    bpy.data.objects['prey'].parent = bpy.data.objects['ctl_head']
    hares = [hare_rig.make(f'hare{i}', h['look'], quality * .26, 21 if h['look'] == 'young' else 33, 1.9) for i, h in enumerate(ROW)]
    ground.make(GROUND, -9, 11, [(-5.6, -2.7, 8000, .55, .010), (-2.7, 1.2, 9000, .32, .009), (1.2, 6.5, 10000, .40, .012)])
    drift = kit.mist(-9, 11, GROUND, 1.9, np.linspace(7.4, 8.4, 5), .24, FOG)
    kit.lamp('moon_rim', 'AREA', 5200, (1, .58, .26), (-1.5, 7.5, 4.6), (1, 1, -.4), 1.8)
    kit.lamp('moon_top', 'AREA', 1500, (1, .66, .36), (-4.0, 4.5, 4.5), (-1, 0, -.4), 1.8)
    kit.lamp('teal_fill', 'AREA', 560, (.45, .72, .80), (-4.0, -7.5, 3.0), (0, 0, -.8), 5)
    kit.lamp('face_key', 'AREA', 170, (.95, .82, .70), (3.6, -7.5, 1.6), (-.4, -2, -1.4), 2.0)
    kit.world((.03, .09, .11), .40)
    kit.depth_fog(-.2, 11.5, FOG, .93)
    cam = kit.camera(50, 5.6)

    def apply(p):
        wolf(dict(p['wolf'], floor=ground.height)); prey(p['prey']); drift(p['t'])
        for h, q in zip(hares, p['row']):
            h(q)
        kit.aim(cam, (-.1, -10.4 + .35 * p['cam'], -.50), (-.1, 0, -.72), (-.4, -2.0, -1.2))

    return apply
