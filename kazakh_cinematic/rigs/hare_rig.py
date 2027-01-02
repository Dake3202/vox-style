"""Hero hare rig: root > head > jaw / ears / eyes / lids. Built from characters.hare_hero."""
import math
import numpy as np
from mathutils import Euler, Matrix, Vector
from characters import hare_body, hare_hero as H
from . import gait
from .kit import *  # noqa: F403
from .kit import K, LID, HNOSE, PUPIL, TONGUE, TOOTH, GUM, GLINT, MOUTH_IN, RSKIN, TEAR

PIV = Vector((0, .07, -.10))


class Lid:
    """Almond eyelid whose opening can be animated: blink, fear (wide) or frown (tilt)."""

    RINGS, SECTORS = 22, 120

    def __init__(self, r, side, color, parent, hairs=0, thick=1.):
        f = np.array([side * .50, -1., .02]); f /= np.linalg.norm(f)
        e1 = np.cross(f, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, f)
        n, m = self.RINGS, self.SECTORS                    # a ring grid around the gaze: its first ring is the lid edge
        self.q, self.th = (x.ravel() for x in np.meshgrid(np.linspace(0, 1, n) ** 1.7, np.linspace(0, 2 * np.pi, m, endpoint=False), indexing='ij'))
        self.f, self.r, self.side, self.color = f, r, side, np.array(color)
        self.e1, self.e2 = e1, e2
        self.s = np.cos(self.th)[:, None] * e1 + np.sin(self.th)[:, None] * e2
        faces = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(n - 1) for j in range(m)]
        self.o = mesh('lid', (self.s * r), np.array(faces), LID, parent)
        self.o.data.attributes.new('col', 'FLOAT_COLOR', 'POINT')
        self.hair = None
        if hairs:                                          # short fur lying away from the slit; it rides on the lid
            g = np.random.default_rng(3); k = self.color[None] * g.uniform(.75, 1.25, (hairs, 1))
            self.hq, self.hth = g.uniform(.05, .80, hairs) ** .8, g.uniform(0, 2 * np.pi, hairs)
            self.hl, self.hs = g.uniform(.6, 1.1, hairs), np.cos(self.hth)[:, None] * e1 + np.sin(self.hth)[:, None] * e2
            self.hair = strands('lid_fur', dict(P=np.zeros((hairs, K, 3), 'f') + np.linspace(0, .01, K)[None, :, None].astype('f'), base=k * 1.1, tip=k * 2.1), parent, .0012 * thick)

    def _droop(self, w, shut, wide):
        """Shutting lids meet low, along a downward arc, instead of on a straight line through the middle."""
        x, y = w @ self.e1, w @ self.e2; r = np.linalg.norm(w, axis=-1)
        w = w - (shut * .30 * r * np.clip(1 - (x / (r * np.sin(wide))) ** 2, 0, 1) * np.exp(-(y / (.55 * r)) ** 2))[..., None] * self.e2
        return w * (r / np.linalg.norm(w, axis=-1))[..., None]

    def set(self, wide, high, tilt):
        shut = 1 - min(max(high, 0) / .22, 1)                      # narrowed eyes are left as posed; only a blink droops
        th = self.th + self.side * tilt
        lim = 1 / np.sqrt((np.cos(th) / wide) ** 2 + (np.sin(th) / max(high, .006)) ** 2)
        a = lim + (2.5 - lim) * self.q
        w = (np.cos(a)[:, None] * self.f + np.sin(a)[:, None] * self.s) * self.r
        w = self._droop(w, shut, wide)
        self.o.data.vertices.foreach_set('co', w.astype('f').ravel())
        near = max(.42, .12 + .88 * min(max(high, 0) / .35, 1))     # a closed lid keeps a narrower lash line
        k = np.clip((a - lim) / (np.where(np.sin(self.th) > 0, .30, .16) * near), 0, 1)[:, None] ** 2
        x, y = np.sin(a) * np.cos(th) / np.sin(wide), np.sin(a) * np.sin(th)        # the lash line stays drawn from corner to corner
        seam = np.where(np.abs(x) < 1, np.clip((np.abs(y) - .030) / .055, 0, 1), 1)[:, None]
        k = k * (1 - shut ** 2 * (1 - seam))
        c = np.concatenate([np.array([.006, .004, .003]) * (1 - k) + self.color * k, np.ones((len(w), 1))], 1)
        self.o.data.attributes['col'].data.foreach_set('color', c.astype('f').ravel())
        self.o.data.update()
        if self.hair:
            t = self.hth + self.side * tilt
            m = 1 / np.sqrt((np.cos(t) / wide) ** 2 + (np.sin(t) / max(high, .006)) ** 2)
            s = np.linspace(0, 1, K)[None]
            a = (m + (2.5 - m) * self.hq)[:, None] + .20 * self.hl[:, None] * s
            away = (shut * .10 * np.sign(np.sin(t)) * np.exp(-(np.sin(a[:, 0]) * np.sin(t) / .25) ** 2))[:, None, None] * self.e2 * self.r
            out = self.r * (1 + .055 * self.hl[:, None] * s * (1 - .35 * s))
            move_strands(self.hair, self._droop((np.cos(a)[..., None] * self.f + np.sin(a)[..., None] * self.hs[:, None]) * out[..., None] + away, shut, wide))


def on_face(p):
    """Nearest points on the skull or the closed lid (right half), with their normals."""
    def d(q):
        return np.minimum(H.skull_fn(q), np.linalg.norm(q - H.EYE, axis=1) - H.EYE_R * 1.07)
    q = np.array(p, float)
    for _ in range(6):
        n = np.stack([d(q + e) - d(q - e) for e in np.eye(3) * .002], 1); n /= np.linalg.norm(n, axis=1, keepdims=True)
        q -= n * d(q)[:, None]
    return q, n


_built = {}


def gape(jaw, most=.25):
    """Hares barely part their lips: wide mouths ease towards `most` radians."""
    return jaw if jaw < 0 else most * math.tanh(jaw / most)


def line(o, inside, mat):
    """Give the faces whose vertices all lie in the mouth cavity their own wet, dark material."""
    o.data.materials.append(mat); v = np.array([x.co for x in o.data.vertices]); k = inside(v)
    f = np.array([list(p.vertices) for p in o.data.polygons])
    o.data.polygons.foreach_set('material_index', k[f].all(1).astype('i')); o.data.update()


def bend(parts, spine):
    """Lay the torso skin and every hair along the bent spine."""
    for o, P, hair in parts:
        ref = P[:, :1, 1] + 0 * P[..., 1] if hair else P[:, 1]
        y, z = spine(P[..., 1], P[..., 2], ref); Q = np.stack([P[..., 0], y, z], -1)
        if hair:
            move_strands(o, Q)
        else:
            o.data.vertices.foreach_set('co', Q.astype('f').ravel()); o.data.update()


def runner(root, look, quality, thick):
    """Body on four legs, moved by rigs.gait: apply(p) reads p['gait'], p['walk'] (cycles), p['cycle'] (length), p['still']."""
    R = hare_body.build(look, quality)
    torso = add('torso', None, root); T = R['torso']
    skin = [(mesh('torso', T['v'], T['f'], RSKIN, torso), T['v'], False), (strands('torso_fur', T, torso, .0022 * thick), T['P'], True)]
    move = gait.Mover(gait.Leg(hare_body.FRONT, (-.05, 0), .05), gait.Leg(hare_body.HIND, (-.15, 0), .04, .10), gait.Spine(.45, .98, -.15, 1.6), hare_body.GROUND, (.73, -.2), .25)
    legs = {}
    for kind, L in (('front', hare_body.FRONT), ('hind', hare_body.HIND)):
        for side, s in enumerate((-1, 1)):
            hip = add('hip', None, root); knee = add('knee', None, hip); ankle = add('ankle', None, knee)
            hip.location, knee.location, ankle.location = L['at'] * [s, 1, 1], L['upper'], L['lower']
            for part, o in ((f'{kind}_upper', hip), (f'{kind}_lower', knee), (f'{kind}_foot', ankle)):
                mesh(part, R[part]['v'], R[part]['f'], RSKIN, o); strands(part + '_fur', R[part], o, .0020 * thick)
            legs[kind, side] = (hip, knee, ankle)

    def apply(p):
        return stride(p, root, move, legs, skin)

    return apply


def stride(p, root, move, legs, skin):
    """Shared by hares, wolves and foxes: shift the root, set the joints, bend the trunk. Returns the trunk's pitch."""
    turn, size, at = p['turn'], p['size'], Vector(p['at'])
    c, s = math.cos(turn), math.sin(turn)
    soil = p.get('floor')
    floor = (lambda x, y: float(soil(at.x + size * (x * c - y * s), at.y + size * (x * s + y * c))) / size) if soil else None
    shift, pitch, joints = move.frame(p.get('gait', 'walk'), p['walk'], p.get('cycle', 1.95), p.get('still', 0.), p.get('settle', 0.), p.get('crouch', 0.), floor)
    root.location = at + size * Vector((-shift[0] * s, shift[0] * c, shift[1]))
    root.rotation_euler.x += pitch
    for key, (hip, a) in joints.items():
        for o, r in zip(legs[key], a):
            o.rotation_euler = (r, 0, 0)
        legs[key][0].location.y, legs[key][0].location.z = hip
    bend(skin, move.spine)
    return pitch


def limp(skin, hair, E, twist, back, out):
    """Curl an ear along its length: the tip lags by `back` and `out` radians, the root stays; `twist` is the ear's own turn."""
    c, s = math.cos(-twist), math.sin(-twist)
    # a backward lean moves the tip along +Y, an outward one along +X, both seen from the head
    d = np.array([c * out - s * back, s * out + c * back]); a = np.hypot(*d); d = d / max(a, 1e-6)

    def curl(P):
        z = np.clip(P[..., 2], 0, None); L = .72; th = a * (z / L) ** 1.5; r = P[..., :2] @ d      # angle grows towards the tip
        side, up = z * (.4 * th - .03 * th ** 3), z * (1 - .25 * th * th)
        Q = np.array(P, float); Q[..., :2] += (side + r * (np.cos(th) - 1))[..., None] * d
        Q[..., 2] = np.where(P[..., 2] > 0, up - r * np.sin(th), P[..., 2])
        return Q

    skin.data.vertices.foreach_set('co', curl(E['v']).astype('f').ravel()); skin.data.update(); move_strands(hair, curl(E['P']))


def raised(root, look, quality, thick):
    """Two forearms on an upright hare; apply(((lift, bend) left, right)): lift 0 hangs, pi points straight up."""
    key = ('arms', look, quality)
    R = _built[key] = _built.get(key) or hare_body.build(look, quality)
    arms = []
    for s in (-1, 1):
        a = add('arm', None, root); a.location, a.scale = (s * .15, .02, -.50), (1.60, 1.60, 1.12)
        e = add('elbow', None, a); e.location = hare_body.FRONT['upper']
        h = add('wrist', None, e); h.location = hare_body.FRONT['lower']
        for part, o in (('front_upper', a), ('front_lower', e), ('front_foot', h)):
            mesh(part, R[part]['v'], R[part]['f'], RSKIN, o); strands(part + '_fur', R[part], o, .0020 * thick)
        arms.append((a, e, s))

    def apply(pose):
        for (a, e, s), (lift, bend) in zip(arms, pose):
            a.rotation_euler, e.rotation_euler = (0, -s * lift, 0), (0, s * bend, 0)

    return apply


def make(name, look, quality=1., seed=21, thick=1., full=False, back=False, arms=False):
    """`thick` widens strands so distant, sparser hares keep full coats."""
    key = (look, quality, seed, back, arms)
    B = _built[key] = _built.get(key) or H.build(look, quality, seed, back, not arms)
    L = H.LOOKS[look]
    root = add(name, None); head = add(name + '_head', None, root); jaw = add(name + '_jaw', None, head)
    if full:
        body = runner(root, look, quality, thick)
    else:
        trunk = [mesh('body', B['body']['v'], B['body']['f'], RSKIN, root)]
        body_fur = strands('body_fur', B['body'], root, .0024 * thick)
        trunk.append(body_fur)
        if back:
            mesh('tail', B['tail']['v'], B['tail']['f'], RSKIN, root); strands('tail_fur', B['tail'], root, .0024 * thick)
    if arms:
        wave = raised(root, look, quality, thick)
    h = lambda o: under(o, PIV)
    j = lambda o: under(o, H.HINGE)
    skull = h(mesh('head', B['head']['v'], B['head']['f'], RSKIN, head)); line(skull, H.cavity, MOUTH_IN); head_fur = h(strands('head_fur', B['head'], head, .0017 * thick))
    jaw.matrix_parent_inverse = Matrix.Translation(-PIV)
    chin = j(mesh('jaw', B['jaw']['v'], B['jaw']['f'], RSKIN, jaw)); line(chin, H.cavity, MOUTH_IN); j(strands('jaw_fur', B['jaw'], jaw, .0016 * thick))
    nose = h(mesh('nose', B['nose']['v'], B['nose']['f'], HNOSE, head))
    h(ball('palate', (0, -.255, H.LIPS + .004), .05, GUM, head, (.95, 1.9, .16)))
    j(ball('gum', (0, -.245, H.LIPS - .006), .05, GUM, jaw, (.72, 1.7, .16)))
    j(ball('tongue', (0, -.240, H.LIPS - .001), .05, TONGUE, jaw, (.50, 1.55, .17)))
    for s in (-1, 1):
        h(ball('incisor', (s * .0095, -.341, H.LIPS - .004), .0095, TOOTH, head, (.95, .45, 1.45), 20))
        j(ball('incisor', (s * .0080, -.305, H.LIPS - .002), .0080, TOOTH, jaw, (.95, .45, 1.2), 20))
    rng = np.random.default_rng(seed)
    q = np.linspace(0, 1, K)[:, None]
    wh = np.array([np.array([s * rng.uniform(.045, .062), rng.uniform(-.345, -.305), rng.uniform(-.085, -.055)])
                   + np.array([s, rng.uniform(-.25, .35), rng.uniform(-.35, .22)]) * rng.uniform(.18, .34) * q + np.array([0, 0, -.06]) * q ** 2
                   for s in (-1, 1) for _ in range(9)], 'f')
    h(strands('whiskers', dict(P=wh, base=np.full((18, 3), .10), tip=np.full((18, 3), .42)), head, .0009))
    eyes, lids, ears, glints = [], [], [], []
    for s in (-1, 1):
        g = add('eye', None, head); g.matrix_parent_inverse = Matrix.Translation(-PIV); g.location = H.EYE * [s, 1, 1]
        gaze = add('gaze', None, g)
        eyeball('eye', (0, 0, 0), H.EYE_R, (s * .42, -1, 0), .92, .46, *L['iris'], gaze)
        d = np.array([s * .42 + .22, -1., .36]); glints.append(ball('glint', d / np.linalg.norm(d) * H.EYE_R, .0052, GLINT, g, seg=16))
        lids.append(Lid(H.EYE_R * 1.065, s, L['lid'], g, int(4200 * min(quality, 1.2)), thick)); eyes.append(gaze)
        e = add('ear', None, head); e.matrix_parent_inverse = Matrix.Translation(-PIV)
        ears.append((e, s, mesh('ear', B['ear']['v'], B['ear']['f'], RSKIN, e), strands('ear_fur', B['ear'], e, .0024 * thick)))

    brows = []
    for s in (-1, 1):
        k = np.sign(B['brow']['P'][:, 0, 0]) == s; P = B['brow']['P'][k].astype(float)
        brows.append((h(strands('brow_fur', dict(P=P.astype('f'), base=B['brow']['base'][k], tip=B['brow']['tip'][k]), head, .0016 * thick)), s, P))

    # tears run from the lower lid down the cheek; the path lies on the sculpted face
    z = np.linspace(.002, -.115, 24); x = np.interp(z, [-.115, -.03, .004], [.108, .122, .116])
    face = on_face(np.stack([x, np.full(24, -.20), z], 1))
    drops = []
    for s in (-1, 1):
        q = face[0] * [s, 1, 1]; n = face[1] * [s, 1, 1]
        for d in (0., .55):
            o = h(bead('tear', .0165, TEAR, head)); o.rotation_mode = 'QUATERNION'
            drops.append((o, ball('shine', (-.0035, .0040, .0085), .0023, GLINT, o, seg=12), q, n, d))
    root_, wet = B['head']['P'][:, 0], []                        # fur strands beside each track darken once a drop has passed
    for s in (-1, 1):
        d2 = np.linalg.norm(root_[:, None] - (face[0] * [s, 1, 1])[None], axis=2)
        i = np.where(d2.min(1) < .0125)[0]; wet.append((i, d2[i].argmin(1), 1 - (d2[i].min(1) / .0125) ** 2))
    dry = np.zeros(len(root_) * K * 4, 'f'); head_fur.data.attributes['col'].data.foreach_get('color', dry); dry = dry.reshape(-1, K, 4)

    def apply(p):
        root.location, root.rotation_euler, root.scale = p['at'], (p.get('lean', 0), p.get('tip', 0), p['turn']), (p['size'],) * 3
        head.location, head.scale = PIV, (1.24,) * 3
        head.rotation_euler = (-p['pitch'], p['roll'], p['yaw'])
        nose.delta_location.z = .0035 * p.get('sniff', 0)
        if not full:                                 # ribs widen with each breath
            for o in trunk:
                k_ = .011 * p.get('chest', 0); o.scale = (1 + k_, 1 + k_, 1)
        jaw.location, jaw.rotation_euler = Vector(H.HINGE), (gape(p['jaw']), 0, 0)
        for g in eyes:
            g.rotation_euler = (-p['look_z'], 0, p['look_x'])
        for g in glints:
            g.hide_render = p['open'] < .65          # the lid covers the catch-light during a blink
        run = 0.
        for o, shine, q, n, d in drops:              # p['tears']: 0 none, then each drop swells, breaks loose and runs
            k = p.get('tears', 0) - d
            o.hide_render = shine.hide_render = not 0 < k < 1.3
            u = np.clip((k - .35) / .95, 0, 1) ** 1.6 * 23; run = max(run, u)
            at, up = (np.array([np.interp(u, np.arange(24), w[:, i]) for i in range(3)]) for w in (q, n))
            g_ = min(max(k, 0) / .35, 1)
            o.location = at + up * .010 * g_
            o.rotation_quaternion = Vector(up).to_track_quat('Z', 'Y')
            o.scale = (g_ * .62, g_ * (.80 + .45 * min(max(k - .35, 0) * 3, 1)), g_ * .9)
        if run > 0:
            c = dry.copy()
            for i, along, w in wet:
                c[i, :, :3] *= (1 - .50 * w * np.clip(run - along, 0, 1))[:, None, None]
            head_fur.data.attributes['col'].data.foreach_set('color', c.ravel())
        f_ = max(min(p['frown'], .55), -.45)         # frown > 0 lowers the inner ends, < 0 lifts them in sorrow
        for o, s, P in brows:
            c = H.BROW * [s, 1, 1]; R = np.array(Euler((0, -s * .9 * f_, 0)).to_matrix())
            Q = (P - c) @ R.T + c + [0, 0, -.016 * max(f_, 0) + .010 * max(p['open'] - .9, 0)]
            r0 = Q[:, 0] * [s, 1, 1]; r1, n = on_face(r0)         # slide the strokes over the forehead: they never leave the skin
            off = (Q - Q[:, :1]) * [s, 1, 1]                      # and lie flat along it
            off -= .9 * np.einsum('ijk,ik->ij', off, n)[..., None] * n[:, None]
            move_strands(o, ((r1 + n * .005)[:, None] + off) * [s, 1, 1])
        for l in lids:
            l.set(.98, p['open'] * .56, p['frown'])
        for (e, s, skin_, hair_), (back, out), (b_, o_) in zip(ears, p['ears'], p.get('whip', ((0, 0), (0, 0)))):
            limp(skin_, hair_, B['ear'], math.pi + s * .30, b_, s * o_)
            lean = Euler((-back, s * out, 0)).to_matrix().to_4x4()
            e.matrix_basis = Matrix.Translation((s * .075, .050, .185)) @ lean @ Matrix.Rotation(math.pi + s * .30, 4, 'Z') @ Matrix.Scale(.80, 4)
        if arms:
            wave(p['arms'])
        if full:                                     # the head stays level while the trunk rocks under it
            head.rotation_euler.x -= .85 * body(p)
        elif p['wind'] is not None:
            move_strands(body_fur, wind(B['body']['P'], p['wind'], .35))

    return apply
