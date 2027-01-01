"""Shot 23, 4 s: shadow play. The hare walks past a moonlit rock face; the shadow he throws is the wolf's."""
import math
import numpy as np
from rigs.gait import hops
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 4.0
BACKDROP = dict(seed=41, moon=(.5, -.8), moon_r=.1)
MOUTH = [0] * 999
GROUND = -2.45


def pose(t):
    stop = ease(t, 2.5, 3.3)
    g = hops(min(t / 1.4, 2.))                                     # two hops, then he crouches
    x = -.95 + .726 * g
    wx = 1.40 - .80 * (2.9 - min(t, 2.9))                    # the shadow gains on him
    hare = dict(at=(x, -.9, GROUND + 1.08 * .66), turn=math.pi / 2 - .05, size=.66, lean=0, gait='hop', walk=g, cycle=1.1, yaw=0, pitch=-.08 - .30 * stop, roll=0, jaw=0, look_x=0, look_z=-.1,
                open=.7 - blink(t, 1.2) * .6 - .3 * stop, frown=.40, ears=[(.30 + .4 * stop, .14), (.34 + .4 * stop, .15)], wind=None)
    wolf = dict(at=(wx, -4.0, .55), turn=math.pi / 2, size=1., gait='walk', walk=(wx - 1.40) / 1.95 + 3.63, cycle=1.95, settle=stop, breath=0, head_at=(0, .02 - .10 * stop, -.16 - .26 * stop), yaw=-.42, pitch=-.10 - .12 * stop, roll=0, jaw=.07 + .20 * stop, lid=.2, gaze_x=0, gaze_z=0,
                ear_l=(0, -.60 - .35 * stop), ear_r=(0, .28 - .45 * stop), wind=t)
    return dict(hare=hare, wolf=wolf, cam=ease(t, -.2, 4.2))


def stage(quality):
    from environments import ground
    from rigs import hare_rig, kit, wolf_rig
    before = set(kit.bpy.data.objects)
    wolf = wolf_rig.make(quality * .5, full=True, profile=True)
    for o in set(kit.bpy.data.objects) - before:            # only his shadow is in the picture
        o.visible_camera = o.visible_diffuse = o.visible_glossy = o.visible_transmission = False
    before = set(kit.bpy.data.objects)
    hare = hare_rig.make('hero', 'young', quality * .8, 21, 1.8, full=True)
    own = [o for o in set(kit.bpy.data.objects) - before if o.data]
    for o in own:
        o.visible_shadow = False
    before = set(kit.bpy.data.objects)
    ground.make(GROUND, -7, 7, [(-4.5, -1.5, 9000, .30, .008), (-1.5, 1.9, 8000, .20, .008)])
    meadow = [o for o in set(kit.bpy.data.objects) - before if o.data]
    # the rock face: a lit slab with shallow relief
    from environments.cliff import facets
    from scipy.ndimage import gaussian_filter
    rng = np.random.default_rng(4)
    X, Z = np.meshgrid(np.linspace(-8, 8, 420), np.linspace(-3, 6, 240))
    p = np.stack([X.ravel(), 0 * X.ravel(), Z.ravel()], 1)
    d = gaussian_filter((.07 * facets(p, 1.6, rng, .8) + .022 * facets(p, .5, rng, .8) + .008 * facets(p, .15, rng, .8)).reshape(X.shape), .8)
    v = np.stack([X, 2.2 - np.clip(d, -.2, .2), Z], -1).reshape(-1, 3); n = X.shape[1]
    i, j = np.meshgrid(np.arange(X.shape[0] - 1), np.arange(n - 1), indexing='ij')
    f = np.stack([i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j], -1).reshape(-1, 4)
    wall = kit.mesh('wall', v, f, kit.material('wall', (.42, .30, .17), .92, spec=.08), None)
    s = kit.lamp('moon', 'SPOT', 9000, (1, .78, .50), (0, -17., .4), (.15, 2, -.35), .10)
    s.data.spot_size, s.data.spot_blend = .50, .16
    kit.light_only(s, [wall], 'lit_by_moon')
    kit.light_only(kit.lamp('hare_rim', 'AREA', 70, (1, .70, .40), (1.6, 1.4, .6), (0, -.9, -1.9), .8), own, 'lit_by_rim')
    kit.light_only(kit.lamp('hare_key', 'AREA', 110, (1, .76, .52), (2.4, -4.6, -.4), (0, -.9, -1.9), .8), own, 'lit_by_key')
    kit.light_only(kit.lamp('teal_fill', 'AREA', 420, (.45, .72, .80), (-3.0, -6.0, 2.4), (0, 0, -1.6), 4), meadow, 'lit_by_sky')
    kit.light_only(kit.lamp('bounce', 'AREA', 260, (1, .74, .44), (1.0, 2.0, .4), (.2, -1.5, -2.4), 3), meadow, 'lit_by_wall')
    kit.world((.03, .09, .11), .10)
    cam = kit.camera(46, 8)

    def apply(p):
        wolf(p['wolf']); hare(dict(p['hare'], floor=ground.height))
        c = p['cam']
        kit.aim(cam, (.1 + .2 * c, -9.2 + .7 * c, -.75), (.1 + .2 * c, 0, -.62), (0, -.8, -1.8))

    return apply
