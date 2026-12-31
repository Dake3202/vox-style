"""Wolf rig: root > head > jaw / ears / eyes, on a bust (neck that breathes in the wind) or a full walking body."""
import numpy as np
from mathutils import Matrix, Vector
from characters import fox, wolf, wolf_body
from .kit import *  # noqa: F403


def full_body(root, quality, look='wolf'):
    """Torso and four two-joint legs; returns apply(p) reading p['walk'] (cycles) and p['stride'] (radians)."""
    B = (fox.build_body if look == 'fox' else wolf_body.build)(quality)
    torso = add('ctl_torso', None, root)
    mesh('torso', B['torso']['v'], B['torso']['f'], SKIN, torso)
    fur = strands('torso_fur', B['torso'], torso, .0050)
    legs = []
    for kind, L, off in (('front', wolf_body.FRONT, 0.), ('hind', wolf_body.HIND, .25)):
        for s in (-1, 1):
            hip = add('hip', None, root); knee = add('knee', None, hip)
            hip.location, knee.location = L['at'] * [s, 1, 1], L['upper']
            for part, o in ((f'{kind}_upper', hip), (f'{kind}_foot', knee)):
                mesh(part, B[part]['v'], B[part]['f'], SKIN, o); strands(part + '_fur', B[part], o, .0042)
            legs.append((hip, knee, off + (.5 if s > 0 else 0), kind))

    def apply(p):
        w, a, g = p['walk'], p['stride'], p.get('gallop', 0.)
        torso.location = (0, 0, .025 * np.cos(4 * np.pi * w) * a / .4)
        torso.rotation_euler = (.012 * np.sin(4 * np.pi * w) + .09 * g * np.sin(2 * np.pi * w), .030 * np.sin(2 * np.pi * w) * a / .4, 0)
        torso.scale = (1 + .010 * p['breath'], 1, 1)
        for hip, knee, off, kind in legs:
            if g:                                               # bounding gait: pairs work together
                off = off * (1 - g) + g * ((0. if kind == 'front' else .48) + (.09 if off % .5 else 0))
            u = (w + off) % 1                                   # 0-.62 stance: foot travels back; rest swings forward
            if u < .62:
                sw, lift = 1 - 2 * u / .62, 0.
            else:
                k = (u - .62) / .38
                sw, lift = -np.cos(np.pi * k), np.sin(np.pi * k)
            hip.rotation_euler = (-a * sw - (.18 * lift if kind == 'front' else -.10 * lift), 0, 0)
            knee.rotation_euler = ((1.05 if kind == 'front' else -.75) * lift * a / .4 + .30 * a * sw, 0, 0)
            k = p.get('hold', 0.)                               # blend towards posed legs: p['legs'][kind] = ((hip, knee) left, right)
            if k:
                hp, kn = p['legs'][kind][hip.location.x > 0]
                hip.rotation_euler.x += k * (hp - hip.rotation_euler.x); knee.rotation_euler.x += k * (kn - knee.rotation_euler.x)
        move_strands(fur, wind(B['torso']['P'], p['wind'], .8))

    return apply


def make(quality=1., full=False, look='wolf'):
    vixen = look == 'fox'
    W = (fox if vixen else wolf).build(quality)
    shape = fox.slim if vixen else np.array
    root = add('wolf_root', None)
    PIV = Vector((0, .42, -.18))
    head = add('ctl_head', None, root)
    jaw = add('ctl_jaw', None, head)
    neck = add('ctl_neck', None, root)


    def H(o): return under(o, PIV)
    def J(o): return under(o, wolf.HINGE)


    jaw.matrix_parent_inverse = Matrix.Translation(-PIV)
    skin = material('foxskin', (.16, .085, .050), .9, spec=.08) if vixen else SKIN
    H(mesh('head', W['head']['v'], W['head']['f'], skin, head)); H(strands('head_fur', W['head'], head, .0029))
    for sv, sf in [] if vixen else wolf.scar_mesh(W['head']['v']):
        H(mesh('scar', sv, sf, SCAR, head))
    J(mesh('jaw', W['jaw']['v'], W['jaw']['f'], skin, jaw)); J(strands('jaw_fur', W['jaw'], jaw, .0034))
    if full:
        body = full_body(root, quality, look)
    else:
        mesh('neck', W['neck']['v'], W['neck']['f'], SKIN, neck)
        neck_fur = strands('neck_fur', W['neck'], neck, .0041)
    ears = {}
    for s, k in ((-1, 'ear_l'), (1, 'ear_r')):
        e = add(k, None, head)
        mesh(k, W['ear']['v'], W['ear']['f'], SKIN, e); strands(k + '_fur', W['ear'], e, .0036)
        ears[k] = (e, s)
    for b, t, r, part in wolf.teeth():
        b, t = (tuple(shape(q)) for q in (b, t)); r *= .62 if vixen else 1
        if vixen:
            t = tuple(np.array(b) + (np.array(t) - b) * .66)
        (H if part == 'head' else J)(spike(b, t, r, TOOTH, head if part == 'head' else jaw))
    H(ball('nose', (0, -1.205, -.095), .1, NOSE, head, (.66 if vixen else .90, .62, .60 if vixen else .66)))
    for s in (-1, 1):
        H(ball('nostril', (s * .043, -1.256, -.108), .023, PUPIL, head, (1, .5, .75), 20))
    H(ball('palate', (0, -.66, -.24), .1, GUM, head, (.60 if vixen else .85, 4.4, .28)))
    J(ball('gum', (0, -.62, -.322), .1, GUM, jaw, (.60 if vixen else .85, 4.1, .32)))
    J(ball('tongue', (0, -.60, -.290), .1, TONGUE, jaw, (.44 if vixen else .62, 3.5, .30)))
    eyes, lids = [], []
    for s in (-1, 1):
        c = shape(wolf.EYE * [s, 1, 1])
        g = add('eye', None, head); g.matrix_parent_inverse = Matrix.Translation(-PIV); g.location = c
        eyeball('eye', (0, 0, 0), wolf.EYE_R, (0, -1, 0), .86, .27, *(((.42, .95, .20), (.12, .50, .07)) if vixen else ((1.0, .60, .10), (.80, .34, .035))), g)
        eyes.append(g)
        for up in (1, -1):
            l = add('lid', None, head); l.matrix_parent_inverse = Matrix.Translation(-PIV); l.location = c
            b = ball('lid_geo', (0, 0, 0), wolf.EYE_R * 1.10, SKIN, l)
            d = b.data
            keep = [p for p in d.polygons if up * p.center.z > -.002]
            vs = np.array([v.co for v in d.vertices]); fs = np.array([list(p.vertices) for p in keep])
            nd = bpy.data.meshes.new('lid'); nd.from_pydata(vs.tolist(), [], fs.tolist()); nd.shade_smooth(); nd.materials.append(SKIN)
            b.data = nd
            lids.append((l, s, up))
    # whiskers
    rng = np.random.default_rng(5)
    Pw = []
    for s in (-1, 1):
        for i in range(8):
            o = np.array([s * rng.uniform(.12, .15), rng.uniform(-1.08, -.92), rng.uniform(-.20, -.12)])
            d = np.array([s * 1, rng.uniform(-.1, .5), rng.uniform(-.5, .15)]) * rng.uniform(.22, .42)
            q = np.linspace(0, 1, K)[:, None]
            Pw.append(o + d * q + np.array([0, 0, -.1]) * q ** 2)
    Pw = np.array(Pw, 'f')
    wh = dict(P=Pw, base=np.full((len(Pw), 3), .10), tip=np.full((len(Pw), 3), .22))
    H(strands('whiskers', wh, head, .0014))

    def apply(p):
        if full:
            root.location, root.rotation_euler, root.scale = p['at'], (p.get('tilt', 0.), 0, p['turn']), (p['size'],) * 3
        else:
            root.location = (0, p['y'], p['z'])
        head.location = PIV + Vector(p.get('head_at', (0, 0, 0)))
        head.rotation_euler = (-p['pitch'], p['roll'], p['yaw'])
        jaw.location = Vector(wolf.HINGE)
        jaw.rotation_euler = (p['jaw'], 0, 0)
        neck.scale = (1 + .012 * p['breath'],) * 3
        for k, (e, s) in ears.items():
            M, o = wolf.ear_matrix(s, *p[k])
            e.matrix_parent_inverse = Matrix.Translation(-PIV)
            e.matrix_basis = Matrix.Translation(o) @ Matrix(M).to_4x4() @ Matrix.Scale(.86, 4)
        for g in eyes:
            g.rotation_euler = (-p['gaze_z'] * .6, 0, p['gaze_x'])
        for l, s, up in lids:
            op = .40 * (1 - p['lid'])   # half-opening angle
            # rotate lid halves away from the slit, slanted down towards the nose
            l.rotation_mode = 'XYZ'
            l.rotation_euler = (-(op if up > 0 else -op * 1.75), s * (-.30 if up > 0 else -.20), 0)
        if full:
            body(p)
        else:
            move_strands(neck_fur, wind(W['neck']['P'], p['wind']))

    return apply
