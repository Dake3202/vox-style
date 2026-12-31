"""Shot 22, 4 s: the full moon again. The leader himself walks along the row; foxes watch from the trees."""
import math
import numpy as np
from rigs.gait import hops
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 4.0
BACKDROP = dict(seed=41, moon=(.47, .15), moon_r=.115)
MOUTH = [0] * 999
GROUND = -2.45
_r = np.random.default_rng(31)
ROW = [dict(x=-4.6 + .80 * i + _r.uniform(-.07, .07), y=1.15 + _r.uniform(-.12, .12), size=s, look=k, turn=_r.uniform(-.25, .25), ph=_r.uniform(0, 6))
       for i, (s, k) in enumerate([(.70, 'elder'), (.66, 'young'), (.50, 'young'), (.68, 'elder'), (.72, 'young'), (.64, 'elder'), (.48, 'young'), (.70, 'young'), (.72, 'old'), (.68, 'young'), (.70, 'elder'), (.66, 'young')])]
FOXES = [(-3.9, 4.3), (-1.9, 5.0), (.3, 4.6), (2.4, 5.1), (4.4, 4.4)]


def pose(t):
    g = hops(t / 1.25 + .15)                                       # three unhurried hops along the row
    x = -2.65 + 1.265 * g
    lead = dict(at=(x, -1.2 - .1 * (x + 1), GROUND + 1.08 * 1.15), turn=math.pi / 2 - .10, size=1.15, lean=0, gait='hop', walk=g, cycle=1.1, yaw=.42 * math.sin(.8 * t - .8) + .10, pitch=-.12, roll=0,
                jaw=0, look_x=.25, look_z=-.1, open=.66 - blink(t, 1.6) * .6, frown=.42, ears=[(.26 + .16 * math.sin(2 * math.pi * g), .14), (.30 + .16 * math.sin(2 * math.pi * g - .5), .15)], wind=None)
    row = []
    for h in ROW:
        near = math.exp(-((x + .9 - h['x']) / .9) ** 2); side = np.clip((x + .6 - h['x']) / 2.5, -1, 1)
        row.append(dict(at=(h['x'], h['y'], GROUND + 1.42 * h['size'] + .003 * math.sin(t * 4 + h['ph'])), turn=h['turn'], size=h['size'], lean=.05 * near, yaw=.35 * side * (1 - near) + .010 * near * math.sin(t * 43 + h['ph']),
                        pitch=-.12 - .28 * near, roll=.04 * math.sin(h['ph']), jaw=-.02, look_x=.35 * side, look_z=.05 - .35 * near, open=.90 - .45 * near - blink(t, .4 + h['ph'] * .5) * .9, frown=-.05 + .15 * near,
                        ears=[(.15 + .70 * near, .20 + .10 * near), (.12 + .70 * near, .22 + .10 * near)], wind=None))
    return dict(lead=lead, row=row, cam=-2.7 + .95 * t, t=t)


def pan(t):
    return 62 * .5 * .95 * t


def stage(quality):
    from environments import ground, log
    from rigs import hare_rig, kit
    lead = hare_rig.make('lead', 'young', quality, 21, 1.1, full=True)
    row = [hare_rig.make(f'r{i}', h['look'], quality * .26, 21 if h['look'] == 'young' else 33, 1.9) for i, h in enumerate(ROW)]
    ground.make(GROUND, -8, 8, [(-5.6, -1.7, 9000, .36, .009), (-1.7, .6, 9000, .20, .008), (.6, 6.5, 12000, .40, .012)])
    rng = np.random.default_rng(3)
    for i, (x, y, r) in enumerate(((-5.6, 3.4, .44), (-3.0, 5.6, .40), (-.8, 3.9, .38), (1.6, 5.8, .42), (3.5, 3.7, .42), (6.0, 5.0, .46))):
        log.trunk((x, y, GROUND - .1), (x + rng.uniform(-.4, .4), y, 5.2), r, seed=100 + i, name=f'tree{i}')
    kit.lamp('moon_rim', 'AREA', 4200, (1, .58, .26), (1.0, 6.5, 4.2), (0, 0, -1.0), 1.8)
    kit.lamp('moon_top', 'AREA', 1300, (1, .66, .36), (-4.0, 4.5, 4.5), (-1, 0, -1.0), 1.8)
    kit.lamp('teal_fill', 'AREA', 480, (.45, .72, .80), (-4.0, -7.5, 3.0), (0, 0, -1.2), 5)
    kit.lamp('face_key', 'AREA', 190, (.95, .82, .70), (4.2, -6.5, 2.0), (.5, 0, -1.2), 2.4)
    kit.world((.03, .09, .11), .40)
    kit.depth_fog(1.4, 7.0, (.014, .056, .066), .92)
    glow = kit.material('foxeye', (0, 0, 0), 1., spec=0)
    b = glow.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.16, .95, .27, 1); b.inputs['Emission Strength'].default_value = 1.1
    eyes = []
    for i, (x, y) in enumerate(FOXES):
        for s in (-1, 1):
            q = kit.ball('fe', (x + s * .085, y, GROUND + 1.55 + .12 * (i % 2)), .062, glow, None, (1, .4, .55), 20); q.rotation_euler = (0, s * -.42, 0); eyes.append((q, i))
    cam = kit.camera(48, 5.6)

    def apply(p):
        lead(dict(p['lead'], floor=ground.height))
        for h, q in zip(row, p['row']):
            h(q)
        for q, i in eyes:
            q.hide_render = blink(p['t'], .6 + .7 * i) > .5
        x = .5 + .5 * (p['cam'] + 2.7) - .75
        kit.aim(cam, (x, -9.4, -1.05), (x, 0, -1.22), (x, -.9, -1.2))

    return apply
