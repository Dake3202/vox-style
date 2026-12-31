"""Shot 18, 3 s: out of the black forest green eyes open, pair after pair."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.0
BACKDROP = dict(seed=101, moon=(.5, -.8), moon_r=.1)
HAZE = ('#16343A', '#2B4A50')
MOUTH = [0] * 999
GROUND = -1.5
_r = np.random.default_rng(14)
EYES = []
while len(EYES) < 24:
    y = _r.uniform(.8, 8.5); x = _r.uniform(-.42, .42) * (y + 6.5)
    if all(abs(x - e['x']) / (y + 6.5) > .055 or abs(y - e['y']) > 2.2 for e in EYES):
        EYES.append(dict(x=x, y=y, z=GROUND + _r.uniform(.75, 1.25), on=.15 + 2.1 * (_r.random() ** .8), tilt=_r.uniform(-.1, .1), blink=_r.uniform(1.6, 3.2), ph=_r.uniform(0, 6)))
EYES.sort(key=lambda e: -e['y'])
for _i, _e in enumerate(EYES):                       # the far pairs open first, the nearest last
    _e['on'] = .12 + 1.9 * _i / len(EYES) + _r.uniform(0, .15)


def pose(t):
    return dict(t=t, cam=ease(t, -.2, 3.4), eyes=[(ease(t, e['on'], e['on'] + .16) * (1 - .95 * blink(t, max(e['blink'], e['on'] + .6)))) for e in EYES])


def shade(t, w, h):
    yy, xx = np.mgrid[0:h, 0:w]
    return .55 - .25 * np.clip(np.hypot((xx - w / 2) / w, (yy - h * .55) / h) * 1.5, 0, 1) + .35 * np.exp(-((yy - h * .52) / (h * .16)) ** 2)


def stage(quality):
    from environments import ground, log
    from rigs import kit
    ground.make(GROUND, -8, 8, [(-3.5, 1.0, 11000, .34, .008), (1.0, 6.5, 13000, .42, .012)])
    rng = np.random.default_rng(3)
    for i, (x, y, r) in enumerate(((-2.7, -.6, .50), (2.75, -.2, .56), (-3.9, 2.6, .44), (-1.3, 3.8, .36), (1.5, 4.2, .38), (3.7, 3.0, .46), (-2.9, 6.2, .40), (.2, 7.0, .42), (3.0, 6.8, .40), (-5.4, 5.2, .45), (5.6, 5.6, .5))):
        log.trunk((x, y, GROUND - .1), (x + rng.uniform(-.4, .4), y, 5.2), r, seed=80 + i, name=f'tree{i}')
    pairs = []
    for i, e in enumerate(EYES):
        m = kit.material(f'glow{i}', (0, 0, 0), 1., spec=0)
        b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (.16, .95, .27, 1); b.inputs['Emission Strength'].default_value = 1.15
        g = kit.add('pair', None); g.location = (e['x'], e['y'], e['z'])
        o = []
        for s in (-1, 1):
            q = kit.ball('eye', (s * .095, 0, 0), .048, m, g, (1, .4, .55), 24); q.rotation_euler = (0, s * -.42, 0); o.append(q)
        pairs.append((g, o, e))
    kit.lamp('moon_top', 'AREA', 1500, (.45, .75, .85), (0, 7.0, 5.0), (0, 2, -1), 4)
    kit.lamp('teal_fill', 'AREA', 60, (.45, .72, .80), (0, -6.0, 3.0), (0, 0, -.8), 5)
    kit.world((.02, .06, .08), .35)
    kit.depth_fog(.5, 9.0, (.006, .026, .032), .93)
    for i in range(len(EYES)):                        # the glow itself is not dimmed by fog
        nt = kit.bpy.data.materials[f'glow{i}'].node_tree
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); nt.links.new(nt.nodes['Principled BSDF'].outputs[0], out.inputs[0])
    cam = kit.camera(38, 8)

    def apply(p):
        for (g, o, e), k in zip(pairs, p['eyes']):
            g.rotation_euler = (0, e['tilt'], .15 * math.sin(p['t'] * .9 + e['ph']))
            g.location.x = e['x'] + .03 * math.sin(p['t'] * 1.3 + e['ph'])
            for q in o:
                q.hide_render = k < .06; q.scale = (1, .4, .55 * max(k, .05))
        c = p['cam']
        kit.aim(cam, (0, -6.6 + 1.5 * c, -.55), (0, 2, -.62), (0, 1, -.6))

    return apply
