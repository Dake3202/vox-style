"""End card: moonlit forest with the call to follow the channel.   python scripts/endcard.py OUT_DIR [--frames 60]"""
import argparse
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import affine_transform, gaussian_filter

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from environments import night  # noqa: E402
from scenes.shot01 import FPS, ease  # noqa: E402

CALL, HANDLE = 'Instagram-да тіркел', '@lifeofdake'
DUR, W, H = 4.5, 1440, 1080
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'


def text(s, weight, size, y):
    im = Image.new('L', (W, H), 0)
    ImageDraw.Draw(im).text((W / 2, y), s, 255, ImageFont.truetype(FONT % weight, size), anchor='mm')
    return np.asarray(im, 'f') / 255


def view(a, z, dx=0):
    h, w = a.shape[:2]
    off = [(h - H / z) / 2, (w - W / z) / 2 + dx]
    f = lambda c: affine_transform(c, [1 / z, 1 / z], off, (H, W), order=1, mode='nearest')
    return f(a) if a.ndim == 2 else np.stack([f(a[..., k]) for k in range(a.shape[2])], -1)


ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--frames'); a = ap.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
bg = night.build(W, H, seed=17, moon=(.5, .30), moon_r=.19)
call, handle = text(CALL, 'SemiBold', 66, H * .635), text(HANDLE, 'Bold', 138, H * .755)
glow = gaussian_filter(handle, 26)
cream, amber = night.lin('#F3E3C3'), night.lin('#E9B45F')
yy, xx = np.mgrid[0:H, 0:W]
grad = (yy / H)[..., None]
for n in [int(x) for x in a.frames.split(',')] if a.frames else range(int(DUR * FPS)):
    t = n / FPS; z = 1 + .035 * t / DUR
    img = view(bg['sky'], z)
    for k, s in (('clouds', 6), ('far', 0), ('near', 0)):
        l = view(bg[k], z * (1.03 if k == 'near' else 1), s * t)
        img = l[..., :3] + img * (1 - l[..., 3:])
    m = view(bg['mist'][0], 1, 30 * t - 200)
    f = np.clip((m - .32) * 1.8, 0, 1)[..., None] * np.clip(grad * 1.8 - .7, 0, 1) * .6
    img = img * (1 - f) + night.lin('#2B5A5E') * f
    img = img * (1 - .72 * np.exp(-((grad - .70) / .19) ** 2))          # quiet band behind the words
    k1, k2 = ease(t, .25, .9), ease(t, .6, 1.3)
    img = img + (glow * k2 * (.30 + .06 * np.sin(t * 3)))[..., None] * amber
    img = img * (1 - (call * k1)[..., None]) + cream * (call * k1)[..., None]
    img = img * (1 - (handle * k2)[..., None]) + amber * (handle * k2)[..., None]
    img = img * min(ease(t, -.1, .5), 1 - ease(t, DUR - .5, DUR))
    s = np.where(img <= .0031308, img * 12.92, 1.055 * np.maximum(img, 1e-9) ** (1 / 2.4) - .055)
    s = s + gaussian_filter(np.random.default_rng(n).normal(0, 1, (H, W)), .8)[..., None] * .010
    Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype('u1')).save(out / f'{n:04}.png')
