"""Composite character frames over the forest, add mist, breath, bloom, grade and grain; write graded PNG frames.

python scripts/composite.py CHAR_DIR OUT_DIR [--shot shot01] [--frames 0,24]
"""
import argparse
import importlib
import pathlib
import sys
from concurrent.futures import ProcessPoolExecutor
import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import affine_transform, gaussian_filter

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from environments import night  # noqa: E402

ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('dst'); ap.add_argument('--shot', default='shot01'); ap.add_argument('--frames')
a = ap.parse_args()
shot = importlib.import_module(f'scenes.{a.shot}')

w, h = shot.SIZE
BG = None


def to_lin(c): return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def to_srgb(c): return np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)


def view(layer, z, dx, dy):
    """Crop the frame out of an overscanned layer with sub-pixel pan/zoom."""
    H, W = layer.shape[:2]
    off = [(H - h / z) / 2 + dy, (W - w / z) / 2 + dx]
    if layer.ndim == 2:
        return affine_transform(layer, [1 / z, 1 / z], off, (h, w), order=1, mode='nearest')
    return np.stack([affine_transform(layer[..., k], [1 / z, 1 / z], off, (h, w), order=1, mode='nearest') for k in range(layer.shape[2])], -1)


def over(bg, fg): return fg[..., :3] + bg * (1 - fg[..., 3:])


def puffs(t, p):
    """Breath: soft puffs leave the mouth while the wolf speaks or exhales."""
    out = np.zeros((h, w), 'f')
    yy, xx = np.mgrid[0:h, 0:w].astype('f')
    mx, my = shot.mouth_px(p)
    rng = np.random.default_rng(2)
    drift = getattr(shot, 'BREATH_SIDE', None)      # close three-quarter views: one wide plume towards that side
    for i in range(int(shot.DUR * 6)):
        t0, side, sp, r0 = i / 6 + rng.uniform(0, .1), rng.choice([-1, 1]), rng.uniform(.6, 1.2), rng.uniform(.7, 1.2)
        a = t - t0
        k = shot.MOUTH[min(int(t0 * shot.FPS), len(shot.MOUTH) - 1)]
        if not 0 < a < 1.7 or k < .12:
            continue
        side = getattr(shot, 'BREATH_DIR', side)    # walking in profile: always ahead of the muzzle
        long = .60 if hasattr(shot, 'BREATH_DIR') else 1.
        r = h * (.030 + .075 * a) * r0
        if drift:
            side, r, k = drift, r * 2.2, k * .55
        cx, cy = mx + side * h * (.018 + .16 * a * sp), my + h * (.02 + .02 * a - .06 * a * a)
        out += np.exp(-((((xx - cx) * long) ** 2 + ((yy - cy) * 1.25) ** 2) / (r * r))) * k * (.25 + .75 * long) * np.clip(a * 6, 0, 1) * (1 - a / 1.7) ** 1.4
    return out


def read(src):
    im = Image.open(src).convert('RGBA')
    ch = np.asarray(im if im.size == (w, h) else im.resize((w, h), Image.LANCZOS), 'f') / 255
    return np.concatenate([to_lin(ch[..., :3]) * ch[..., 3:], ch[..., 3:]], -1).astype('f')


def shutter(pre, n, src, turn=.40):
    """Smear the premultiplied layer along its own motion, as a camera shutter open for `turn` of a frame would."""
    eye = lambda q: (np.clip(to_srgb(q[..., :3].mean(-1) + .18 * (1 - q[..., 3])) * 1.8, 0, 1) * 255).astype('u1')
    med = np.stack([cv2.medianBlur(pre[..., k], 5) for k in range(3)], -1)      # single bright specks would be drawn out into dashes
    pre = np.concatenate([np.where((pre[..., :3].max(-1) > 2.2 * med.max(-1) + .012)[..., None] & (pre[..., 3:] > .98), med, pre[..., :3]), pre[..., 3:]], -1).astype('f')
    flow, near = 0, [p for p in (src.with_name(f'{n - 1:04}.png'), src.with_name(f'{n + 1:04}.png')) if p.exists()]
    for p, s in zip(near, [-1, 1] if len(near) == 2 else [1 if n == 0 else -1]):
        d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
        d.setFinestScale(1)
        flow = flow + s * d.calc(eye(pre), eye(read(p)), None) / len(near)
    if not near:
        return pre
    flow = cv2.medianBlur(flow.astype('f'), 5); size = np.hypot(flow[..., 0], flow[..., 1])
    if np.percentile(size, 99.5) < 2.5:
        return pre
    # a moving edge also smears over what lies just outside it: spread the fast motion outwards
    wide = cv2.dilate(size, np.ones((13, 13), 'u1')); k = np.maximum(size, 1e-3) ** 3
    mean = np.stack([cv2.GaussianBlur(flow[..., i] * k, (0, 0), 6) / np.maximum(cv2.GaussianBlur(k, (0, 0), 6), 1e-9) for i in (0, 1)], -1)
    m = np.clip((wide - size) / np.maximum(wide, 1e-3), 0, 1)[..., None] * (wide > 2)[..., None]
    flow = cv2.GaussianBlur((flow * (1 - m) + mean * m).astype('f'), (0, 0), 2)
    size = np.hypot(flow[..., 0], flow[..., 1]); flow *= np.minimum(1, 48 / np.maximum(size, 1e-3))[..., None]
    yy, xx = np.mgrid[0:h, 0:w].astype('f'); out = 0; N = 11
    for s in (np.linspace(-.5, .5, N) * turn).tolist():
        out = out + cv2.remap(pre, xx + s * flow[..., 0], yy + s * flow[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) / N
    return out


def frame(job):
    global BG
    n, src, dst = job
    if BG is None:
        BG = night.build(w, h, **getattr(shot, 'BACKDROP', {}))
    t = n / shot.FPS
    p = shot.pose(t)
    c = p['cam']
    c = c if not hasattr(shot, 'pan') else 0.
    dx = shot.pan(t) if hasattr(shot, 'pan') else 0.
    img = view(BG['sky'], 1 + .015 * c, dx * .12, 0)
    img = over(img, view(BG['clouds'], 1 + .02 * c, 14 * t / 8 * 3 + dx * .15, 0))
    fog = [view(BG['mist'][i], 1, (-1) ** i * (18 + 16 * i) * t - w * .3, 0) for i in range(3)]
    grad = np.linspace(0, 1, h, dtype='f')[:, None]
    teal, pale = (night.lin(c) for c in getattr(shot, 'HAZE', ('#2B5A5E', '#6D8E8C')))
    f1 = (np.clip((fog[0] - .30) * 1.9, 0, 1) * np.clip(grad * 1.7 - .45, 0, 1))[..., None]
    img = over(img, view(BG['far'], 1 + .05 * c, dx * .45, 0))
    img = img * (1 - f1 * .75) + teal * f1 * .75
    img = over(img, view(BG['near'], 1 + .09 * c, dx, 0))
    f2 = (np.clip((fog[1] - .35) * 1.9, 0, 1) * np.clip(grad * 1.6 - .6, 0, 1))[..., None]
    img = img * (1 - f2 * .55) + teal * 1.2 * f2 * .55
    cv2.setNumThreads(1)
    pre = shutter(read(src), n, src); al = pre[..., 3:]               # below: soften sampling speckle on fur edges
    soft = np.stack([gaussian_filter(pre[..., k], .75) for k in range(4)], -1)
    m = np.clip(4 * al * (1 - al) * 1.5, 0, 1)
    m = np.clip(gaussian_filter(m[..., 0], 1.2)[..., None] * 1.6, 0, 1)
    pre = pre * (1 - m) + soft * m
    al = pre[..., 3:]
    rgb = pre[..., :3] / np.maximum(al, 1e-4)
    wrap = np.stack([gaussian_filter(img[..., k], 14) for k in range(3)], -1)   # backlight bleeding over the fur edge
    edge = np.clip(gaussian_filter(1 - al[..., 0], 9), 0, 1)[..., None] * al
    rgb = rgb + wrap * edge * .55
    img = rgb * al + img * (1 - al)
    if hasattr(shot, 'mouth_px'):
        b = (puffs(t, p) * (.45 + 1.1 * fog[2]))[..., None]
        b = np.clip(b * .80, 0, .5)
        img = img * (1 - b) + pale * .85 * b
    if hasattr(shot, 'dust'):
        d = shot.dust(t, w, h)[..., None]
        img = img * (1 - d) + night.lin(getattr(shot, 'DUST', '#8A7452')) * d
    if hasattr(shot, 'shade'):
        img = img * shot.shade(t, w, h)[..., None]
    f3 = (np.clip((fog[2] - .38) * 1.8, 0, 1) * np.clip(grad * 2.0 - 1.15, 0, 1))[..., None]
    img = img * (1 - f3 * .42) + teal * 1.3 * f3 * .42
    bloom = np.stack([gaussian_filter(np.maximum(img[..., k] - .42, 0), 14) for k in range(3)], -1)
    img = img + bloom * .40
    # grade: teal shadows, amber highlights, crushed corners
    L = img @ np.array([.2126, .7152, .0722])
    sh = np.exp(-L * 14)[..., None]
    img = img * (1 + .10 * sh * np.array([-1, .1, .5])) + np.array([.0006, .0024, .0030]) * sh
    yy, xx = np.mgrid[0:h, 0:w]
    vig = 1 - .48 * np.clip(np.hypot((xx - w / 2) / (w * .62), (yy - h / 2) / (h * .66)) - .35, 0, 1) ** 1.5
    img = img * vig[..., None] * (shot.ease(t, -.3, .5) if getattr(shot, 'FADE_IN', False) else 1)
    out = to_srgb(np.clip(img / (1 + img * .10), 0, 1))
    g = np.random.default_rng(n).normal(0, 1, (h, w)); g = gaussian_filter(g, .7)
    out = out + g[..., None] * .011
    Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype('u1')).save(dst)
    return n


if __name__ == '__main__':
    src, dst = pathlib.Path(a.src), pathlib.Path(a.dst); dst.mkdir(parents=True, exist_ok=True)
    ns = [int(x) for x in a.frames.split(',')] if a.frames else sorted(int(p.stem) for p in src.glob('*.png'))
    with ProcessPoolExecutor(4) as ex:
        for _ in ex.map(frame, [(n, src / f'{n:04}.png', dst / f'{n:04}.png') for n in ns]):
            pass
    print('composited', len(ns))
