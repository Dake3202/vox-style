"""End card: Instagram icon on the moon, the handle, and a follow button that gets tapped.

python scripts/endcard.py OUT_DIR [--frames 60]
"""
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

CALL, HANDLE, FOLLOW, DONE = 'Қазір парақшаға тіркел', '@lifeofdake', 'Тіркелу', 'Тіркелдің'
DUR, W, H, TAP = 4.5, 1440, 1080, 2.75
w, h = 960, 720                                     # backdrop size, same as the 3D shots
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
SS = 3


def font(weight, size): return ImageFont.truetype(FONT % weight, size)


def srgb(c): return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], 'f')


def icon(n):
    """Instagram glyph: warm-to-violet rounded square, white camera outline."""
    s = n * SS
    yy, xx = np.mgrid[0:s, 0:s] / s
    r = np.hypot(xx - .28, yy - 1.05)
    stops = [(0, '#FFDD55'), (.12, '#FFDD55'), (.48, '#FF543E'), (.78, '#C837AB'), (1.25, '#7B35D6')]
    rgb = np.stack([np.interp(r, [a for a, _ in stops], [srgb(c)[k] for _, c in stops]) for k in range(3)], -1)
    b = np.clip(1 - np.hypot(xx + .12, yy - .02) / .75, 0, 1)[..., None] ** 1.1
    rgb = rgb * (1 - b) + srgb('#3771F0') * b
    m = Image.new('L', (s, s), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, s - 1, s - 1), .235 * s, 255)
    im = Image.fromarray(rgb.astype('u1')).convert('RGBA'); im.putalpha(m)
    d = ImageDraw.Draw(im); t = int(.068 * s); white = (255, 255, 255, 255)
    d.rounded_rectangle((.19 * s, .19 * s, .81 * s, .81 * s), .185 * s, outline=white, width=t)
    d.ellipse((.335 * s, .335 * s, .665 * s, .665 * s), outline=white, width=t)
    d.ellipse((.632 * s, .294 * s, .706 * s, .368 * s), fill=white)
    return im.resize((n, n), Image.LANCZOS)


def button(label, fill, check):
    bw, bh = 520, 116
    im = Image.new('RGBA', (bw * SS, bh * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, bw * SS - 1, bh * SS - 1), 30 * SS, fill=fill)
    f = font('Bold', 56 * SS); tw = d.textlength(label, f); cx = bw * SS / 2 - (34 * SS if check else 0)
    d.text((cx, bh * SS / 2), label, 'white', f, anchor='mm')
    if check:
        x, y, u = cx + tw / 2 + 24 * SS, bh * SS / 2, SS
        d.line((x, y + 2 * u, x + 15 * u, y + 17 * u, x + 44 * u, y - 17 * u), 'white', 8 * u, joint='curve')
    return im.resize((bw, bh), Image.LANCZOS)


def words(s, weight, size, color):
    f = font(weight, size); im = Image.new('RGBA', (W, size * 2), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((W / 2, size), s, color, f, anchor='mm')
    return im


def paste(im, layer, cx, cy, scale=1., alpha=1.):
    if alpha <= .003:
        return
    l = layer if abs(scale - 1) < 1e-3 else layer.resize((max(int(layer.width * scale), 1), max(int(layer.height * scale), 1)), Image.LANCZOS)
    if alpha < 1:
        l = l.copy(); l.putalpha(l.getchannel('A').point(lambda v: int(v * alpha)))
    im.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))


def view(a, z, dx=0):
    H0, W0 = a.shape[:2]
    off = [(H0 - h / z) / 2, (W0 - w / z) / 2 + dx]
    f = lambda c: affine_transform(c, [1 / z, 1 / z], off, (h, w), order=1, mode='nearest')
    return f(a) if a.ndim == 2 else np.stack([f(a[..., k]) for k in range(a.shape[2])], -1)


def pop(t, at, d=.45):
    """Scale-in with a small overshoot."""
    x = np.clip((t - at) / d, 0, 1)
    return float(1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2)


ap = argparse.ArgumentParser(); ap.add_argument('out'); ap.add_argument('--frames'); a = ap.parse_args()
out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
bg = night.build(w, h, seed=17, moon=(.5, .29), moon_r=.215)
ICON = icon(264)
SHADOW = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); ImageDraw.Draw(SHADOW).rounded_rectangle((68, 80, 332, 344), 62, fill=(8, 10, 12, 190))
SHADOW = Image.fromarray(np.stack([gaussian_filter(np.asarray(SHADOW, 'f')[..., k], 16 if k == 3 else 0) for k in range(4)], -1).astype('u1'))
T1, T2 = words(CALL, 'SemiBold', 60, '#F3E3C3'), words(HANDLE, 'Bold', 118, '#F1BE6C')
B1, B2 = button(FOLLOW, '#0095F6', False), button(DONE, '#2F4A4E', True)
yy = np.mgrid[0:h, 0:w][0]
grad = (yy / h)[..., None]
for n in [int(x) for x in a.frames.split(',')] if a.frames else range(int(DUR * FPS)):
    t = n / FPS; z = 1 + .03 * t / DUR
    img = view(bg['sky'], z)
    for k, s in (('clouds', 4), ('far', 0), ('near', 0)):
        l = view(bg[k], z * (1.03 if k == 'near' else 1), s * t)
        img = l[..., :3] + img * (1 - l[..., 3:])
    f = np.clip((view(bg['mist'][0], 1, 20 * t - 130) - .32) * 1.8, 0, 1)[..., None] * np.clip(grad * 1.8 - .7, 0, 1) * .6
    img = img * (1 - f) + night.lin('#2B5A5E') * f
    img = img * (1 - .70 * np.clip((grad - .50) / .12, 0, 1))              # quiet ground behind the words
    s = np.where(img <= .0031308, img * 12.92, 1.055 * np.maximum(img, 1e-9) ** (1 / 2.4) - .055)
    im = Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype('u1')).resize((W, H), Image.LANCZOS).convert('RGBA')
    k = pop(t, .15); y = .29 * H + 5 * np.sin(t * 2.2)
    if t > .15:
        paste(im, SHADOW, W / 2, y + 8, max(k, .02), min(k, 1)); paste(im, ICON, W / 2, y, max(k, .02))
    paste(im, T1, W / 2, .590 * H + 18 * (1 - ease(t, .4, .9)), 1, ease(t, .4, .9))
    paste(im, T2, W / 2, .695 * H + 18 * (1 - ease(t, .6, 1.1)), 1, ease(t, .6, 1.1))
    press = max(0, 1 - abs(t - TAP) / .13)
    pulse = .025 * np.sin(np.pi * np.clip((t - 1.8) / .5, 0, 1))
    if t > .95:
        kb = pop(t, .95) * (1 - .07 * press + pulse); paste(im, B1 if t < TAP else B2, W / 2, .855 * H, max(kb, .02))
    if TAP < t < TAP + .5:                                                  # ring spreading from the tap
        q = (t - TAP) / .5; r = 60 + 330 * q; ring = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ring).ellipse((W / 2 - r, .855 * H - r * .42, W / 2 + r, .855 * H + r * .42), outline=(255, 255, 255, int(130 * (1 - q))), width=5)
        im.alpha_composite(ring)
    x = np.asarray(im.convert('RGB'), 'f') / 255 * min(ease(t, -.1, .4), 1 - ease(t, DUR - .4, DUR))
    x = x + gaussian_filter(np.random.default_rng(n).normal(0, 1, (H, W)), .8)[..., None] * .008
    Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype('u1')).save(out / f'{n:04}.png')
