"""Shot 16, 3 s: in the sunrise a leveret looks up at the hero, who bows to him."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.0
HAZE = ('#B5794E', '#E0B080')
BACKDROP = dict(seed=78, moon=(.60, .36), moon_r=.17, dawn=True)
MOUTH = [0] * 999
GROUND = -1.42


def pose(t):
    bow = ease(t, .3, 1.4)
    hero = dict(at=(-.46, .05, .004 * math.sin(3 * t)), turn=.62, size=1., lean=.05 + .10 * bow, yaw=.30, pitch=-.10 - .30 * bow, roll=.05 * bow, jaw=0, look_x=.10, look_z=-.28 * bow,
                open=.86 - .16 * bow - blink(t, 1.75) * .8, frown=-.10 * bow, ears=[(.20 + .22 * bow, .17), (.16 + .30 * bow, .20)], wind=t)
    k = ease(t, .7, 1.5)
    kid = dict(at=(.66, -.10, GROUND + 1.42 * .56 + .02 * max(math.sin(9 * t), 0) * k), turn=-.72, size=.56, lean=-.05, yaw=-.26, pitch=.26 + .10 * k, roll=-.05 - .06 * k, jaw=.10 * k, look_x=-.15, look_z=.25,
               open=.98 - blink(t, .55) * .9 - blink(t, 2.45) * .9, frown=-.18, ears=[(.05 + .10 * math.sin(5 * t) * k, .24), (.10 - .10 * math.sin(5 * t) * k, .26)], wind=t + 1)
    return dict(hero=hero, kid=kid, cam=ease(t, -.2, 3.2))


def stage(quality):
    from environments import ground
    from rigs import hare_rig, kit
    hero = hare_rig.make('hero', 'young', quality, 21)
    kid = hare_rig.make('kid', 'young', quality * .7, 21, 1.3)
    ground.make(GROUND, -5, 5, [(-1.8, 1.2, 9000, .20, .006), (1.2, 6.5, 9000, .34, .009)])
    kit.lamp('sun', 'SUN', 4.2, (1, .62, .30), (1.2, 8, 2.8), (0, 0, -.4), .05)
    kit.lamp('sun_wrap', 'AREA', 300, (1, .66, .36), (-2.8, 2.6, 1.8), (0, 0, -.3), 1.4)
    kit.lamp('sky_fill', 'AREA', 130, (.80, .82, .88), (-1.6, -4.0, 2.2), (0, 0, -.3), 3)
    kit.lamp('face_key', 'AREA', 36, (1, .80, .60), (1.6, -3.0, .9), (0, 0, -.2), 1.0)
    kit.world((.34, .24, .17), .45)
    kit.depth_fog(1.5, 7.5, (.42, .22, .10), .9)
    cam = kit.camera(58, 2.8)

    def apply(p):
        hero(p['hero']); kid(p['kid'])
        c = p['cam']
        kit.aim(cam, (.06, -5.0 + .4 * c, -.16), (.06, 0, -.30), (.1, -.25, -.2))

    return apply
