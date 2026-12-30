"""Render the character layer of a shot (RGBA PNG frames) with Blender's Cycles.

python scripts/render_shot.py OUT_DIR [--frames 0,24,48 | --range A B STEP] [--samples N] [--scale S] [--quality Q]
"""
import argparse
import math
import pathlib
import sys
import time
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from characters import hare, wolf  # noqa: E402
from characters.fur import K  # noqa: E402
from scenes import shot01 as shot  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--frames')
ap.add_argument('--range', nargs=3, type=int)
ap.add_argument('--samples', type=int, default=20)
ap.add_argument('--scale', type=float, default=1)
ap.add_argument('--quality', type=float, default=1)
ap.add_argument('--blend')
a = ap.parse_args()

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
C = bpy.context.collection


def add(name, data, parent=None):
    o = bpy.data.objects.new(name, data)
    C.objects.link(o)
    o.parent = parent
    return o


def material(name, color, rough=.5, coat=0, emit=0, spec=.5):
    m = bpy.data.materials.new(name)
    b = m.node_tree.nodes.get('Principled BSDF')
    if b is None:
        b = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled')
        out = next((n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'), None) or m.node_tree.nodes.new('ShaderNodeOutputMaterial')
        m.node_tree.links.new(b.outputs[0], out.inputs[0])
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Specular IOR Level'].default_value = spec
    b.inputs['Emission Color'].default_value = (*color, 1)
    b.inputs['Emission Strength'].default_value = emit
    return m


def fur_material():
    m = bpy.data.materials.new('fur')
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    N = nt.nodes.new
    at = N('ShaderNodeAttribute'); at.attribute_name = 'col'
    dif, tr, gl = N('ShaderNodeBsdfDiffuse'), N('ShaderNodeBsdfHair'), N('ShaderNodeBsdfHair')
    tr.component, gl.component = 'Transmission', 'Reflection'
    gl.inputs['RoughnessU'].default_value, gl.inputs['RoughnessV'].default_value = .28, .5
    tr.inputs['RoughnessU'].default_value, tr.inputs['RoughnessV'].default_value = .35, .7
    warm = N('ShaderNodeMix'); warm.data_type = 'RGBA'; warm.inputs[0].default_value = .35
    warm.inputs[7].default_value = (.5, .4, .32, 1)
    m1, m2, out = N('ShaderNodeMixShader'), N('ShaderNodeMixShader'), N('ShaderNodeOutputMaterial')
    L = nt.links.new
    L(at.outputs['Color'], dif.inputs['Color']); L(at.outputs['Color'], warm.inputs[6])
    L(warm.outputs[2], tr.inputs['Color']); L(warm.outputs[2], gl.inputs['Color'])
    m1.inputs[0].default_value, m2.inputs[0].default_value = .30, .16
    L(dif.outputs[0], m1.inputs[1]); L(tr.outputs[0], m1.inputs[2])
    L(m1.outputs[0], m2.inputs[1]); L(gl.outputs[0], m2.inputs[2]); L(m2.outputs[0], out.inputs[0])
    return m


FUR = fur_material()
SKIN = material('skin', (.010, .009, .011), .9, spec=.08)
RSKIN = material('hare skin', (.09, .035, .016), .8, spec=.2)
SCAR = material('scar', tuple(wolf.SCAR_RGB), .62, spec=.25)
NOSE = material('nose', (.010, .009, .011), .48, coat=.18)
GLINT = material('glint', (1, .93, .85), .3, emit=1.2)
LID = material('hare lid', (.17, .08, .038), .85, spec=.15)
_at = LID.node_tree.nodes.new('ShaderNodeAttribute'); _at.attribute_name = 'col'
LID.node_tree.links.new(_at.outputs['Color'], LID.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
HNOSE = material('hare nose', (.16, .055, .045), .5)
GUM = material('gum', (.055, .012, .014), .3, coat=.4)
TOOTH = material('tooth', (.50, .42, .29), .32, coat=.25)
TONGUE = material('tongue', (.20, .04, .045), .3, coat=.5)
AMBER = material('iris', (1, .52, .045), .25, emit=.62)
PUPIL = material('pupil', (.001, .001, .001), .15)
EYE = material('eye', (1, 1, 1), .35, coat=1, emit=.10)
EYE.node_tree.nodes['Principled BSDF'].inputs['Coat Roughness'].default_value = .04
_at = EYE.node_tree.nodes.new('ShaderNodeAttribute'); _at.attribute_name = 'col'
for _i in ('Base Color', 'Emission Color'):
    EYE.node_tree.links.new(_at.outputs['Color'], EYE.node_tree.nodes['Principled BSDF'].inputs[_i])


def mesh(name, v, f, mat, parent):
    d = bpy.data.meshes.new(name)
    d.from_pydata(v.tolist(), [], f.tolist())
    d.shade_smooth()
    d.materials.append(mat)
    return add(name, d, parent)


def strands(name, part, parent, radius):
    P = part['P']
    n = len(P)
    h = bpy.data.hair_curves.new(name)
    h.add_curves([K] * n)
    h.attributes['position'].data.foreach_set('vector', P.ravel())
    s = np.linspace(0, 1, K)
    L = np.linalg.norm(P[:, -1] - P[:, 0], axis=1)
    r = np.clip(L * .02, radius * .45, radius)[:, None] * (1 - .88 * s[None] ** 1.5)
    ra = h.attributes.get('radius') or h.attributes.new('radius', 'FLOAT', 'POINT')
    ra.data.foreach_set('value', r.astype('f').ravel())
    col = part['base'][:, None] * (1 - s[None, :, None]) + part['tip'][:, None] * s[None, :, None]
    rg = np.random.default_rng(1)
    q = P[:, 0]
    patch = 1 + .22 * np.sin(q @ [11, 7, 5] + 2 * np.sin(q @ [3, 9, 13])) * np.sin(q @ [5, 13, 9])
    col = col * rg.uniform(.6, 1.35, (n, 1, 1)) * patch[:, None, None]
    band = np.where(rg.random((n, 1)) < .5, np.exp(-((s[None] - .62) / .16) ** 2) * .9 - (s[None] > .85) * .6, 0)
    col = col * (1 + band[..., None])     # agouti: a pale band under a dark tip, as in real wild coats
    rgba = np.concatenate([col, np.ones((n, K, 1))], -1).astype('f')
    h.attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', rgba.ravel())
    h.materials.append(FUR)
    return add(name, h, parent)


def ball(name, loc, r, mat, parent, scale=(1, 1, 1), seg=40):
    u, w = np.meshgrid(np.linspace(0, 2 * np.pi, seg, endpoint=False), np.linspace(0, np.pi, seg // 2 + 1))
    v = np.stack([np.sin(w) * np.cos(u), np.sin(w) * np.sin(u), np.cos(w)], -1).reshape(-1, 3) * r
    f = [(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(seg // 2) for j in range(seg)]
    o = mesh(name, v, np.array(f), mat, parent)
    o.location, o.scale = loc, scale
    return o


def eyeball(name, loc, r, front, iris, pupil, inner, outer, parent):
    """Eye with painted pupil, streaked iris and dark limbal ring under a wet cornea."""
    o = ball(name, loc, r, EYE, parent, seg=160)
    v = np.array([x.co for x in o.data.vertices]); v /= np.linalg.norm(v, axis=1, keepdims=True)
    f = np.array(front, float); f /= np.linalg.norm(f)
    e1 = np.cross(f, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(f, e1)
    a, th = np.arccos(np.clip(v @ f, -1, 1)), np.arctan2(v @ e1, v @ e2)
    k = np.clip((a - pupil) / (iris - pupil), 0, 1)
    c = np.array(inner) * (1 - k[:, None]) + np.array(outer) * k[:, None]
    c *= (1 + .30 * np.sin(th * 37 + 3 * np.sin(th * 5)) * np.sin(th * 23 + 1) + .15 * np.sin(k * 9 + th * 11))[:, None]
    ss = lambda x, lo, hi: np.clip((x - lo) / (hi - lo), 0, 1)
    c *= (ss(a, pupil - .02, pupil + .05) * (1 - .9 * ss(a, iris - .16, iris)))[:, None]
    rgba = np.concatenate([np.maximum(c, .002), np.ones((len(c), 1))], 1).astype('f')
    o.data.attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', rgba.ravel())
    return o


def eyelid(loc, r, front, wide, high, parent, seg=120, tilt=0.):
    """Fur-coloured shell around an eyeball with an almond opening and a dark rim."""
    o = ball('eyelid', loc, r, LID, parent, seg=seg)
    v = np.array([x.co for x in o.data.vertices]); u = v / np.linalg.norm(v, axis=1, keepdims=True)
    f = np.array(front, float); f /= np.linalg.norm(f)
    e1 = np.cross(f, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(e1, f)
    a, th = np.arccos(np.clip(u @ f, -1, 1)), np.arctan2(u @ e2, u @ e1)
    th = th + tilt                                       # slant of the opening, frowning towards the nose
    lim = 1 / np.sqrt((np.cos(th) / wide) ** 2 + (np.sin(th) / high) ** 2)
    a2 = np.maximum(a, lim)                              # slide the cap onto the rim, leaving a clean opening
    side = u - (u @ f)[:, None] * f; side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-6)
    w = (np.cos(a2)[:, None] * f + np.sin(a2)[:, None] * side) * r
    o.data.vertices.foreach_set('co', w.astype('f').ravel())
    faces = np.array([list(p.vertices) for p in o.data.polygons])
    keep = faces[(a[faces] > lim[faces]).any(1)]
    d = bpy.data.meshes.new('eyelid'); d.from_pydata(w.tolist(), [], keep.tolist()); d.shade_smooth(); d.materials.append(LID)
    k = np.clip((a2 - lim) / np.where(u[:, 2] > f[2], .75, .38), 0, 1)[:, None] ** 2.2
    rgba = np.concatenate([np.array([.006, .007, .005]) * (1 - k) + np.array([.17, .080, .038]) * k, np.ones((len(w), 1))], 1)
    d.attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', rgba.astype('f').ravel())
    o.data = d
    return o


def spike(base, tip, r, mat, parent):
    b, t = np.array(base, 'f'), np.array(tip, 'f')
    ax = (t - b) / np.linalg.norm(t - b)
    e1 = np.cross(ax, [0, 1, .01]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    v, m = [], 10
    for s in np.linspace(0, 1, 7):
        for k in range(m):
            q = 2 * np.pi * k / m
            v.append(b + (t - b) * s + r * max(1 - s ** 1.6, .03) * (np.cos(q) * e1 + np.sin(q) * e2) + np.array([0, .25 * r * s * s, 0]))
    f = [(i * m + k, i * m + (k + 1) % m, (i + 1) * m + (k + 1) % m, (i + 1) * m + k) for i in range(6) for k in range(m)]
    return mesh('tooth', np.array(v), np.array(f), mat, parent)


# ---------- wolf rig: root > head > jaw / ears / eyes ----------
W = wolf.build(a.quality)
root = add('wolf_root', None)
PIV = Vector((0, .42, -.18))
head = add('ctl_head', None, root)
jaw = add('ctl_jaw', None, head)
neck = add('ctl_neck', None, root)


def under(o, ctl_offset):
    """Counter the control's pivot so geometry stays in its modelled place."""
    o.matrix_parent_inverse = Matrix.Translation(-Vector(ctl_offset))
    return o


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

# ---------- foreground hares ----------
R = hare.build(a.quality)
hares = {}
for k, loc, rz, sc in (('hare_l', (-.70, -1.62, -.74), -.80, .82), ('hare_r', (.74, -1.58, -.76), .84, .84)):
    g = add(k, None); g.location, g.scale = loc, (sc,) * 3
    mesh(k, R['body']['v'], R['body']['f'], RSKIN, g); strands(k + 'f', R['body'], g, .0024)
    es = []
    for s in (-1, 1):
        e = add(k + 'ear', None, g); e.location = (s * .085, -.07, .16)
        mesh('hear', R['ear']['v'], R['ear']['f'], RSKIN, e); strands('hearf', R['ear'], e, .0028)
        es.append((e, s))
        c = (s * .184, .117, .063)
        eyeball('heye', c, .056, (s * 1, -.22, .16), 1.0, .40, (.50, .085, .035), (.20, .026, .012), g)
        eyelid(c, .0600, (s * 1, -.38, .02), 1.12, .56, g, tilt=s * .30)
        d = np.array([s * 1, -.30, .30]); ball('glint', np.array(c) + d / np.linalg.norm(d) * .0555, .0046, GLINT, g, seg=16)
    rw = np.random.default_rng(8)
    q = np.linspace(0, 1, K)[:, None]
    hw = np.array([np.array([s * .085, .33, -.075 + rw.uniform(-.03, .02)]) + np.array([s, rw.uniform(-.5, .25), rw.uniform(-.35, .25)]) * rw.uniform(.20, .34) * q
                   + np.array([0, -.05, -.07]) * q ** 2 for s in (-1, 1) for _ in range(9)], 'f')
    strands('hwh', dict(P=hw, base=np.full((18, 3), .10), tip=np.full((18, 3), .45)), g, .0011)
    ball('hnose', (0, .402, -.045), .024, HNOSE, g, (1.1, .6, .75), 20)
    hares[k] = (g, es, rz)

# ---------- light and camera ----------
def lamp(name, kind, energy, color, loc, target, size=1.):
    d = bpy.data.lights.new(name, kind); d.energy, d.color = energy, color
    if kind == 'AREA':
        d.size = size
    o = add(name, d); o.location = loc
    o.visible_glossy = name == 'teal_fill'   # one clean catch-light in eyes and nose
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


lamp('moon_rim', 'AREA', 3000, (1, .58, .26), (3.0, 1.9, 2.0), (0, 0, 0), 1.2)
lamp('moon_top', 'AREA', 900, (1, .66, .36), (-.9, 3.2, 3.2), (0, 0, .2), 1.2)
lamp('teal_fill', 'AREA', 170, (.45, .72, .80), (-3.2, -4.0, 1.6), (0, -.4, 0), 3.5)
lamp('low_fog', 'AREA', 26, (.25, .60, .62), (0, -2.5, -3.0), (0, -.5, -.3), 3)
lamp('face_key', 'AREA', 62, (.95, .82, .70), (1.8, -4.4, 1.7), (0, -.6, 0), 1.6)
w = bpy.data.worlds.new('w'); S.world = w
bg = w.node_tree.nodes.get('Background') if w.node_tree else None
if bg:
    bg.inputs[0].default_value, bg.inputs[1].default_value = (.03, .09, .11, 1), .35
cam = add('cam', bpy.data.cameras.new('cam')); S.camera = cam
cam.data.lens = 62
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 2.0

r = S.render
r.engine = 'CYCLES'
cy = S.cycles
cy.samples, cy.use_denoising, cy.denoiser = a.samples, True, 'OPENIMAGEDENOISE'
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 3, 1, 1, 2, 4
cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04
cy.caustics_reflective = cy.caustics_refractive = False
cy.sample_clamp_indirect = 2
r.film_transparent = True
r.use_persistent_data = True
r.resolution_x, r.resolution_y = (int(x * a.scale) for x in shot.SIZE)
r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGBA'
S.view_settings.view_transform = 'Standard'

NP = W['neck']['P']
ph = NP[:, 0] @ np.array([2.1, 1.3, 3.0])
sway = (np.linspace(0, 1, K) ** 2)[None, :, None]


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
    gust = (.030 * np.sin(p['wind'] * 2.1 + ph) + .016 * np.sin(p['wind'] * 4.7 + 1.7 * ph))[:, None, None]
    q = NP + gust * sway * np.array([1., .1, .15])
    neck_fur.data.attributes['position'].data.foreach_set('vector', q.astype('f').ravel()); neck_fur.data.update_tag()
    for k, (g, es, rz) in hares.items():
        back, tremble = p[k]
        g.rotation_euler = (.22, 0, rz + tremble)
        for e, s in es:
            lean = Euler((.55 + back * 1.6, s * (.55 + .3 * back), s * -.75)).to_matrix().to_4x4()
            e.matrix_basis = Matrix.Translation((s * .085, -.07, .16)) @ lean @ Matrix.Rotation(s * -.55, 4, 'Z')   # pink side turned to camera
    c = p['cam']
    cam.location = (.05 * c, -4.95 + .50 * c, -.42 + .08 * c)
    cam.rotation_euler = (Vector((0, 0, -.13)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam.data.dof.focus_distance = (cam.location - Vector((0, -.55 + p['y'], 0))).length


total = int(shot.FPS * shot.DUR)
frames = [int(x) for x in a.frames.split(',')] if a.frames else list(range(*a.range)) if a.range else list(range(total))
out = pathlib.Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
if a.blend:
    apply(shot.pose(0)); bpy.ops.wm.save_as_mainfile(filepath=str(pathlib.Path(a.blend).resolve()))
for f in frames:
    dst = out / f'{f:04}.png'
    if dst.exists() and not a.frames:
        continue
    t0 = time.time()
    apply(shot.pose(f / shot.FPS)); S.frame_set(f)
    r.filepath = str(dst); bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t0, 1), flush=True)
