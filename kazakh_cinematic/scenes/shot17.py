"""Shot 17, 3 s: a quiet month. The hares sleep by their lit burrow while the hero keeps watch on the rock."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.0
BACKDROP = dict(seed=17, moon=(.46, .17), moon_r=.13)
MOUTH = [0] * 999
GROUND = -2.4
SLEEP = [(-1.55, -1.6, .62, 'elder', .5), (-.85, -2.0, .60, 'young', -.3), (-.25, -1.5, .40, 'young', .4), (.35, -1.9, .63, 'elder', -.5), (1.1, -1.6, .42, 'young', .1), (1.75, -1.95, .60, 'young', -.4)]


def pose(t):
    hero = dict(at=(1.15, 1.0, .004 * math.sin(3 * t)), turn=.75, size=.85, lean=0, yaw=-.75 + 1.0 * ease(t, .6, 2.2), pitch=.02, roll=0, jaw=0, look_x=-.2 + .4 * ease(t, .4, 1.8), look_z=0,
                open=.84 - blink(t, .5) * .8, frown=.12, ears=[(.10 + .25 * blink(t, 1.3, .3), .15), (.10, .16 + .2 * blink(t, 2.2, .3))], wind=t)
    row = [dict(at=(x, y, GROUND + 1.42 * s - .46 * s + .010 * math.sin(2 * math.pi * t / 2.4 + i)), turn=a, size=s, lean=.12, yaw=.1, pitch=-.42 + .03 * math.sin(2 * math.pi * t / 2.4 + i), roll=.22 * (-1) ** i,
                jaw=0, look_x=0, look_z=0, open=0., frown=0, ears=[(1.05, .30), (1.0, .34)], wind=None) for i, (x, y, s, _, a) in enumerate(SLEEP)]
    return dict(hero=hero, row=row, cam=ease(t, -.3, 3.3), t=t)


def stage(quality):
    from environments import cliff, ground
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality * .7, 21, 1.3)
    row = [hare_rig.make(f's{i}', h[3], quality * .32, 21 if h[3] == 'young' else 33, 1.8) for i, h in enumerate(SLEEP)]
    ground.make(GROUND, -7, 7, [(-5.0, -2.4, 11000, .42, .009), (-2.4, 1.0, 11000, .24, .008), (1.0, 6.5, 9000, .36, .012)])
    cliff.boulder((1.1, 1.1), (1.55, 1.0, 1.1), -1.22, seed=5)
    mound = cliff.boulder((-3.2, 2.3), (2.3, 1.6, 2.3), -.62, seed=9, name='mound', flat=.97)
    mound.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.026, .034, .024, 1)
    glow = kit.material('hole', (.0, .0, .0), 1., spec=0)
    nt = glow.node_tree; b = nt.nodes['Principled BSDF']                      # firelight deepest in the tunnel, dying towards the rim
    geo, dist, ramp = (nt.nodes.new(k) for k in ('ShaderNodeNewGeometry', 'ShaderNodeVectorMath', 'ShaderNodeValToRGB'))
    dist.operation = 'DISTANCE'; dist.inputs[1].default_value = (-2.62, .56, -1.92)
    e = ramp.color_ramp.elements; e[0].position, e[0].color = 0., (1., .42, .10, 1); e[1].position, e[1].color = .62, (.022, .006, .002, 1)
    mid = e.new(.26); mid.color = (.42, .105, .020, 1)
    nt.links.new(geo.outputs['Position'], dist.inputs[0]); nt.links.new(dist.outputs['Value'], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .85
    kit.ball('hole', (-2.75, .72, -1.72), .52, glow, None, (.95, .30, 1.0))
    kit.ball('rim', (-2.75, .86, -1.70), .66, kit.material('soilrim', (.030, .022, .015), .95, spec=.05), None, (1, .30, 1.05))
    warm = kit.lamp('hearth', 'POINT', 60, (1, .42, .12), (-2.6, .05, -1.65), (0, 0, 0), .25)
    kit.lamp('moon_rim', 'AREA', 3000, (1, .66, .36), (.5, 6.0, 4.0), (0, 0, -1.2), 1.8)
    kit.lamp('moon_left', 'AREA', 900, (1, .66, .36), (4.5, 3.5, 3.6), (.6, 0, -1.2), 1.6)
    kit.lamp('teal_fill', 'AREA', 420, (.45, .72, .80), (-3.0, -7.0, 3.4), (0, 0, -1.2), 5)
    kit.lamp('face_key', 'AREA', 110, (.95, .82, .70), (4.0, -4.5, 1.6), (.8, .5, -.6), 1.8)
    kit.world((.03, .09, .11), .42)
    kit.depth_fog(2.2, 8.5, (.016, .062, .072), .9)
    cam = kit.camera(44, 6.3)

    def apply(p):
        hero(p['hero'])
        for h, q in zip(row, p['row']):
            h(q)
        t, c = p['t'], p['cam']
        warm.data.energy = 60 * (1 + .10 * math.sin(t * 11) + .07 * math.sin(t * 17 + 1))
        kit.aim(cam, (-.55 + .25 * c, -8.0 + .35 * c, -.9), (-.45 + .15 * c, 0, -1.05), (.5, -.5, -1))

    return apply
