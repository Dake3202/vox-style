"""Shot 14, 2 s: through the hero's eyes, looking down over the edge, the wolf drops away backwards into the gorge, clawing at the air until the fog takes him."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 2.0
BACKDROP = dict(seed=63, moon=(.5, -.6), moon_r=.1)
MOUTH = [0] * 999
GROUND = -1.35
G = 8.6                                                  # free fall for a wolf this size in scene units, halved
FOG = (.013, .054, .064)


def drop(t):
    """Distance fallen: the claws drag for a moment, then nothing holds him."""
    f = max(t - .10, 0)
    return .5 * min(t, .10) + .9 * f + G * f * f


def paddle(t, hz, phase, mid, swing, knee, bend):
    """One leg scrabbling at the air: hip and knee out of step, each leg at its own pace."""
    a = 2 * math.pi * hz * t + phase
    return (mid + swing * math.sin(a), knee + bend * math.sin(a - 1.1))


def pose(t):
    f = max(t - .10, 0)
    legs = dict(front=(paddle(t, 2.9, 0, -.95, .62, .55, .42), paddle(t, 2.5, 2.4, -.80, .66, .60, .42)),
                hind=(paddle(t, 2.3, 1.1, .10, .58, .65, .45), paddle(t, 2.7, 3.9, .22, .55, .60, .45)))
    wolf = dict(at=(1.05 + .25 * f, 2.65 + 1.9 * f, -2.35 - drop(t)), turn=-.12 + .75 * f, tilt=-1.55 - .85 * f - .15 * f * f, bank=.10 + .42 * f, size=1., walk=0, still=1., breath=0, hold=1., legs=legs,
                head_at=(0, 0, 0), yaw=.20 * math.sin(7.5 * t), pitch=-.05 - .22 * ease(t, .1, .6), roll=.16 * math.sin(6.1 * t + 1), jaw=.22 + .26 * ease(t, .05, .3), lid=.02, gaze_x=0, gaze_z=.12,
                ear_l=(0, .5 + .12 * math.sin(23 * t)), ear_r=(0, .5 + .12 * math.sin(21 * t + 1)), wind=t * 5)
    return dict(wolf=wolf, cam=ease(t, -.2, 2.2), t=t)


def stage(quality):
    from environments import cliff
    from rigs import kit, wolf_rig
    wolf = wolf_rig.make(quality * .8, full=True, profile=True)
    cliff.make((0, -3.15), (7.0, 3.6), GROUND, 9, seed=8, grass=70000, blade=.24)
    cliff.make((.5, 12.6), (20.0, 3.8), GROUND + 2.2, 34, seed=5, grass=11000)
    kit.lamp('teal_world', 'SUN', .5, (.45, .72, .80), (-3, -6, 8), (0, 4, -4))
    kit.lamp('moon_rim', 'AREA', 420, (1, .58, .26), (2.2, 3.4, 3.2), (-.4, .4, .2), .6)
    kit.lamp('moon_left', 'AREA', 120, (1, .66, .36), (-3.0, 2.0, 2.8), (-.6, 0, 0), 1.0)
    fall = kit.lamp('wolf_key', 'AREA', 430, (.98, .78, .55), (4.2, 6.2, 1.5), (1.1, 3.2, -2.5), 1.6)
    fall.data.spread = math.radians(75)                   # on him, not on the walls
    kit.world((.03, .09, .11), .40)
    kit.depth_fog(-6.5, -24.0, FOG, .985, 'Z')
    floor = kit.material('fogfloor', (0, 0, 0), 1., spec=0)
    b = floor.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*FOG, 1); b.inputs['Emission Strength'].default_value = 1
    kit.mesh('fogfloor', np.array([[-60, -30, -29.], [60, -30, -29.], [60, 60, -29.], [-60, 60, -29.]]), np.array([[0, 1, 2, 3]]), floor, None)
    drift = kit.mist(-9, 9, -28, -10.5, [6.6, 7.8, 9.0], .34, tuple(1.9 * c for c in FOG))
    cam = kit.camera(25, 5.0)
    rng = np.random.default_rng(4); rock = kit.material('crumb', (.022, .020, .018), .95, spec=.05); stones = []
    for i in range(15):                                  # crumbs of the edge he tore loose fall with him
        r = float(rng.uniform(.02, .07)) * (1.5 if i < 3 else 1)
        o = kit.ball('crumb', (0, 0, 0), r, rock, None, tuple(rng.uniform(.6, 1.1, 3)), 7)
        for p in o.data.polygons: p.use_smooth = False
        stones.append((o, np.array([rng.uniform(-.3, 2.3), rng.uniform(.5, 1.1), rng.uniform(-1.8, -1.4)]), np.array([rng.uniform(-.7, .7), rng.uniform(.2, 1.3), rng.uniform(-.6, 1.2)]), rng.uniform(-9, 9, 3), rng.uniform(0, .5)))

    def apply(p):
        wolf(p['wolf']); drift(p['t'] * 3)
        c, z = p['cam'], p['wolf']['at'][2]
        for o, at, v, spin, wait in stones:
            f = max(p['t'] - wait, 0) + .04
            o.location = (at[0] + v[0] * f, at[1] + v[1] * f, at[2] + v[2] * f - G * f * f); o.rotation_euler = tuple(spin * f)
        fall.location.z = 3.4 + z
        kit.aim(cam, (.62 + .012 * math.sin(p['t'] * 2.3), .98 + .10 * c, 2.75 - .15 * c), (.80 + .10 * c, 3.45, -6.0 - 1.2 * c), (.6, 2.5 + .1 * max(-z - 2, 0), max(z, -12)))

    return apply
