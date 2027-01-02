"""Wolf rig: root > head > jaw / ears / eyes, on a bust (neck that breathes in the wind) or a full walking body."""
import numpy as np
from mathutils import Matrix, Vector
from characters import fox, wolf, wolf_body
from characters.wolf import smooth
from . import gait
from .kit import *  # noqa: F403
from .hare_rig import Lid, gape, line, stride


def full_body(root, quality, look='wolf', profile=False):
    """Torso and four two-joint legs moved by rigs.gait; returns apply(p) reading p['walk'] (cycles) and p['cycle'] (their length)."""
    B = (fox.build_body if look == 'fox' else wolf_body.build)(quality)
    torso = add('ctl_torso', None, root); T = wolf_body.profile(B['torso']) if profile else B['torso']
    skin, fur = mesh('torso', T['v'], T['f'], SKIN, torso), strands('torso_fur', T, torso, .0050)
    if look == 'fox':
        neck = add('ctl_neck2', None, root); neck.location = fox.NECK
        mesh('neck2', B['neck']['v'], B['neck']['f'], SKIN, neck); strands('neck2_fur', B['neck'], neck, .0040)
    move = gait.Mover(gait.Leg(wolf_body.FRONT, (-.20, -.03), .12), gait.Leg(wolf_body.HIND, (-.20, -.03), .12, -.30), gait.Spine(1.9, 3.0, -.10, 5.1), wolf_body.GROUND, (2.3, -.2), .22)
    legs = {}
    for kind, L in (('front', wolf_body.FRONT), ('hind', wolf_body.HIND)):
        for side, s in enumerate((-1, 1)):
            hip = add('hip', None, root); knee = add('knee', None, hip); ankle = add('ankle', None, knee)
            hip.location, knee.location, ankle.location = L['at'] * [s, 1, 1], L['upper'], L['lower']
            for part, o in ((f'{kind}_upper', hip), (f'{kind}_lower', knee), (f'{kind}_foot', ankle)):
                mesh(part, B[part]['v'], B[part]['f'], SKIN, o); strands(part + '_fur', B[part], o, .0042)
            legs[kind, side] = (hip, knee, ankle)
    blade = lambda P: np.exp(-((P[:, 1] - 1.42) / .42) ** 2) * smooth(P[:, 2], -.45, .25)      # skin over the shoulder blades
    wag = lambda P: smooth(P[:, 1], 2.6, 5.0)
    parts = [(P, blade(r), wag(r), np.sign(r[:, 0]) * smooth(np.abs(r[:, 0]), .02, .20)) for P, r in ((T['v'], T['v']), (T['P'], T['P'][:, 0]))]

    def living(P, bl, wg, sd, w, k, tail=0.):
        """The shoulder over the loaded paw rises, the hips and the tail swing gently from side to side."""
        q = 2 * np.pi * w
        up = .055 * k * bl * sd * np.sin(q - .4); lat = .05 * k * wg * np.sin(q + .5) + .10 * k * wg ** 3 * np.sin(q - .6)
        ax = (slice(None),) + (None,) * (P.ndim - 2)
        Q = np.array(P, float); Q[..., 2] += up[ax]; Q[..., 0] += lat[ax]
        Q[..., 2] += (tail * (wg ** 3) * np.sin(q - 1.9))[ax]                       # the tail whips up and down behind the bounds
        return Q

    def apply(p):
        w = p['walk']; k = (1 - p.get('still', 0.)) * (1 - p.get('hold', 0.)) * (.4 if p.get('gait') == 'gallop' else 1.)
        tail = (.42 if p.get('gait') == 'gallop' else .05) * (1 - p.get('still', 0.)) * (1 - p.get('hold', 0.))
        torso.scale = (1 + .010 * p['breath'], 1, 1)
        body = [(skin, living(*parts[0], w, k, tail), False), (fur, living(wind(T['P'], p['wind'], .8), *parts[1][1:], w, k, tail), True)]
        pitch = stride(p, root, move, legs, body)
        h = p.get('hold', 0.)                                   # blend towards posed legs: p['legs'][kind] = ((hip, knee) left, right)
        if h:
            for (kind, side), joints in legs.items():
                for o, a in zip(joints, (*p['legs'][kind][side], p.get('paws', (0, 0))[kind == 'hind'])):
                    o.rotation_euler.x += h * (a - o.rotation_euler.x)
        if look == 'fox':                                       # the neck reaches from the shoulders into the back of the skull
            d = np.array([0, .30, -.24]) + np.array(p.get('head_at', (0, 0, 0))) - fox.NECK
            neck.rotation_euler = (np.arctan2(-d[1], d[2]), 0, np.arctan2(-d[0], -d[1])); neck.scale = (1, 1, np.linalg.norm(d))
        return pitch

    return apply


def make(quality=1., full=False, look='wolf', profile=False):
    """profile: the lean wolf seen from the side: level back, short throat fur, tall ears, small nose."""
    vixen = look == 'fox'
    W = (fox if vixen else wolf).build(quality)
    shape = wolf_body.blunt if full and not vixen else np.array
    if full and not vixen:
        scars = wolf.scar_mesh(W['head']['v'])
        for part in ('head', 'jaw'):
            W[part]['v'], W[part]['P'] = shape(W[part]['v']), shape(W[part]['P']).astype('f')
        P = W['head']['P']; r = P[:, :1]                         # cheeks and nape are shaggy, so the head grows out of the mane
        k = smooth(r[..., 1], -.12, .25) * smooth(.34 - r[..., 2], 0., .30) * smooth(r[..., 2], -.50, -.20)
        W['head']['P'] = (r + (P - r) * (1 + (-.45 if profile else .7) * k[..., None])).astype('f')
    else:
        scars = [] if vixen else wolf.scar_mesh(W['head']['v'])
    root = add('wolf_root', None)
    PIV = Vector((0, .42, -.18))
    head = add('ctl_head', None, root)
    jaw = add('ctl_jaw', None, head)
    neck = add('ctl_neck', None, root)


    def H(o): return under(o, PIV)
    def J(o): return under(o, wolf.HINGE)


    jaw.matrix_parent_inverse = Matrix.Translation(-PIV)
    skin = material('foxskin', (.15, .045, .014), .9, spec=.08) if vixen else SKIN
    skull = H(mesh('head', W['head']['v'], W['head']['f'], skin, head)); H(strands('head_fur', W['head'], head, .0029))
    for sv, sf in scars:
        H(mesh('scar', shape(sv) if full else sv, sf, SCAR, head))
    chin = J(mesh('jaw', W['jaw']['v'], W['jaw']['f'], skin, jaw)); J(strands('jaw_fur', W['jaw'], jaw, .0034))
    if vixen:
        line(skull, fox.cavity, MOUTH_IN); line(chin, fox.cavity, MOUTH_IN)
    if full:
        body = full_body(root, quality, look, profile)
    else:
        mesh('neck', W['neck']['v'], W['neck']['f'], SKIN, neck)
        neck_fur = strands('neck_fur', W['neck'], neck, .0041)
    ears = {}
    for s, k in ((-1, 'ear_l'), (1, 'ear_r')):
        e = add(k, None, head)
        mesh(k, W['ear']['v'], W['ear']['f'], skin, e); strands(k + '_fur', W['ear'], e, .0036)
        ears[k] = (e, s)
    for b, t, r, part in (fox if vixen else wolf).teeth():
        b, t = (tuple(shape(q)) for q in (b, t))
        if full and not vixen and b[1] > -1.0:                  # cheek teeth sit low in the gum; the canines stand out
            t = tuple(np.array(b) + (np.array(t) - b) * .62); r *= 1.12
        (H if part == 'head' else J)(spike(b, t, r, TOOTH, head if part == 'head' else jaw))
    nose = lambda q: tuple(shape(np.array(q, float))) if full or vixen else q
    H(ball('nose', fox.NOSE_AT if vixen else nose((0, -1.165, -.150) if profile else (0, -1.205, -.095)), .1, NOSE, head, (.50, .50, .42) if vixen else (.7, .60, .55) if profile else (1.05 if full else .90, .62, .80 if full else .66)))
    for s in (-1, 1):
        if vixen:
            H(ball('nostril', (s * .022, -1.168, -.136), .012, PUPIL, head, (1, .5, .75), 20)); continue
        H(ball('nostril', nose((s * .043, -1.240 if full else -1.256, -.108)), .023, PUPIL, head, (1, .5, .75), 20))
    G = .74 if full else 1                         # gums and tongue follow the shorter muzzle
    H(ball('palate', nose((0, -.66, -.24)), .1, GUM, head, (.85, 4.4 * G, .28))) if not vixen else H(ball('palate', (0, -.74, fox.lips(-.8) + .012), .1, GUM, head, (.62, 3.3, .20)))
    J(ball('gum', nose((0, -.62, -.322)), .1, GUM, jaw, (.85, 4.1 * G, .32))) if not vixen else J(ball('gum', (0, -.72, fox.lips(-.8) - .018), .1, GUM, jaw, (.50, 3.1, .20)))
    tongue = J(ball('tongue', nose((0, -.60, -.290)), .1, TONGUE, jaw, (.62, 3.5 * G, .30))) if not vixen else J(ball('tongue', (0, -.70, fox.lips(-.8) - .010), .1, TONGUE, jaw, (.38, 2.9, .19)))
    eyes, lids = [], []
    for s in (-1, 1):
        c = fox.EYE * [s, 1, 1] if vixen else shape(wolf.EYE * [s, 1, 1])
        g = add('eye', None, head); g.matrix_parent_inverse = Matrix.Translation(-PIV); g.location = c
        if vixen:
            gz = add('gaze', None, g); eyes.append(gz)
            eyeball('eye', (0, 0, 0), fox.EYE_R, (s * .38, -1, 0), 1.0, .24, (.24, .50, .12), (.06, .20, .04), gz)
            d = np.array([s * .38 + .22, -1., .30]); ball('glint', d / np.linalg.norm(d) * fox.EYE_R, .0062, GLINT, g, seg=16)
            lids.append(Lid(fox.EYE_R * 1.06, s, (.17, .040, .010), g, int(3000 * min(quality, 1.)))); continue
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
            o = np.array([s * rng.uniform(.12, .15), rng.uniform(-1.08, -.92), rng.uniform(-.20, -.12)]) * ([.55, .97, 1.05] if vixen else 1.)
            d = np.array([s * 1, rng.uniform(-.1, .5), rng.uniform(-.5, .15)]) * rng.uniform(.22, .42)
            q = np.linspace(0, 1, K)[:, None]
            Pw.append(o + d * q + np.array([0, 0, -.1]) * q ** 2)
    Pw = np.array(Pw, 'f')
    if full and not vixen:
        Pw = Pw + (shape(Pw[:, :1]) - Pw[:, :1]).astype('f')
    wh = dict(P=Pw, base=np.full((len(Pw), 3), .10), tip=np.full((len(Pw), 3), .22))
    H(strands('whiskers', wh, head, .0014))

    def apply(p):
        if full:
            root.location, root.rotation_euler, root.scale = p['at'], (p.get('tilt', 0.), p.get('bank', 0.), p['turn']), (p['size'],) * 3
        else:
            root.location, root.rotation_euler = (0, p['y'], p['z']), (p.get('bow', 0.), p.get('tip', 0.), p.get('twist', 0.))
        head.location = PIV + Vector(p.get('head_at', (0, 0, 0)))
        head.rotation_euler = (-p['pitch'], p['roll'], p['yaw'])
        jaw.location = Vector(wolf.HINGE)
        jaw.rotation_euler = (gape(max(p['jaw'] + .075, 0), .17) if vixen else p['jaw'], 0, 0)       # the fox's mouth is modelled shut
        r, g = p.get('lips', (0., 0.))                           # rounded lips narrow the mouth and draw it in; the tongue tip lifts to the teeth
        jaw.scale = (1 - .13 * r, 1 - .05 * r, 1.)
        tongue.delta_rotation_euler.x, tongue.delta_location.z = -.16 * g, .030 * g
        neck.scale = (1 + .012 * p['breath'],) * 3
        for k, (e, s) in ears.items():
            tw, back = p[k]
            M, o = wolf.ear_matrix(s, tw, back * (.55 if full and not vixen else 1))
            e.matrix_parent_inverse = Matrix.Translation(-PIV)
            if vixen:
                o = np.array(o) * [.66, 1.5, .70]                # set into the smaller skull
            e.matrix_basis = Matrix.Translation(o) @ Matrix(M).to_4x4() @ Matrix.Scale(1.34 if profile else 1.08 if full and not vixen else .86, 4)
        for g, s in zip(eyes, (-1, 1)):                          # 'cross' turns both pupils in towards what is in front of the muzzle
            g.rotation_euler = (-p['gaze_z'] * .6, 0, p['gaze_x'] - s * p.get('cross', 0.))
        if vixen:
            for l in lids:
                l.set(.98, .56 * (1 - p['lid']), .34)
        for l, s, up in () if vixen else lids:
            op = .40 * (1 - p['lid'])   # half-opening angle
            # rotate lid halves away from the slit, slanted down towards the nose
            l.rotation_mode = 'XYZ'
            l.rotation_euler = (-(op if up > 0 else -op * 1.75), s * (-.30 if up > 0 else -.20), 0)
        if full:                                                # the head stays level while the trunk rocks under it
            head.rotation_euler.x -= .85 * body(p)
        else:
            move_strands(neck_fur, wind(W['neck']['P'], p['wind']))

    return apply
