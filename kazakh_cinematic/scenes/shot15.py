"""Shot 15, 3 s: sunrise. The hares throw up their arms around the rock where the young hero stands."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.0
HAZE = ('#B5794E', '#E0B080')
BACKDROP = dict(seed=77, moon=(.50, .40), moon_r=.13, dawn=True)
MOUTH = [0] * 999
GROUND = -2.6
_r = np.random.default_rng(5)
CROWD = [dict(x=x + _r.uniform(-.1, .1), y=y + _r.uniform(-.15, .15), size=s, look=k, ph=_r.uniform(0, 6.28), front=f)
         for x, y, s, k, f in [(-2.75, -2.0, .74, 'elder', 0), (-1.95, -2.5, .56, 'young', 0), (-1.25, -1.7, .72, 'young', 0), (1.15, -2.1, .75, 'elder', 0), (1.95, -1.7, .70, 'young', 0), (2.70, -2.3, .58, 'young', 0),
                               (-2.9, 1.7, .72, 'young', 1), (-2.05, 1.2, .75, 'elder', 1), (2.05, 1.4, .72, 'elder', 1), (2.95, 1.1, .74, 'young', 1)]]


def pose(t):
    proud = ease(t, .5, 1.9)
    hero = dict(at=(0, 1.0, .004 * math.sin(3 * t)), turn=.10 * math.sin(.8 * t + .3), size=.95, lean=0, yaw=.22 * math.sin(1.3 * t - .6), pitch=-.22 + .30 * proud, roll=.02, jaw=0, look_x=.1 * math.sin(1.3 * t), look_z=.05,
                open=.86 - blink(t, .35) * .85, frown=.28 * proud, ears=[(.45 - .35 * proud, .17), (.50 - .36 * proud, .18)], wind=t)
    crowd = []
    for c in CROWD:
        b = 2 * math.pi * 1.55 * t + c['ph'] * .35
        hop, up = max(math.sin(b), 0) ** 1.4, ease(t, -.3 + c['ph'] * .03, .25 + c['ph'] * .05)
        a = 2.75 * up + .20 * math.sin(b - .5)
        crowd.append(dict(at=(c['x'], c['y'], GROUND + 1.42 * c['size'] + .16 * hop * c['size']), turn=(0 if c['front'] else math.pi) + math.atan2(c['x'], 1. - c['y'] if not c['front'] else -4.) * (.8 if not c['front'] else .5),
                          size=c['size'], lean=0, yaw=.10 * math.sin(b / 2), pitch=.18, roll=.06 * math.sin(b / 2 + 1), jaw=.10 + .30 * hop, look_x=0, look_z=.1, open=.9, frown=-.15,
                          ears=[(.15 + .25 * hop, .20), (.18 + .22 * hop, .22)], arms=((a, .12 + .22 * math.sin(b)), (a - .12, .10 - .22 * math.sin(b + .7))), wind=None))
    return dict(hero=hero, crowd=crowd, cam=ease(t, -.2, 3.2))


def stage(quality):
    from environments import cliff, ground
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality * .8, 21, 1.2)
    crowd = [hare_rig.make(f'c{i}', c['look'], quality * .32, 21 if c['look'] == 'young' else 33, 1.8, back=True, arms=True) for i, c in enumerate(CROWD)]
    cliff.boulder((0, 1.05), (1.35, 1.1, 1.25), -1.33, seed=12)
    ground.make(GROUND, -7, 7, [(-5.0, -1.0, 9000, .36, .009), (-1.0, 2.0, 8000, .30, .010), (2.0, 6.5, 9000, .36, .012)])
    kit.lamp('sun', 'SUN', 4.2, (1, .62, .30), (.6, 9, 2.6), (0, 0, -.8), .05)
    kit.lamp('sun_wrap', 'AREA', 900, (1, .66, .36), (-4.5, 5.0, 2.8), (0, .5, -.8), 2.5)
    kit.lamp('sky_fill', 'AREA', 620, (.80, .82, .88), (-2.5, -8.0, 4.5), (0, 0, -1.), 6)
    kit.lamp('hero_key', 'AREA', 120, (1, .80, .60), (2.2, -3.4, 1.8), (0, 1, 0), 1.2)
    kit.world((.34, .24, .17), .45)
    kit.depth_fog(2.0, 8.5, (.42, .22, .10), .9)
    cam = kit.camera(42, 5.6)

    def apply(p):
        hero(p['hero'])
        for h, q in zip(crowd, p['crowd']):
            h(q)
        c = p['cam']
        kit.aim(cam, (.25 - .3 * c, -7.3 + .9 * c, -1.55 - .1 * c), (0, 0, -1.02 + .12 * c), (0, .8, 0))

    return apply
