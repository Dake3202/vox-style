"""Shared Blender helpers: scene reset, materials, fur strands, eyes, lamps, render settings."""
import bpy
import numpy as np
from mathutils import Matrix, Vector
from characters.fur import K
from characters.wolf import SCAR_RGB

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
SCAR = material('scar', tuple(SCAR_RGB), .62, spec=.25)
NOSE = material('nose', (.010, .009, .011), .48, coat=.18)
GLINT = material('glint', (1, .93, .85), .3, emit=1.2)
LID = material('hare lid', (.17, .08, .038), .85, spec=.15)
_at = LID.node_tree.nodes.new('ShaderNodeAttribute'); _at.attribute_name = 'col'
LID.node_tree.links.new(_at.outputs['Color'], LID.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
HNOSE = material('hare nose', (.16, .055, .045), .5)
GUM = material('gum', (.055, .012, .014), .3, coat=.4)
MOUTH_IN = material('mouth', (.022, .006, .007), .55, coat=.15)
TOOTH = material('tooth', (.50, .42, .29), .32, coat=.25)
TONGUE = material('tongue', (.20, .04, .045), .3, coat=.5)
AMBER = material('iris', (1, .52, .045), .25, emit=.62)
def _water():
    """Water on fur: clear except for soft reflections of the sky and the lamps."""
    m = material('tear', (1, 1, 1), .05); n = m.node_tree.nodes; L = m.node_tree.links
    clear, gloss, mix = (n.new(k) for k in ('ShaderNodeBsdfTransparent', 'ShaderNodeBsdfAnisotropic', 'ShaderNodeMixShader'))
    mix.inputs[0].default_value = .42; gloss.inputs['Roughness'].default_value = .22; clear.inputs['Color'].default_value = (.72, .75, .78, 1)
    L.new(clear.outputs[0], mix.inputs[1]); L.new(gloss.outputs[0], mix.inputs[2])
    L.new(mix.outputs[0], next(x for x in n if x.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    return m


TEAR = _water()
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


def bead(name, r, mat, parent, seg=24):
    """Low dome of water around local +Z; it stops short of grazing angles, so no outline ring forms."""
    a, u = np.meshgrid(np.linspace(0, 1.05, 10), np.linspace(0, 2 * np.pi, seg, endpoint=False), indexing='ij')
    v = np.stack([np.sin(a) * np.cos(u), np.sin(a) * np.sin(u), np.cos(a) - np.cos(1.05)], -1).reshape(-1, 3) * r
    f = [(i * seg + j, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg, i * seg + (j + 1) % seg) for i in range(9) for j in range(seg)]
    return mesh(name, v, np.array(f), mat, parent)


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


def lamp(name, kind, energy, color, loc, target, size=1.):
    d = bpy.data.lights.new(name, kind); d.energy, d.color = energy, color
    if kind == 'AREA':
        d.size = size
    o = add(name, d); o.location = loc
    o.visible_glossy = name.endswith('fill')   # one clean catch-light in eyes and nose
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def light_only(lamp_, objects, name):
    """The lamp lights nothing but `objects` (Cycles light linking)."""
    c = bpy.data.collections.new(name)
    for o in objects:
        c.objects.link(o)
    lamp_.light_linking.receiver_collection = c


def under(o, pivot):
    """Counter a control's pivot so geometry stays in its modelled place."""
    o.matrix_parent_inverse = Matrix.Translation(-Vector(pivot))
    return o


def world(color, strength):
    w = bpy.data.worlds.new('w'); S.world = w
    bg = w.node_tree.nodes.get('Background')
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*color, 1), strength


def camera(lens, fstop):
    cam = add('cam', bpy.data.cameras.new('cam')); S.camera = cam
    cam.data.lens = lens
    cam.data.dof.use_dof = True
    cam.data.dof.aperture_fstop = fstop
    return cam


def aim(cam, loc, target, focus):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.data.dof.focus_distance = (Vector(loc) - Vector(focus)).length


def move_strands(o, points):
    o.data.attributes['position'].data.foreach_set('vector', points.astype('f').ravel()); o.data.update_tag()


MIST = []


def mist(x0, x1, z0, z1, ys, alpha, color, seed=3):
    """Stacked fog sheets that thicken with distance; whoever walks through them fades away. Returns drift(t)."""
    m = bpy.data.materials.new('mist'); nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    at, tr, em, mx, out = (nt.nodes.new(k) for k in ('ShaderNodeAttribute', 'ShaderNodeBsdfTransparent', 'ShaderNodeEmission', 'ShaderNodeMixShader', 'ShaderNodeOutputMaterial'))
    at.attribute_name, em.inputs[0].default_value = 'a', (*color, 1)
    for a, b in ((at.outputs['Fac'], mx.inputs[0]), (tr.outputs[0], mx.inputs[1]), (em.outputs[0], mx.inputs[2]), (mx.outputs[0], out.inputs[0])):
        nt.links.new(a, b)
    rng = np.random.default_rng(seed)
    nx, nz = 120, 36
    X, Z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz))
    f = [(i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j) for i in range(nz - 1) for j in range(nx - 1)]
    for y in ys:
        ph = rng.uniform(0, 6, 6)
        n = .5 + .22 * np.sin(X * 1.1 + ph[0] + 1.3 * np.sin(Z * 1.4 + ph[1])) + .18 * np.sin(X * 2.3 + Z * 1.9 + ph[2]) + .10 * np.sin(X * 4.1 - Z * 3 + ph[3])
        h = np.clip((z1 - .3 * n - Z) / (z1 - z0), 0, 1) ** 1.1
        side = np.clip(np.minimum(X - x0, x1 - X) / 1.5, 0, 1)
        o = mesh('mist', np.stack([X, 0 * X, Z], -1).reshape(-1, 3), np.array(f), m, None)
        o.location = (0, y, 0); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
        o.data.attributes.new('a', 'FLOAT', 'POINT').data.foreach_set('value', (alpha * (.35 + n) * h * side).astype('f').ravel())
        MIST.append((o, rng.uniform(-.25, .25)))

    def drift(t):
        for o, v in MIST:
            o.location.x = v * t
    return drift


def depth_fog(y0, y1, color, strength, axis='Y'):
    """Every surface melts smoothly into the fog colour between y0 and y1 along a world axis. Call after the stage is built."""
    for m in {x for o in C.objects if o.data and hasattr(o.data, 'materials') for x in o.data.materials if x and x.name != 'mist'}:
        nt = m.node_tree; N, L = nt.nodes.new, nt.links.new
        out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
        src = out.inputs[0].links[0].from_socket
        geo, sep, rng_, em, mx = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeEmission'), N('ShaderNodeMixShader')
        rng_.interpolation_type = 'SMOOTHSTEP'
        for k, v in (('From Min', y0), ('From Max', y1), ('To Min', 0.), ('To Max', strength)):
            rng_.inputs[k].default_value = v
        em.inputs[0].default_value = (*color, 1)
        L(geo.outputs['Position'], sep.inputs[0]); L(sep.outputs[axis], rng_.inputs['Value']); L(rng_.outputs['Result'], mx.inputs[0])
        L(src, mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])


def wind(P, t, amount=1.):
    """Strand points bent by a travelling gust; roots stay put."""
    ph = P[:, 0] @ np.array([2.1, 1.3, 3.0])
    sway = (np.linspace(0, 1, K) ** 2)[None, :, None]
    gust = (.030 * np.sin(t * 2.1 + ph) + .016 * np.sin(t * 4.7 + 1.7 * ph))[:, None, None]
    return P + gust * sway * amount * np.array([1., .1, .15])


def setup_render(size, samples, scale=1.):
    r = S.render
    r.engine = 'CYCLES'
    cy = S.cycles
    cy.samples, cy.use_denoising, cy.denoiser = samples, True, 'OPENIMAGEDENOISE'
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces = 3, 1, 1, 2, 4 + len(MIST)
    cy.use_adaptive_sampling = True; cy.adaptive_threshold = .04
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect = 2
    r.film_transparent = True
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y = (int(x * scale) for x in size)
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGBA'
    S.view_settings.view_transform = 'Standard'
