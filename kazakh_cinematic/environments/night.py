"""Moonlit forest backdrop, painted procedurally as separate parallax layers (linear RGB, premultiplied alpha)."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, zoom

M = 1.25  # overscan


def lin(h):
    c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def fbm(h, w, rng, base=4, octaves=6, stretch=1.):
    out, amp = np.zeros((h, w)), 1.
    for o in range(octaves):
        n = base * 2 ** o
        gh, gw = max(int(n * h / w * stretch), 1) + 3, n + 3
        g = zoom(rng.random((gh, gw)), (h / (gh - 3) , w / (gw - 3)), order=3 if o < 3 else 1)[:h, :w]
        out += amp * g; amp *= .5
    out -= out.min()
    return out / out.max()


def tree(d, rng, x, y, ang, ln, w, depth, col):
    if depth == 0 or w < .6:
        return
    px, py, seg = x, y, 5
    for _ in range(seg):
        ang += rng.normal(0, .16)
        nx, ny = px + np.cos(ang) * ln / seg, py + np.sin(ang) * ln / seg
        d.line((px, py, nx, ny), fill=col, width=max(int(w), 1))
        d.ellipse((nx - w / 2, ny - w / 2, nx + w / 2, ny + w / 2), fill=col)
        px, py, w = nx, ny, w * .93
    for _ in range(3 if depth > 3 else 2):
        tree(d, rng, px, py, ang + rng.normal(0, .62), ln * rng.uniform(.58, .82), w * rng.uniform(.5, .72), depth - 1, col)


def trees(W, H, rng, specs, blur):
    s = 2
    im = Image.new('L', (W * s, H * s), 0)
    d = ImageDraw.Draw(im)
    for x, y, a, l, w, n in specs:
        tree(d, rng, x * W * s, y * H * s, a, l * H * s, w * H * s, n, 255)
    im = im.resize((W, H), Image.LANCZOS)
    return np.asarray(im.filter(ImageFilter.GaussianBlur(blur)), 'f') / 255


def build(w, h, seed=11, moon=(.715, .33), moon_r=.235, dawn=False):
    """Layers dict; `moon` is in frame coordinates, radius in frame heights."""
    rng = np.random.default_rng(seed)
    W, H = int(w * M), int(h * M)
    yy, xx = np.mgrid[0:H, 0:W].astype('f')
    v = (yy / H)[..., None]
    sky = lin('#07161B') * (1 - v) + lin('#1F4A4C') * v
    if dawn:
        k = np.clip(v / .72, 0, 1)
        sky = np.stack([np.interp(k[..., 0], [0, .40, .72, 1], [lin(c)[i] for c in ('#173842', '#5B6468', '#C98A52', '#F0B062')]) for i in range(3)], -1)
    cx, cy, R = (moon[0] * w + (W - w) / 2), (moon[1] * h + (H - h) / 2), moon_r * h
    r = np.hypot(xx - cx, yy - cy)
    glow = np.exp(-np.maximum(r - R, 0) / min(R * .55, .13 * h))[..., None]
    sky = sky + glow * lin('#A68051') * .42 * min(1, .235 / moon_r) ** 2
    stars = np.zeros((H, W)); k = rng.integers(0, W * H, 260); stars.flat[k] = rng.random(260) ** 3 * 2.2
    sky += gaussian_filter(stars, .65)[..., None] * (v < .55) * (not dawn)
    disc = np.clip((R - r) + .5, 0, 1)
    maria = gaussian_filter(fbm(H, W, rng, 14, 5), 2)
    fine = fbm(H, W, rng, 40, 4)
    m = np.clip(1.22 - .75 * np.clip((maria - .42) * 4, 0, 1) * .75 - .30 * (fine - .5), 0, 2)
    limb = np.sqrt(np.clip(1 - (r / R) ** 2, 0, 1)) ** .25
    moon_rgb = (lin('#FFE2AE' if dawn else '#F0C27C') * (1.5 if dawn else m[..., None])) * (.75 + .25 * limb[..., None])
    sky = sky * (1 - disc[..., None]) + moon_rgb * disc[..., None]
    c = np.clip((fbm(H, W, rng, 4, 6, 2.6) - .47) * 4.2, 0, 1) * np.clip(1.25 - v[..., 0] * .7, 0, 1)
    lit = np.exp(-np.maximum(r - R * .6, 0) / (R * .9))[..., None]
    cloud_rgb = lin('#8A6A5C' if dawn else '#1C3C42') * .8 + lit * lin('#A68051') * .55
    clouds = np.concatenate([cloud_rgb * (c * .72)[..., None], (c * .72)[..., None]], -1)
    up = -np.pi / 2
    far = trees(W, H, rng, [(x, .92, up + rng.normal(0, .12), rng.uniform(.17, .25), rng.uniform(.018, .03), 6) for x in np.linspace(.03, .97, 11)], 2.2)
    near = trees(W, H, rng, [(.02, 1.0, up + .12, .30, .075, 8), (.98, 1.02, up - .14, .32, .07, 8), (.86, 1.0, up + .10, .22, .04, 7)], 1.4)
    fv = np.clip(1.15 - v, .3, 1)
    far_l = np.concatenate([lin('#7A5A48' if dawn else '#17353A') * far[..., None], far[..., None]], -1)
    near_l = np.concatenate([lin('#2A2322' if dawn else '#081418') * near[..., None], near[..., None]], -1)
    mist = np.stack([fbm(H, W * 2, rng, 6, 6, 2.2) for _ in range(3)])
    return dict(sky=sky.astype('f'), clouds=clouds.astype('f'), far=far_l.astype('f'), near=near_l.astype('f'), mist=mist.astype('f'), size=(W, H))
