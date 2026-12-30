"""Lay the Instagram icon, handle and follow button over the finished wolf frames of the end card.

python scripts/endcard.py COMP_DIR OUT_DIR [--frames 60]
"""
import argparse
import pathlib
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scenes.endcard import FPS, TAP, ease  # noqa: E402

HANDLE, FOLLOW, DONE = '@lifeofdake', 'Тіркелу', 'Тіркелдің'
W, H = 1440, 1080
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


def pop(t, at, d=.45):
    """Scale-in with a small overshoot."""
    x = np.clip((t - at) / d, 0, 1)
    return float(1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2)


ap = argparse.ArgumentParser(); ap.add_argument('src'); ap.add_argument('out'); ap.add_argument('--frames'); a = ap.parse_args()
src, out = pathlib.Path(a.src), pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
ICON, T2 = icon(150), words(HANDLE, 'Bold', 104, '#F6C878')
T2 = T2.crop(T2.getbbox())
B1, B2 = button(FOLLOW, '#0095F6', False), button(DONE, '#35545A', True)
gap = 34; left = (W - ICON.width - gap - T2.width) / 2; YR, YB = .762 * H, .912 * H      # icon and handle in one row, button below
dark = np.clip((np.arange(H) / H - .56) / .16, 0, 1); dark = (dark * dark * (3 - 2 * dark))[:, None, None]
for n in [int(x) for x in a.frames.split(',')] if a.frames else sorted(int(p.stem) for p in src.glob('*.png')):
    t = n / FPS
    x = np.asarray(Image.open(src / f'{n:04}.png').resize((W, H), Image.LANCZOS), 'f')
    k = .80                                              # always on: hides where the bust ends
    x = x * (1 - dark * k) + np.array([7, 18, 22]) * dark * k * ease(t, -.3, .5)
    im = Image.fromarray((x + .5).astype('u1')).convert('RGBA')
    if t > .5:
        paste(im, ICON, left + ICON.width / 2, YR, max(pop(t, .5), .02))
    e = ease(t, .75, 1.25)
    paste(im, T2, left + ICON.width + gap + T2.width / 2 + 24 * (1 - e), YR, 1, e)
    press = max(0, 1 - abs(t - TAP) / .13)
    pulse = .03 * np.sin(np.pi * np.clip((t - TAP + .9) / .5, 0, 1))
    if t > 1.1:
        paste(im, B1 if t < TAP else B2, W / 2, YB, max(pop(t, 1.1) * (1 - .07 * press + pulse), .02))
    im.convert('RGB').save(out / f'{n:04}.png')
