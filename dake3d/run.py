"""DAKE 3D STUDIO, prototype 1: one character, one picture, one wave.

  blender -b -P run.py -- still            high-quality picture  -> output/dake_still.png
  blender -b -P run.py -- video            waving animation      -> output/dake_wave.mp4
  blender -b -P run.py -- blend            editable scene        -> output/dake.blend

Options: --size 1080x1920  --samples 64  --frames 1-105  --out DIR  --cpu
An interrupted video continues from the frames already rendered.
"""
import argparse
import hashlib
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import bpy  # noqa: E402

import animation  # noqa: E402
import bars  # noqa: E402
import studio  # noqa: E402

STILL_FRAME = 50


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(prog="run.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("still", "video", "blend"))
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--samples", type=int)
    ap.add_argument("--frames", help="only render these frames, e.g. 1-50 (no MP4)")
    ap.add_argument("--still-frame", type=int, default=STILL_FRAME)
    ap.add_argument("--out", default=os.path.join(HERE, "output"))
    ap.add_argument("--cpu", action="store_true", help="do not use the graphics card")
    a = ap.parse_args(argv)
    if bpy.app.version < (4, 2, 0):
        sys.exit(f"Blender 4.2 or newer is needed, this is {bpy.app.version_string}")
    w, h = map(int, a.size.lower().split("x"))
    samples = a.samples or (128 if a.what == "still" else 48)
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)

    t = time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig = bars.build()
    studio.build_set()
    cam = studio.build_camera(rig)
    animation.animate_wave(rig)
    animation.animate_camera(cam)
    device = studio.setup_render(w, h, samples, not a.cpu)
    print(f"[DAKE] Blender {bpy.app.version_string}, {device}. Scene built in {time.time() - t:.0f} s", flush=True)
    scene = bpy.context.scene

    if a.what == "blend":
        scene.frame_set(1)
        path = os.path.join(out, "dake.blend")
        bpy.ops.wm.save_as_mainfile(filepath=path)
        print("[DAKE] Saved", path)
        return
    if a.what == "still":
        scene.frame_set(a.still_frame)
        path = os.path.join(out, "dake_still.png")
        studio.render_png(path)
        print(f"[DAKE] Saved {path} after {time.time() - t:.0f} s")
        return

    folder = os.path.join(out, "frames")
    os.makedirs(folder, exist_ok=True)
    # Old frames are only reused when nothing that affects them has changed.
    code = "".join(open(os.path.join(HERE, n), encoding="utf-8").read()
                   for n in ("sdf.py", "bars.py", "studio.py", "animation.py"))
    key = {"size": a.size, "samples": samples, "blender": bpy.app.version_string,
           "code": hashlib.sha256(code.encode()).hexdigest()}
    stamp = os.path.join(folder, "settings.json")
    if not (os.path.exists(stamp) and json.load(open(stamp)) == key):
        for n in os.listdir(folder):
            if n.startswith("frame_") and n.endswith(".png"):
                os.remove(os.path.join(folder, n))
        json.dump(key, open(stamp, "w"))
    first, last = map(int, a.frames.split("-")) if a.frames else (1, animation.WAVE_FRAMES)
    names = [os.path.join(folder, f"frame_{f:04d}.png") for f in range(1, animation.WAVE_FRAMES + 1)]
    for f in range(first, last + 1):
        path = names[f - 1]
        if os.path.exists(path):
            continue
        t0 = time.time()
        scene.frame_set(f)
        tmp = os.path.join(folder, f"part_{os.getpid()}.png")
        studio.render_png(tmp)
        os.replace(tmp, path)
        print(f"[DAKE] Frame {f}/{last}: {time.time() - t0:.1f} s", flush=True)
    if all(map(os.path.exists, names)):
        mp4 = os.path.join(out, "dake_wave.mp4")
        studio.encode_mp4(names, mp4, w, h)
        print("[DAKE] Saved", mp4)


main()
