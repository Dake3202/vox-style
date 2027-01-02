"""Render the character layer of a shot (RGBA PNG frames) with Blender's Cycles.

python scripts/render_shot.py SHOT OUT_DIR [--frames 0,24,48 | --range A B STEP] [--samples N] [--scale S] [--quality Q] [--blend FILE]
"""
import argparse
import importlib
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

ap = argparse.ArgumentParser()
ap.add_argument('shot')
ap.add_argument('out')
ap.add_argument('--frames')
ap.add_argument('--range', nargs=3, type=int)
ap.add_argument('--samples', type=int, default=18)
ap.add_argument('--scale', type=float, default=1)
ap.add_argument('--quality', type=float, default=1)
ap.add_argument('--blend')
a = ap.parse_args()

shot = importlib.import_module(f'scenes.{a.shot}')
apply = shot.stage(a.quality)
from rigs import kit  # noqa: E402  (Blender starts here)
import bpy  # noqa: E402
from animations.life import live  # noqa: E402

pose = live(shot)

kit.setup_render(shot.SIZE, a.samples, a.scale)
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
    apply(pose(f / shot.FPS)); kit.S.frame_set(f)
    kit.S.render.filepath = str(dst); bpy.ops.render.render(write_still=True)
    print('FRAME', f, round(time.time() - t0, 1), flush=True)
