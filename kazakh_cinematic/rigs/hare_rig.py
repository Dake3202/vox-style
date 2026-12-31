"""Hero hare rig: root > head > jaw / ears / eyes / lids. Built from characters.hare_hero."""
import math
import numpy as np
from mathutils import Euler, Matrix, Vector
from characters import hare_hero as H
from .kit import *  # noqa: F403
from .kit import K, LID, HNOSE, PUPIL, TONGUE, TOOTH, GUM, GLINT, RSKIN

PIV = Vector((0, .07, -.10))


class Lid:
    """Almond eyelid whose opening can be animated: blink, fear (wide) or frown (tilt)."""

    def __init__(self, r, side, color, parent):
        self.o = ball('lid', (0, 0, 0), r, LID, parent, seg=110)
        v = np.array([x.co for x in self.o.data.vertices]); u = v / np.linalg.norm(v, axis=1, keepdims=True)
        f = np.array([side * .50, -1., .02]); f /= np.linalg.norm(f)
        e1 = np.cross(f, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, f)
        self.f, self.r, self.side = f, r, side
        self.a, self.th = np.arccos(np.clip(u @ f, -1, 1)), np.arctan2(u @ e2, u @ e1)
        s = u - (u @ f)[:, None] * f
        self.s = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-6)
        faces = np.array([list(p.vertices) for p in self.o.data.polygons])
        d = bpy.data.meshes.new('lid')
        d.from_pydata(v.tolist(), [], faces[self.a[faces].max(1) > .09].tolist()); d.shade_smooth(); d.materials.append(LID)
        self.col = d.attributes.new('col', 'FLOAT_COLOR', 'POINT')
        self.o.data, self.color, self.up = d, np.array(color), u[:, 2] > f[2]

    def set(self, wide, high, tilt):
        th = self.th + self.side * tilt
        lim = 1 / np.sqrt((np.cos(th) / wide) ** 2 + (np.sin(th) / max(high, .03)) ** 2)
        a = np.maximum(self.a, lim)
        w = (np.cos(a)[:, None] * self.f + np.sin(a)[:, None] * self.s) * self.r
        self.o.data.vertices.foreach_set('co', w.astype('f').ravel())
        k = np.clip((a - lim) / np.where(self.up, .30, .16), 0, 1)[:, None] ** 2
        c = np.concatenate([np.array([.006, .004, .003]) * (1 - k) + self.color * k, np.ones((len(w), 1))], 1)
        self.o.data.attributes['col'].data.foreach_set('color', c.astype('f').ravel())
        self.o.data.update()


_built = {}


def make(name, look, quality=1., seed=21, thick=1.):
    """`thick` widens strands so distant, sparser hares keep full coats."""
    key = (look, quality, seed)
    B = _built[key] = _built.get(key) or H.build(look, quality, seed)
    L = H.LOOKS[look]
    root = add(name, None); head = add(name + '_head', None, root); jaw = add(name + '_jaw', None, head)
    mesh('body', B['body']['v'], B['body']['f'], RSKIN, root)
    body_fur = strands('body_fur', B['body'], root, .0024 * thick)
    h = lambda o: under(o, PIV)
    j = lambda o: under(o, H.HINGE)
    h(mesh('head', B['head']['v'], B['head']['f'], RSKIN, head)); h(strands('head_fur', B['head'], head, .0017 * thick))
    jaw.matrix_parent_inverse = Matrix.Translation(-PIV)
    j(mesh('jaw', B['jaw']['v'], B['jaw']['f'], RSKIN, jaw)); j(strands('jaw_fur', B['jaw'], jaw, .0016 * thick))
    h(ball('nose', (0, -.432, -.036), .024, HNOSE, head, (1.15, .55, .72), 24))
    h(ball('palate', (0, -.22, -.112), .05, GUM, head, (.95, 3.0, .30)))
    j(ball('gum', (0, -.20, -.138), .05, GUM, jaw, (.90, 2.8, .30)))
    j(ball('tongue', (0, -.20, -.126), .05, TONGUE, jaw, (.62, 2.6, .28)))
    for s in (-1, 1):
        h(ball('incisor', (s * .0115, -.400, -.122), .0115, TOOTH, head, (.92, .45, 1.45), 20))
        j(ball('incisor', (s * .0095, -.345, -.122), .0095, TOOTH, jaw, (.92, .45, 1.4), 20))
        h(ball('nostril', (s * .012, -.441, -.040), .0055, PUPIL, head, (1, .5, .8), 12))
    rng = np.random.default_rng(seed)
    q = np.linspace(0, 1, K)[:, None]
    wh = np.array([np.array([s * rng.uniform(.055, .08), rng.uniform(-.40, -.35), rng.uniform(-.09, -.06)])
                   + np.array([s, rng.uniform(-.25, .35), rng.uniform(-.35, .22)]) * rng.uniform(.18, .34) * q + np.array([0, 0, -.06]) * q ** 2
                   for s in (-1, 1) for _ in range(9)], 'f')
    h(strands('whiskers', dict(P=wh, base=np.full((18, 3), .10), tip=np.full((18, 3), .42)), head, .0009))
    eyes, lids, ears, glints = [], [], [], []
    for s in (-1, 1):
        g = add('eye', None, head); g.matrix_parent_inverse = Matrix.Translation(-PIV); g.location = H.EYE * [s, 1, 1]
        gaze = add('gaze', None, g)
        eyeball('eye', (0, 0, 0), H.EYE_R, (s * .42, -1, 0), .82, .33, *L['iris'], gaze)
        d = np.array([s * .42 + .22, -1., .36]); glints.append(ball('glint', d / np.linalg.norm(d) * H.EYE_R, .0052, GLINT, g, seg=16))
        lids.append(Lid(H.EYE_R * 1.065, s, L['lid'], g)); eyes.append(gaze)
        e = add('ear', None, head); e.matrix_parent_inverse = Matrix.Translation(-PIV)
        mesh('ear', B['ear']['v'], B['ear']['f'], RSKIN, e); strands('ear_fur', B['ear'], e, .0024 * thick)
        ears.append((e, s))

    def apply(p):
        root.location, root.rotation_euler, root.scale = p['at'], (p.get('lean', 0), 0, p['turn']), (p['size'],) * 3
        head.location = PIV
        head.rotation_euler = (-p['pitch'], p['roll'], p['yaw'])
        jaw.location, jaw.rotation_euler = Vector(H.HINGE), (p['jaw'], 0, 0)
        for g in eyes:
            g.rotation_euler = (-p['look_z'], 0, p['look_x'])
        for g in glints:
            g.hide_render = p['open'] < .65          # the lid covers the catch-light during a blink
        for l in lids:
            l.set(.98, p['open'] * .56, p['frown'])
        for (e, s), (back, out) in zip(ears, p['ears']):
            lean = Euler((-back, s * out, 0)).to_matrix().to_4x4()
            e.matrix_basis = Matrix.Translation((s * .085, .055, .215)) @ lean @ Matrix.Rotation(math.pi + s * .30, 4, 'Z') @ Matrix.Scale(.80, 4)
        if p['wind'] is not None:
            move_strands(body_fur, wind(B['body']['P'], p['wind'], .35))

    return apply
