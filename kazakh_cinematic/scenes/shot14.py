"""Shot 14, 2 s: over the hero's shoulder the wolf drops into the fog of the gorge, eyes on him to the end."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 2.0
BACKDROP = dict(seed=63, moon=(.5, -.6), moon_r=.1)
MOUTH = [0] * 999
GROUND = -1.35
FOG = (.013, .054, .064)


def pose(t):
    f = t + .12
    kick = math.sin(2 * math.pi * 1.7 * t)
    legs = dict(front=((-1.45 + .40 * kick, .70), (-.55 - .40 * kick, .45)), hind=((.55 - .3 * kick, .30), (-.50 + .3 * kick, .85)))
    wolf = dict(at=(.75 + .25 * t, 4.6 + .5 * t, -2.6 - 1.6 * f - 3.3 * f * f), turn=-.35 + .30 * t, tilt=-.55 - .30 * t, bank=.55 + 1.15 * t, size=1., walk=0, still=1., breath=0, hold=1., legs=legs,
                head_at=(0, 0, 0), yaw=.10 * math.sin(3 * t), pitch=.10, roll=.10 * math.sin(2.2 * t), jaw=.42 - .12 * t, lid=.34, gaze_x=0, gaze_z=.12, ear_l=(0, .5), ear_r=(0, .5), wind=t * 4)
    hare = dict(at=(-.62, 0, .004 * math.sin(4 * t)), turn=math.pi - .24, size=.95, lean=.16, yaw=.02, pitch=-.38 - .05 * ease(t, 0, 1.6), roll=0, jaw=0, look_x=0, look_z=-.2, open=.8, frown=.0,
                ears=[(.35 + .25 * ease(t, 0, .8), .16), (.30 + .30 * ease(t, .1, 1.), .18)], wind=t * 1.6)
    return dict(wolf=wolf, hare=hare, cam=ease(t, -.2, 2.2), t=t)


def stage(quality):
    from environments import cliff
    from rigs import hare_rig, kit, wolf_rig
    wolf = wolf_rig.make(quality * .8, full=True, profile=True)
    hare = hare_rig.make('hero', 'young', quality, 21)
    cliff.make((0, -3.15), (7.0, 3.6), GROUND, 9, seed=8, grass=70000, blade=.24)
    cliff.make((.5, 14.5), (20.0, 3.8), GROUND + 2.2, 27, seed=5, grass=11000)
    kit.lamp('teal_world', 'SUN', .5, (.45, .72, .80), (-3, -6, 8), (0, 4, -4))
    kit.lamp('moon_rim', 'AREA', 900, (1, .58, .26), (2.6, 3.2, 3.0), (-.4, 0, -.2), 1.0)
    kit.lamp('moon_left', 'AREA', 420, (1, .66, .36), (-3.0, 2.0, 2.8), (-.6, 0, 0), 1.0)
    fall = kit.lamp('wolf_key', 'AREA', 900, (.98, .78, .55), (3.6, 1.4, 1.5), (1, 5, -4), 1.2)
    kit.world((.03, .09, .11), .40)
    kit.depth_fog(-4.0, -14.0, FOG, .985, 'Z')
    floor = kit.material('fogfloor', (0, 0, 0), 1., spec=0)
    b = floor.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*FOG, 1); b.inputs['Emission Strength'].default_value = 1
    kit.mesh('fogfloor', np.array([[-60, -30, -19.], [60, -30, -19.], [60, 60, -19.], [-60, 60, -19.]]), np.array([[0, 1, 2, 3]]), floor, None)
    drift = kit.mist(-9, 9, -20, -6.5, [6.6, 7.8, 9.0], .34, tuple(1.9 * c for c in FOG))
    cam = kit.camera(25, 5.0)

    def apply(p):
        wolf(p['wolf']); hare(p['hare']); drift(p['t'] * 3)
        c, z = p['cam'], p['wolf']['at'][2]
        fall.location.z = 3.6 + .8 * z
        kit.aim(cam, (.30, -.95 + .12 * c, 2.0), (.42, 4.0, -2.0 - 3.0 * ease(p['t'], .1, 2.)), (.6, 4.6, z))

    return apply
