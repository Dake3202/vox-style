"""DAKE the snow leopard cub: model, fur, clothes, materials and rig.

build() always returns the same character (fixed measurements and random seed),
so he can be reused in every episode. Front is -Y, up is Z. ".L"/".R" are the
character's own left (+X) and right (-X).
"""
import bpy
import numpy as np
from mathutils import Vector

from sdf import (capsule, cut, ellipsoid, gradient, polygonize, smin, step,
                 torus, union, v)

NAME = "DAKE"
SIDES = (("L", 1), ("R", -1))

# Palette (linear RGB)
FUR, WHITE, DARK = v(.58, .55, .52), v(.90, .86, .80), v(.045, .038, .036)
PINK, MOUTH = v(.80, .28, .27), v(.50, .035, .05)
TEAL, GOLD, NAVY = (.0, .30, .42), (.95, .47, .035), (.022, .04, .10)

EYE_R = .138


def eye(s):
    return v(.157 * s, -.235, 1.215)


JAW = v(0, -.06, 1.06)
SHOULDER, ELBOW, WRIST = v(.17, 0, .775), v(.37, -.01, .61), v(.575, -.035, .43)
ARM = (WRIST - ELBOW) / np.linalg.norm(WRIST - ELBOW)
SIDE = v(-ARM[2], 0, ARM[0])                      # thumb side of the hand
TAIL = [v(0, .17, .40), v(.12, .34, .27), v(.31, .42, .25), v(.45, .40, .39),
        v(.49, .36, .59), v(.44, .33, .76)]


def mirror(p, s):
    return (p[0] * s, p[1], p[2])


# ------------------------------------------------------------------ rig

def build_rig(col):
    arm = bpy.data.armatures.new(NAME + "_Rig")
    rig = bpy.data.objects.new(NAME + "_Rig", arm)
    col.objects.link(rig)
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")

    def bone(name, a, b, parent=None):
        e = arm.edit_bones.new(name)
        e.head, e.tail = Vector([float(x) for x in a]), Vector([float(x) for x in b])
        if parent:
            e.parent = arm.edit_bones[parent]

    bone("root", (0, 0, 0), (0, .2, 0))
    bone("hips", (0, 0, .42), (0, 0, .52), "root")
    bone("spine", (0, 0, .52), (0, 0, .67), "hips")
    bone("chest", (0, 0, .67), (0, 0, .85), "spine")
    bone("head", (0, .02, .88), (0, .02, 1.5), "chest")
    bone("jaw", JAW, (0, -.36, .97), "head")
    bone("tongue", (0, -.18, .93), (0, -.34, .93), "jaw")
    for n, s in SIDES:
        e = eye(s)
        for b in ("eye", "lid_up", "lid_low"):
            bone(f"{b}.{n}", e, e + v(0, -.1, 0), "head")
        bone(f"brow.{n}", (.16 * s, -.33, 1.41), (.16 * s, -.43, 1.41), "head")
        bone(f"ear.{n}", (.25 * s, .02, 1.44), (.29 * s, .02, 1.62), "head")
        bone(f"upper_arm.{n}", mirror(SHOULDER, s), mirror(ELBOW, s), "chest")
        bone(f"forearm.{n}", mirror(ELBOW, s), mirror(WRIST, s), f"upper_arm.{n}")
        bone(f"hand.{n}", mirror(WRIST, s), mirror(WRIST + ARM * .1, s), f"forearm.{n}")
        for i, (a, b) in enumerate(finger_bones()):
            bone(f"finger{i}.{n}", mirror(a, s), mirror(b, s), f"hand.{n}")
        bone(f"thigh.{n}", (.115 * s, 0, .40), (.125 * s, -.01, .25), "hips")
        bone(f"shin.{n}", (.125 * s, -.01, .25), (.135 * s, 0, .09), f"thigh.{n}")
        bone(f"foot.{n}", (.135 * s, 0, .09), (.145 * s, -.17, .05), f"shin.{n}")
    for i in range(len(TAIL) - 1):
        bone(f"tail{i}", TAIL[i], TAIL[i + 1], f"tail{i - 1}" if i else "hips")
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in rig.pose.bones:
        pb.rotation_mode = "QUATERNION"
    rig.show_in_front = True
    return rig


def bone_weights(rig, p, names, sharp=4):
    """Smooth skin weights from the distance to each bone."""
    w = {}
    for n in names:
        b = rig.data.bones[n]
        w[n] = np.maximum(capsule(b.head_local, b.tail_local, 0)(p), .004) ** -float(sharp)
    total = sum(w.values())
    return {n: x / total for n, x in w.items()}


# ------------------------------------------------------------------ helpers

def set_groups(ob, groups):
    for name, w in groups.items():
        g = ob.vertex_groups.new(name=name)
        w = np.broadcast_to(w, len(ob.data.vertices))
        q = np.round(w * 100).astype(int)
        for val in np.unique(q[q > 0]):
            g.add(np.flatnonzero(q == val).tolist(), val / 100, "REPLACE")


def add_mesh(col, rig, name, verts, faces, mat, weights, color=None, groups=None):
    me = bpy.data.meshes.new(f"{NAME}_{name}")
    me.from_pydata(np.asarray(verts).tolist(), [], [tuple(map(int, q)) for q in faces])
    me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    if color is not None:
        loops = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", loops)
        rgba = np.ones((len(loops), 4), np.float32)
        rgba[:, :3] = np.clip(color, 0, 1)[loops]
        me.color_attributes.new("Col", "BYTE_COLOR", "CORNER").data.foreach_set(
            "color", rgba.ravel())
    me.materials.append(mat)
    ob = bpy.data.objects.new(f"{NAME}_{name}", me)
    col.objects.link(ob)
    set_groups(ob, {**weights, **(groups or {})})
    ob.modifiers.new("Rig", "ARMATURE").object = rig
    ob.parent = rig
    return ob


def sphere(c, r, seg=48, rings=24, polar=np.pi, warp=None):
    """Sphere (or cap, if polar < pi) whose pole faces -Y."""
    th = np.linspace(0, polar, rings + 1)[1:]
    ph = np.arange(seg) * 2 * np.pi / seg
    t, a = np.meshgrid(th, ph, indexing="ij")
    p = np.stack([np.sin(t) * np.cos(a), -np.cos(t), np.sin(t) * np.sin(a)], -1).reshape(-1, 3)
    p = np.vstack([[0, -1, 0], p])
    if warp:
        p = warp(p)
    f = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    for j in range(rings - 1):
        for i in range(seg):
            a0, b0 = 1 + j * seg + i, 1 + j * seg + (i + 1) % seg
            f.append((a0, a0 + seg, b0 + seg, b0))
    return p * r + np.asarray(c), f


def tube(points, radii, seg=8):
    p = np.asarray(points, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1)[:, None]
    up = np.where(np.abs(t[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]])
    a = np.cross(t, up)
    a /= np.linalg.norm(a, axis=1)[:, None]
    b = np.cross(t, a)
    ang = np.arange(seg) * 2 * np.pi / seg
    rings = p[:, None] + np.asarray(radii)[:, None, None] * (
        np.cos(ang)[None, :, None] * a[:, None] + np.sin(ang)[None, :, None] * b[:, None])
    f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i)
         for j in range(len(p) - 1) for i in range(seg)]
    f += [tuple(range(seg))[::-1], tuple(range((len(p) - 1) * seg, len(p) * seg))]
    return rings.reshape(-1, 3), f


# ------------------------------------------------------------------ materials

def material(name, color, rough=.5, sheen=0., coat=0., sss=0., attr=False, bump=None):
    m = bpy.data.materials.new(f"{NAME}_{name}")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .05
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (.03, .012, .008)
    m.diffuse_color = (*color, 1)
    if attr:
        a = nt.nodes.new("ShaderNodeAttribute")
        a.attribute_name = "Col"
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
    if bump:
        kind, scale, dist = bump
        co = nt.nodes.new("ShaderNodeTexCoord")
        if kind == "knit":
            t = nt.nodes.new("ShaderNodeTexNoise")
            t.inputs["Scale"].default_value = scale
            t.inputs["Detail"].default_value = 3
            out = t.outputs[0]
        else:  # ribs around the vertical axis
            t = nt.nodes.new("ShaderNodeTexWave")
            t.bands_direction = "X"
            t.inputs["Scale"].default_value = scale
            out = t.outputs["Fac"] if "Fac" in t.outputs else t.outputs[1]
        nt.links.new(co.outputs["Object"], t.inputs["Vector"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Distance"].default_value = dist
        bp.inputs["Strength"].default_value = .6
        nt.links.new(out, bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


def cornea_material():
    m = bpy.data.materials.new(NAME + "_Cornea")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out, mix, tr, gl, fr = (nt.nodes.new("ShaderNode" + n) for n in (
        "OutputMaterial", "MixShader", "BsdfTransparent", "BsdfGlossy", "Fresnel"))
    gl.inputs["Roughness"].default_value = .02
    fr.inputs["IOR"].default_value = 1.6
    nt.links.new(fr.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return m


# ------------------------------------------------------------------ fur

def add_fur(ob, mat, count, length, children=30, lean=(0, 0, -.35), seed=1,
            dens="fur_density", leng="fur_length", radius=.0011, clump=.25, rough=.012):
    ob.data.materials.append(mat)
    ps = ob.modifiers.new("Fur_" + dens, "PARTICLE_SYSTEM").particle_system
    st = ps.settings
    ps.seed = seed
    st.type = "HAIR"
    st.count = count
    st.hair_length = length
    st.hair_step = 4
    st.render_step = 3
    st.use_advanced_hair = True
    st.normal_factor = 1.0 * length / 4
    st.object_align_factor = [x * length / 4 for x in lean]
    st.factor_random = .25 * length / 4
    st.emit_from = "FACE"
    st.use_modifier_stack = False
    st.child_type = "INTERPOLATED"
    st.rendered_child_count = children
    st.clump_factor = clump
    st.roughness_2 = rough
    st.roughness_endpoint = rough
    st.root_radius, st.tip_radius, st.radius_scale = 1, .15, radius
    st.material = len(ob.data.materials)
    st.display_percentage = 10
    ps.vertex_group_density = dens
    ps.vertex_group_length = leng
    return ps


def spots(p, keep, size, gap, seed, ring=True):
    """0..1 mask of irregular rosettes scattered over the kept points."""
    rng = np.random.default_rng(seed)
    pool = p[keep]
    centres = []
    for c in pool[rng.permutation(len(pool))[:4000]]:
        if all(np.sum((c - q) ** 2) > gap * gap for q in centres):
            centres.append(c)
    m = np.zeros(len(p))
    for c in centres:
        r = size * rng.uniform(.75, 1.25)
        q = p - c
        wob = 1 + .22 * np.sin(q @ rng.uniform(-1, 1, 3) * 90 + rng.uniform(0, 6))
        d = np.linalg.norm(q, axis=1) / r * wob
        blob = 1 - step(d, .75, 1.05)
        if ring:
            blob *= .35 + .65 * step(d, .25, .6)
        m = np.maximum(m, blob)
    return m


def mix(a, b, t):
    t = np.asarray(t)[:, None]
    return a * (1 - t) + b * t


# ------------------------------------------------------------------ parts

MOUTH_W, MOUTH_Z = .125, .992


def mouth_top(x):
    return MOUTH_Z + 2.6 * x * x - .012 * np.exp(-(x / .02) ** 2)


def mouth_bottom(x):
    return MOUTH_Z - .062 + 6.4 * x * x


def head_shape():
    parts = union(.14, ellipsoid((0, 0, 1.19), (.405, .355, .36)),
                  ellipsoid((.2, -.12, 1.07), (.2, .19, .17)),
                  ellipsoid((-.2, -.12, 1.07), (.2, .19, .17)))
    parts = union(.07, parts, capsule((0, -.31, 1.24), (0, -.385, 1.12), .05),
                  ellipsoid((0, -.285, .955), (.105, .095, .062)))
    parts = union(.045, parts, ellipsoid((.070, -.352, 1.052), (.102, .1, .074)),
                  ellipsoid((-.070, -.352, 1.052), (.102, .1, .074)))
    for _, s in SIDES:
        parts = union(.05, parts, ellipsoid((.27 * s, .03, 1.5), (.125, .055, .12)))
        parts = cut(.03, parts, ellipsoid((.275 * s, -.035, 1.505), (.08, .05, .075)))
        parts = cut(.02, parts, ellipsoid(eye(s), [EYE_R + .004] * 3))

    def mouth(p):
        x, y, z = p.T
        d = -smin(-(z - mouth_top(x)), -(mouth_bottom(x) - z), .012)
        return np.maximum(d * .8, y + .17)
    return cut(.016, parts, mouth)


def build_head(col, rig, m):
    f = head_shape()
    p, q = polygonize(f, (-.48, -.5, .78), (.48, .42, 1.68), .0095)
    x, y, z = p.T
    ax = np.abs(x)
    near_eye = np.min([np.linalg.norm(p - eye(s), axis=1) for _, s in SIDES], axis=0) - EYE_R
    n = gradient(f, p)
    n /= np.linalg.norm(n, axis=1)[:, None]
    zm = (mouth_top(x) + mouth_bottom(x)) / 2
    inside = ((z < mouth_top(x) + .004) & (z > mouth_bottom(x) - .004) & (y < -.15)
              & (y > -.17 - .26 * np.sqrt(np.clip(1 - (x / .2) ** 2, 0, 1)) + .045))
    ear_in = np.max([1 - step(np.linalg.norm((p - v(.275 * s, -.02, 1.505)) / v(.085, .06, .08),
                                             axis=1), .75, 1.0) for _, s in SIDES], axis=0)
    ear_in *= z > 1.42

    white = np.maximum(1 - step(np.linalg.norm((p - v(0, -.33, 1.02)) / v(.27, .22, .15), axis=1), .75, 1.1),
                       1 - step(z, .93, 1.03))
    for _, s in SIDES:   # light patches over the eyes
        white = np.maximum(white, .9 * (1 - step(np.linalg.norm(
            (p - v(.13 * s, -.31, 1.37)) / v(.085, .1, .05), axis=1), .6, 1.1)))
    c = mix(FUR, WHITE, white)
    c = mix(c, DARK * 1.5, spots(p, (z > 1.38) & (near_eye > .07) & (z < 1.56) & (ax < .3) | (y > .0) & (z > 1),
                                 .03, .078, 7, ring=False) * (1 - ear_in) * .9)
    stripe = np.exp(-((z - 1.075 - .55 * (ax - .3)) / .012) ** 2) * step(ax, .27, .31) * (y < .02)
    c = mix(c, DARK * 1.5, stripe * .85)
    c = mix(c, DARK, step(z, 1.555, 1.60) * .8 * (1 - ear_in))
    c = mix(c, DARK, 1 - step(near_eye, .010, .026))
    c = mix(c, PINK * .9, ear_in * .8)
    c = mix(c, MOUTH, inside.astype(float))

    fur = step(near_eye, .012, .03) * (~inside)
    lip = np.minimum(np.abs(z - mouth_top(x)), np.abs(z - mouth_bottom(x)))
    front = (y < -.2) & (ax < MOUTH_W + .01) & (z < 1.03) & (z > .9)
    fur = np.where(front, fur * step(lip, .004, .012), fur)
    nose = np.linalg.norm((p - v(0, -.425, 1.115)) / v(.062, .06, .045), axis=1)
    fur = fur * step(nose, .85, 1.05) * (1 - ear_in * .75)
    length = .55 + .45 * step(ax, .24, .38) * (1 - step(z, 1.1, 1.3))
    length *= .35 + .65 * step(near_eye, .02, .12)
    length *= .4 + .6 * step(np.linalg.norm((p - v(0, -.38, 1.04)) / v(.2, .16, .14), axis=1), .6, 1.4)

    jaw = step(zm - z, -.006, .012) * step(MOUTH_W + .03 - ax, 0, .07) * step(-y, .1, .24)
    ear = np.stack([step(z, 1.42, 1.5) * step(s * x, .12, .18) for _, s in SIDES])
    w = {"jaw": jaw, "ear.L": ear[0], "ear.R": ear[1]}
    w["head"] = 1 - jaw - ear.sum(0)
    ob = add_mesh(col, rig, "Head", p, q, m["skin"], w, c,
                  {"fur_density": fur, "fur_length": length})
    add_fur(ob, m["fur"], 9000, .044, 26, (0, .25, -.45))

    # forelock: a few swept locks, sculpted and then covered with fur
    locks = [((-.04, -.08, 1.52), (-.10, -.13, 1.60), (-.175, -.17, 1.615)),
             ((-.01, -.09, 1.53), (-.05, -.16, 1.655), (-.135, -.235, 1.70)),
             ((.03, -.07, 1.53), (.035, -.12, 1.68), (-.02, -.20, 1.765)),
             ((.05, -.03, 1.52), (.095, -.05, 1.63), (.10, -.10, 1.715))]
    shape = union(.012, *[union(.02, capsule(i, j, .042, .030), capsule(j, k, .030, .003))
                          for i, j, k in locks])
    p, q = polygonize(shape, (-.22, -.28, 1.45), (.16, .05, 1.80), .0055)
    c = mix(np.tile(FUR * .9, (len(p), 1)), DARK * 1.4, step(p[:, 2] - .5 * p[:, 1] + .2 * np.abs(p[:, 0] + .03), 1.68, 1.80))
    ob = add_mesh(col, rig, "Forelock", p, q, m["skin"], {"head": 1}, c,
                  {"fur_density": 1, "fur_length": 1})
    add_fur(ob, m["fur"], 2200, .013, 18, (-.5, -1.2, .8))

    # nose, tongue, teeth
    nose_f = union(.03, ellipsoid((.024, -.425, 1.122), (.032, .03, .02)),
                   ellipsoid((-.024, -.425, 1.122), (.032, .03, .02)),
                   ellipsoid((0, -.43, 1.102), (.019, .027, .022)))
    p, q = polygonize(nose_f, (-.08, -.49, 1.06), (.08, -.37, 1.16), .004)
    add_mesh(col, rig, "Nose", p, q, m["nose"], {"head": 1})
    tongue = cut(.012, ellipsoid((0, -.245, .914), (.066, .095, .036)),
                 capsule((0, -.42, .958), (0, -.2, .958), .006))
    p, q = polygonize(tongue, (-.1, -.42, .86), (.1, -.16, .99), .005)
    add_mesh(col, rig, "Tongue", p, q, m["tongue"], {"tongue": 1})
    for n, s in SIDES:
        p, q = polygonize(capsule((.047 * s, -.372, 1.004), (.045 * s, -.378, .972), .0095, .0035),
                          (min(.03 * s, .065 * s), -.4, .96), (max(.03 * s, .065 * s), -.35, 1.02), .002)
        add_mesh(col, rig, "Fang." + n, p, q, m["teeth"], {"head": 1})


def build_eyes(col, rig, m):
    ang = .60        # iris half-angle

    def dish(p):     # flatten the iris so light catches it like a real eye
        t = np.arccos(np.clip(-p[:, 1], -1, 1))
        p = p.copy()
        p[:, 1] += .16 * (1 - step(t, .1, ang * 1.02))
        return p

    def bulge(p):
        t = np.arccos(np.clip(-p[:, 1], -1, 1))
        return p * (1.012 + .035 * (1 - step(t, 0, ang * 1.2)))[:, None]

    for n, s in SIDES:
        p, f = sphere(eye(s), EYE_R, 96, 96, warp=dish)
        u, _ = sphere((0, 0, 0), 1, 96, 96)
        t = np.arccos(np.clip(-u[:, 1], -1, 1))
        a = np.arctan2(u[:, 2], u[:, 0])
        fib = .5 + .28 * np.sin(a * 23 + 2 * np.sin(a * 5)) + .22 * np.sin(a * 41 + 1)
        r = t / ang
        iris = mix(v(.03, .30, .42), v(.25, .78, .80), np.clip(fib * .6 + .55 * (.35 - u[:, 2] * 1.6), 0, 1))
        iris = mix(iris, v(.95, .62, .12), (1 - step(r, .5, .78)) * .55)
        iris = mix(iris, v(.004, .02, .03), step(r, .80, 1.0))
        c = mix(iris, v(.86, .86, .85), step(r, .97, 1.05))
        c = mix(c, v(.002, .002, .003), 1 - step(r, .50, .55))
        add_mesh(col, rig, "Eye." + n, p, f, m["eye"], {f"eye.{n}": 1}, c)
        p, f = sphere(eye(s), EYE_R, 64, 48, warp=bulge)
        add_mesh(col, rig, "Cornea." + n, p, f, m["cornea"], {f"eye.{n}": 1})
        # Lids are caps around the eye centre: rotating the bone blinks.
        for lid, sign in (("lid_up", 1), ("lid_low", -1)):
            c0 = eye(s)
            outer = lambda p: np.linalg.norm(p - c0, axis=1) - (EYE_R + .0135)
            inner = lambda p: np.linalg.norm(p - c0, axis=1) - (EYE_R + .0065)
            half = lambda p, sg=sign: -(p[:, 2] - c0[2]) * sg
            shell = lambda p: -smin(-np.maximum(outer(p), -inner(p)), -half(p), .006)
            h = EYE_R + .03
            p, f = polygonize(shell, c0 - h, c0 + h, .0042)
            edge = 1 - step(np.abs(p[:, 2] - c0[2]), .010, .022)
            c = mix(np.tile(FUR * .75, (len(p), 1)), DARK, edge)
            ob = add_mesh(col, rig, f"{lid}.{n}", p, f, m["skin"], {f"{lid}.{n}": 1}, c,
                          {"fur_density": (1 - edge) * (outer(p) > -.002), "fur_length": 1})
            add_fur(ob, m["fur"], 700, .009, 14, (0, 0, -.8), radius=.0008)


def build_brows(col, rig, m):
    for n, s in SIDES:
        pts = [(.09 * s, -.342, 1.424), (.155 * s, -.325, 1.447), (.228 * s, -.272, 1.424)]
        f = union(.02, capsule(pts[0], pts[1], .010, .012), capsule(pts[1], pts[2], .012, .005))
        c0 = v(*pts[1])
        p, q = polygonize(f, c0 - v(.12, .06, .08), c0 + v(.12, .11, .06), .005)
        ob = add_mesh(col, rig, "Brow." + n, p, q, m["skin"], {f"brow.{n}": 1},
                      np.tile(DARK, (len(p), 1)), {"fur_density": 1, "fur_length": 1})
        add_fur(ob, m["fur"], 420, .015, 14, (.9 * s, 0, .2))


def build_whiskers(col, rig, m):
    vs, fs, k = [], [], 0
    for _, s in SIDES:
        for i in range(4):
            t = np.linspace(0, 1, 12)[:, None]
            a = v((.10 + .012 * (i % 2)) * s, -.395 + .012 * (i % 2), 1.075 - .016 * i)
            d = v(.27 * s, -.03, .055 - .035 * i)
            pts = a + d * t + v(0, .03, -.06) * t ** 2
            p, f = tube(pts, .0017 * (1 - .8 * t[:, 0]), 6)
            vs.append(p)
            fs += [tuple(i0 + k for i0 in q) for q in f]
            k += len(p)
    add_mesh(col, rig, "Whiskers", np.vstack(vs), np.array(fs, dtype=object), m["teeth"], {"head": 1})


def finger_bones():
    """Four stubby fingers: thumb, then three from the thumb side outwards."""
    out = []
    for off, base, tip in ((.05, .035, None), (.043, .105, .165), (0, .118, .185), (-.043, .105, .165)):
        a = WRIST + ARM * base + SIDE * off
        b = a + ARM * .035 + SIDE * .06 if tip is None else WRIST + ARM * tip + SIDE * off * 1.35
        out.append((a, b))
    return out


def build_hand(col, rig, m, n, s):
    palm = ellipsoid((0, 0, 0), (.078, .052, .078))
    centre = WRIST + ARM * .07
    fb = finger_bones()
    pads = [ellipsoid(centre + v(0, -.047, 0) - ARM * .012, (.036, .016, .03))]
    pads += [ellipsoid(b + v(0, -.027, 0), (.018, .013, .018)) for a, b in fb]
    base = union(.03, lambda p: palm(p - centre), capsule(WRIST - ARM * .07, centre, .052))
    fingers = [capsule(a - ARM * .02, b, .031, .034) for a, b in fb]

    def hand(p):
        d = base(p)
        fd = np.min([f(p) for f in fingers], axis=0)
        return smin(smin(d, fd, .022), np.min([f(p) for f in pads], axis=0), .006)
    p, q = polygonize(hand, centre - .19, centre + .19, .0055)
    pad = np.min([f(p) for f in pads], axis=0)
    is_pad = 1 - step(pad, .001, .006)
    c = mix(np.tile(WHITE * .92, (len(p), 1)), FUR, step(p[:, 1], -.06, .03) * .8)
    c = mix(c, DARK * 1.5, spots(p, p[:, 1] > -.02, .016, .042, 11, ring=False) * .85)
    c = mix(c, PINK, is_pad)
    q = q if s > 0 else q[:, ::-1]
    p = p * v(s, 1, 1)
    w = bone_weights(rig, p, [f"hand.{n}"] + [f"finger{i}.{n}" for i in range(4)], 6)
    ob = add_mesh(col, rig, "Hand." + n, p, q, m["skin"], w, c,
                  {"fur_density": (1 - step(is_pad, 0, .3)) * ((p * v(s, 1, 1) - WRIST) @ ARM > -.005), "fur_length": .75})
    add_fur(ob, m["fur"], 2200, .02, 18, (.4 * s, 0, -.4), radius=.0009)


def build_legs(col, rig, m):
    for n, s in SIDES:
        toes = [capsule((x * s, -.13, .055), (x * 1.0 * s, -.205, .048), .046, .044)
                for x in (.085, .148, .211)]
        f = union(.05, capsule((.115 * s, 0, .36), (.135 * s, 0, .10), .088, .082),
                  ellipsoid((.148 * s, -.07, .062), (.103, .145, .075)))
        g = union(.02, f, *toes)
        foot = cut(.012, g, lambda p: p[:, 2] - .004)
        p, q = polygonize(foot, (.14 * s - .15, -.29, -.02), (.14 * s + .15, .13, .40), .0085)
        z = p[:, 2]
        c = mix(np.tile(FUR, (len(p), 1)), WHITE, 1 - step(z, .06, .16))
        c = mix(c, DARK * 1.5, spots(p, z > .07, .021, .055, 21 + s, ring=False) * .85)
        w = bone_weights(rig, p, [f"thigh.{n}", f"shin.{n}", f"foot.{n}"])
        ob = add_mesh(col, rig, "Leg." + n, p, q, m["skin"], w, c,
                      {"fur_density": step(z, .008, .02) * (z < .208), "fur_length": .4 + .6 * step(z, .06, .15)})
        add_fur(ob, m["fur"], 3500, .03, 20, (0, -.1, -.5))


def build_tail(col, rig, m):
    r = [.052, .06, .066, .07, .072, .062]
    f = union(.03, *[capsule(TAIL[i], TAIL[i + 1], r[i], r[i + 1]) for i in range(5)])
    p, q = polygonize(f, (-.1, .08, .14), (.66, .53, .88), .0095)
    seg = [np.linalg.norm(TAIL[i + 1] - TAIL[i]) for i in range(5)]
    best, along = np.full(len(p), 9.), np.zeros(len(p))
    for i in range(5):
        a, d = TAIL[i], TAIL[i + 1] - TAIL[i]
        t = np.clip((p - a) @ d / (d @ d), 0, 1)
        dist = np.linalg.norm(p - a - t[:, None] * d, axis=1)
        near = dist < best
        best[near], along[near] = dist[near], (sum(seg[:i]) + t * seg[i])[near]
    rings = step(np.sin(along * 48), .15, .6)
    c = mix(np.tile(FUR * 1.1, (len(p), 1)), DARK * 1.3, np.maximum(rings, step(along, .93, .97)) * .9)
    w = bone_weights(rig, p, [f"tail{i}" for i in range(5)])
    ob = add_mesh(col, rig, "Tail", p, q, m["skin"], w, c, {"fur_density": 1, "fur_length": 1})
    add_fur(ob, m["fur"], 6000, .05, 24, (0, 0, .25))


def build_clothes(col, rig, m):
    arms = [f"{b}.{n}" for b in ("upper_arm", "forearm") for n, _ in SIDES]
    body = union(.10, ellipsoid((0, .0, .66), (.215, .175, .22)),
                 ellipsoid((0, -.015, .52), (.25, .205, .16)))

    def sleeve_shape(p, s):
        a, b, c = (v(*mirror(x, s)) for x in (SHOULDER, ELBOW, WRIST))
        return smin(capsule(a, b, .092, .086)(p), capsule(b, c, .086, .080)(p), .03)

    def cloth(p):
        d = body(p)
        for _, s in SIDES:
            a, c = v(*mirror(SHOULDER, s)), v(*mirror(WRIST, s))
            sleeve = sleeve_shape(p, s)
            axis = (c - a) / np.linalg.norm(c - a)
            t = (p - a) @ axis                      # soft folds along the sleeve
            fold = (np.sin(t * 62 + 2.5 * np.sin(p[:, 1] * 24 + t * 9) + p[:, 2] * 14)
                    + .6 * np.sin(t * 121 + 3 * np.sin(p[:, 1] * 31 + 1)))
            sleeve = sleeve + .0026 * fold * step(t, .08, .18)
            sleeve = -smin(-sleeve, np.linalg.norm(c - a) - .012 - t, .01)
            d = smin(d, sleeve, .05)
        x, y, z = p.T
        low = 1 - step(z, .44, .62)                 # fabric gathering over the hem
        d = d + .005 * np.sin(np.arctan2(x, -y) * 9 + 3 * np.sin(z * 25)) * low
        hood = np.maximum(ellipsoid((0, .19, .80), (.2, .105, .16))(p),
                          -ellipsoid((0, .13, .93), (.13, .09, .12))(p))
        d = smin(d, hood, .035)
        d = smin(d, torus((0, .015, .862), .185, .165, .05, .22)(p), .018)
        d = -smin(-d, z - .42, .02)
        # kangaroo pocket: a raised panel on the belly
        panel = np.maximum.reduce([np.abs(x) - (.135 - .55 * np.clip(z - .52, 0, 1)),
                                   z - .615, .455 - z, y + .02])
        pocket = -smin(-(body(p) - .013), -panel, .012)
        return smin(d, pocket, .004)
    p, q = polygonize(cloth, (-.70, -.27, .33), (.70, .33, .98), .0095)
    w = bone_weights(rig, p, ["spine", "chest", "hips"] + arms, 4)
    # keep the torso out of the arm bones' reach and vice versa
    on_arm = np.minimum(sleeve_shape(p, 1), sleeve_shape(p, -1))
    reach = step(body(p) - on_arm, -.055, .075)
    for k in w:
        w[k] = w[k] * (reach if "arm" in k else 1 - reach)
        if k.endswith(".L"):
            w[k] = w[k] * (p[:, 0] > 0)
        elif k.endswith(".R"):
            w[k] = w[k] * (p[:, 0] < 0)
    tot = np.maximum(sum(w.values()), 1e-6)
    add_mesh(col, rig, "Hoodie", p, q, m["hoodie"], {k: x / tot for k, x in w.items()})

    # ribbed hem and cuffs
    def hem(p):
        x, y, z = p.T
        r = np.abs(np.sqrt((x / .236) ** 2 + ((y + .012) / .192) ** 2) - 1) * .2
        q = np.stack([r - .006, np.abs(z - .418) - .020], 1)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - .010
    p, q = polygonize(hem, (-.29, -.25, .38), (.29, .22, .47), .007)
    add_mesh(col, rig, "Hem", p, q, m["rib"], bone_weights(rig, p, ["hips", "spine"]))
    for n, s in SIDES:
        a, b = (v(*mirror(WRIST + ARM * t, s)) for t in (-.025, .012))
        d = (b - a) / np.linalg.norm(b - a)

        def cuff(p):
            t = (p - a) @ d
            r = np.linalg.norm(p - a - t[:, None] * d, axis=1)
            q = np.stack([r - .072, np.abs(t - .018) - .020], 1)
            return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - .014
        p, q = polygonize(cuff, np.minimum(a, b) - .1, np.maximum(a, b) + .1, .006)
        add_mesh(col, rig, "Cuff." + n, p, q, m["rib"], {f"forearm.{n}": 1})
        # drawstrings
        t = np.linspace(0, 1, 14)[:, None]
        pts = v(.055 * s, -.192, .825) + v(.012 * s, -.012, -.15) * t + v(0, -.03, 0) * np.sin(np.pi * t)
        p, f = tube(pts, np.where(t[:, 0] > .86, .0095, .0062), 10)
        add_mesh(col, rig, "String." + n, p, f, m["rib"], {"chest": 1})

    def shorts(p):
        x, y, z = p.T
        d = ellipsoid((0, -.008, .40), (.232, .186, .12))(p)
        for _, s in SIDES:
            d = smin(d, capsule((.115 * s, 0, .38), (.13 * s, -.004, .2), .115, .118)(p), .035)
        d = d + .003 * np.sin(z * 90 + 3 * np.sin(x * 20) + y * 25) * (1 - step(z, .3, .4))
        d = -smin(-d, z - .215, .012)
        return d
    p, q = polygonize(shorts, (-.29, -.21, .18), (.29, .21, .5), .009)
    w = bone_weights(rig, p, ["hips", "thigh.L", "thigh.R"], 4)
    add_mesh(col, rig, "Shorts", p, q, m["shorts"], w)


def build(collection=None):
    """Create the character and return its armature object."""
    col = bpy.data.collections.new(NAME)
    (collection or bpy.context.scene.collection).children.link(col)
    m = {
        "skin": material("Skin", FUR, .7, attr=True),
        "fur": material("Fur", FUR, .55, attr=True),
        "eye": material("Eye", (.9, .9, .9), .35, attr=True),
        "cornea": cornea_material(),
        "nose": material("Nose", (.42, .09, .10), .28, coat=.6, sss=.2),
        "tongue": material("Tongue", (.72, .13, .15), .35, coat=.3, sss=.3),
        "teeth": material("Teeth", (.92, .89, .82), .25, coat=.4),
        "hoodie": material("Hoodie", TEAL, .85, sheen=.35, bump=("knit", 260, .0025)),
        "rib": material("Rib", GOLD, .8, sheen=.3, bump=("rib", 26, .003)),
        "shorts": material("Shorts", NAVY, .8, sheen=.3, bump=("knit", 330, .002)),
    }
    rig = build_rig(col)
    build_head(col, rig, m)
    build_eyes(col, rig, m)
    build_brows(col, rig, m)
    build_whiskers(col, rig, m)
    for n, s in SIDES:
        build_hand(col, rig, m, n, s)
    build_legs(col, rig, m)
    build_tail(col, rig, m)
    build_clothes(col, rig, m)
    return rig
