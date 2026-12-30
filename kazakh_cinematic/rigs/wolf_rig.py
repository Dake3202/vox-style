"""Wolf bust rig: root > head > jaw / ears / eyes, plus a neck that breathes and catches the wind."""
import numpy as np
from mathutils import Matrix, Vector
from characters import wolf
from .kit import *  # noqa: F403


def make(quality=1.):
    W = wolf.build(quality)
    root = add('wolf_root', None)
    PIV = Vector((0, .42, -.18))
    head = add('ctl_head', None, root)
    jaw = add('ctl_jaw', None, head)
    neck = add('ctl_neck', None, root)


    def H(o): return under(o, PIV)
    def J(o): return under(o, wolf.HINGE)


    jaw.matrix_parent_inverse = Matrix.Translation(-PIV)
    H(mesh('head', W['head']['v'], W['head']['f'], SKIN, head)); H(strands('head_fur', W['head'], head, .0029))
    for sv, sf in wolf.scar_mesh(W['head']['v']):
        H(mesh('scar', sv, sf, SCAR, head))
    J(mesh('jaw', W['jaw']['v'], W['jaw']['f'], SKIN, jaw)); J(strands('jaw_fur', W['jaw'], jaw, .0034))
    mesh('neck', W['neck']['v'], W['neck']['f'], SKIN, neck)
    neck_fur = strands('neck_fur', W['neck'], neck, .0041)
    ears = {}
    for s, k in ((-1, 'ear_l'), (1, 'ear_r')):
        e = add(k, None, head)
        mesh(k, W['ear']['v'], W['ear']['f'], SKIN, e); strands(k + '_fur', W['ear'], e, .0036)
        ears[k] = (e, s)
    for b, t, r, part in wolf.teeth():
        (H if part == 'head' else J)(spike(b, t, r, TOOTH, head if part == 'head' else jaw))
    H(ball('nose', (0, -1.205, -.095), .1, NOSE, head, (.90, .62, .66)))
    for s in (-1, 1):
        H(ball('nostril', (s * .043, -1.256, -.108), .023, PUPIL, head, (1, .5, .75), 20))
    H(ball('palate', (0, -.66, -.24), .1, GUM, head, (.85, 4.4, .28)))
    J(ball('gum', (0, -.62, -.322), .1, GUM, jaw, (.85, 4.1, .32)))
    J(ball('tongue', (0, -.60, -.290), .1, TONGUE, jaw, (.62, 3.5, .30)))
    eyes, lids = [], []
    for s in (-1, 1):
        c = wolf.EYE * [s, 1, 1]
        g = add('eye', None, head); g.matrix_parent_inverse = Matrix.Translation(-PIV); g.location = c
        eyeball('eye', (0, 0, 0), wolf.EYE_R, (0, -1, 0), .86, .27, (1.0, .60, .10), (.80, .34, .035), g)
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
        root.location = (0, p['y'], p['z'])
        head.location = PIV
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
        move_strands(neck_fur, wind(W['neck']['P'], p['wind']))

    return apply
