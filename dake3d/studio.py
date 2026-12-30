"""Studio set, camera, lights, Cycles settings and MP4 export."""
import math
import os

import bpy
import numpy as np
from mathutils import Vector


def _mat(name, color, rough=.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    return m


def _light(name, loc, target, energy, size, color):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = energy, size, color
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


def build_set():
    """Seamless curved backdrop, a round stage, lights and world."""
    scene = bpy.context.scene
    prof = [(-9, 0), (2.2, 0)]
    prof += [(2.2 + 1.8 * math.sin(a), 1.8 - 1.8 * math.cos(a)) for a in np.linspace(.1, math.pi / 2, 16)]
    prof += [(4, 9)]
    verts = [(x, y, z) for x in (-12, 12) for y, z in prof]
    n = len(prof)
    me = bpy.data.meshes.new("Backdrop")
    me.from_pydata(verts, [], [(i, i + n, i + n + 1, i + 1) for i in range(n - 1)])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.materials.append(_mat("Backdrop", (.66, .14, .03), .75))
    scene.collection.objects.link(bpy.data.objects.new("Backdrop", me))

    _light("Key", (-2.3, -3.0, 3.1), (0, 0, 1.0), 250, 1.2, (1, .90, .78))
    _light("Fill", (3.0, -2.8, 1.5), (0, 0, .9), 38, 2.6, (.72, .85, 1))
    _light("Rim.L", (2.1, 2.0, 2.7), (0, 0, 1.0), 260, .9, (1, .82, .62))
    _light("Rim.R", (-2.2, 1.9, 2.2), (0, 0, 1.0), 150, .9, (.62, .82, 1))
    _light("BackdropGlow", (0, 1.2, 4.2), (0, 4, 1.4), 90, 2.0, (1, .75, .5))
    w = bpy.data.worlds.new("Studio")
    w.use_nodes = True
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (.55, .62, .80, 1)
    bg.inputs["Strength"].default_value = .2
    scene.world = w


def build_camera(rig):
    scene = bpy.context.scene
    d = bpy.data.cameras.new("Camera")
    cam = bpy.data.objects.new("Camera", d)
    scene.collection.objects.link(cam)
    scene.camera = cam
    d.sensor_fit = "VERTICAL"
    d.sensor_height = 24
    d.lens = 55
    d.dof.use_dof = True
    d.dof.focus_object = rig
    d.dof.focus_subtarget = "eye.L"
    d.dof.aperture_fstop = 2.0
    aim_camera(cam)
    return cam


def aim_camera(cam, loc=(-.32, -5.7, 1.12), target=(-.085, 0, .885)):
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def setup_render(width, height, samples, gpu=True):
    scene = bpy.context.scene
    if "cycles" not in bpy.context.preferences.addons:
        bpy.ops.preferences.addon_enable(module="cycles")
    scene.render.engine = "CYCLES"
    c = scene.cycles
    c.device = "CPU"
    device = "CPU"
    if gpu:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                prefs.compute_device_type = kind
                prefs.get_devices()
            except TypeError:       # not supported by this build of Blender
                continue
            found = [x for x in prefs.devices if x.type == kind]
            if found:
                for x in prefs.devices:
                    x.use = x.type == kind
                c.device, device = "GPU", f"{kind}: {found[0].name}"
                break
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = .02
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces = 5, 2, 3
    c.transparent_max_bounces = 12
    c.sample_clamp_indirect = 4
    c.caustics_reflective = c.caustics_refractive = False
    r = scene.render
    r.use_persistent_data = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = width, height, 100
    r.fps = 30
    scene.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            scene.view_settings.look = look
            break
        except TypeError:
            continue
    return device


def render_png(path):
    r = bpy.context.scene.render
    if hasattr(r.image_settings, "media_type"):   # Blender 5+
        r.image_settings.media_type = "IMAGE"
    r.image_settings.file_format = "PNG"
    r.filepath = path
    bpy.ops.render.render(write_still=True)


def encode_mp4(frames, path, width, height, fps=30):
    """Join PNG frames into an H.264 MP4 with Blender's own encoder."""
    main = bpy.context.window.scene if bpy.context.window else None
    sc = bpy.data.scenes.new("Encode")
    try:
        ed = sc.sequence_editor_create()
        strips = ed.strips if hasattr(ed, "strips") else ed.sequences
        st = strips.new_image("frames", frames[0], 1, 1)
        for f in frames[1:]:
            st.elements.append(os.path.basename(f))
        st.frame_final_duration = len(frames)
        r = sc.render
        sc.frame_start, sc.frame_end = 1, len(frames)
        r.resolution_x, r.resolution_y, r.fps = width, height, fps
        sc.view_settings.view_transform = "Standard"   # frames are already graded
        if hasattr(r.image_settings, "media_type"):
            r.image_settings.media_type = "VIDEO"
        r.image_settings.file_format = "FFMPEG"
        r.ffmpeg.format = "MPEG4"
        r.ffmpeg.codec = "H264"
        r.ffmpeg.constant_rate_factor = "HIGH"
        r.use_file_extension = False
        r.filepath = path
        bpy.ops.render.render(animation=True, scene=sc.name)
    finally:
        if main:
            bpy.context.window.scene = main
        bpy.data.scenes.remove(sc)
