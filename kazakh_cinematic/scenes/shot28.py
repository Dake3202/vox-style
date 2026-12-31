"""Shot 28, 3.6 s: the title, cut into stone and filled with ember light."""
import math
import numpy as np
from .shot01 import FPS, SIZE, blink, ease  # noqa: F401

DUR = 3.6
TITLE = 'АЛЫМ'
FONT = '/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf'
BACKDROP = dict(seed=88, moon=(.10, -.6), moon_r=.13)
MOUTH = [0] * 999


def pose(t):
    return dict(t=t, cam=ease(t, -.3, 3.8), fire=ease(t, .35, 1.5) * (1 + .05 * math.sin(t * 9) + .03 * math.sin(t * 21 + 1)))


def carving(nx, nz, w, h):
    """Depth map of the engraved title: V-cut letters with worn edges."""
    from PIL import Image, ImageDraw, ImageFont
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    im = Image.new('L', (nx, nz), 0); d = ImageDraw.Draw(im)
    size = int(nz * .225); f = ImageFont.truetype(FONT, size)
    gap = size * .07; ws = [d.textlength(c, font=f) for c in TITLE]
    x = (nx - sum(ws) - gap * (len(TITLE) - 1)) / 2
    for c, k in zip(TITLE, ws):
        d.text((x, nz * .5), c, font=f, fill=255, anchor='lm'); x += k + gap
    m = np.asarray(im)[::-1] > 127
    e = distance_transform_edt(m) * w / nx
    return gaussian_filter(np.clip(e / .10, 0, 1), .8)


def stage(quality):
    from environments.cliff import facets
    from scipy.ndimage import gaussian_filter
    from rigs import kit
    rng = np.random.default_rng(6)
    w, h, nx, nz = 8., 6., 1300, 975
    X, Z = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, nz))
    p = np.stack([X.ravel(), 0 * X.ravel(), Z.ravel()], 1)
    d = .11 * facets(p, 1.7, rng, .7) + .05 * facets(p, .55, rng, .7) + .016 * facets(p, .17, rng, .8) + .006 * facets(p, .06, rng, .8)
    d = gaussian_filter(d.reshape(X.shape), 1.6)
    cut = carving(nx, nz, w, h)
    near = gaussian_filter((cut > .02).astype(float), 26)
    d = d * (1 - .80 * np.clip(near * 2.2, 0, 1)) - .16 * cut                  # stone dressed flat around the letters
    v = np.stack([X, -d, Z], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(nz - 1), np.arange(nx - 1), indexing='ij')
    f = np.stack([i * nx + j, i * nx + j + 1, (i + 1) * nx + j + 1, (i + 1) * nx + j], -1).reshape(-1, 4)
    m = kit.material('stone', (.060, .072, .074), .80, spec=.3)
    o = kit.mesh('slab', v, f, m, None)
    o.data.attributes.new('ember', 'FLOAT', 'POINT').data.foreach_set('value', (np.clip(cut, 0, 1) ** .9 * (.72 + 5 * (gaussian_filter(rng.random(X.shape), 7) - .5))).astype('f').ravel())
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    at, mul, ramp = nt.nodes.new('ShaderNodeAttribute'), nt.nodes.new('ShaderNodeMath'), nt.nodes.new('ShaderNodeValToRGB'); at.attribute_name = 'ember'
    mul.operation = 'MULTIPLY'
    e = ramp.color_ramp.elements; e[0].color = (0, 0, 0, 1); e[1].position, e[1].color = 1., (1., .50, .10, 1); q = e.new(.45); q.color = (.62, .13, .014, 1)
    nt.links.new(at.outputs['Fac'], mul.inputs[0]); nt.links.new(mul.outputs[0], ramp.inputs[0]); nt.links.new(ramp.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .85
    kit.lamp('moon', 'AREA', 260, (.55, .80, .90), (-3.4, -1.6, 3.6), (0, 0, 0), .8)
    kit.lamp('warm', 'AREA', 60, (1, .62, .30), (3.6, -1.8, -2.6), (0, 0, 0), .8)
    kit.world((.03, .09, .11), .30)
    drift = kit.mist(-4, 4, -2.6, -.6, [-.5, -.9], .16, (.05, .12, .13))
    cam = kit.camera(50, 8)

    def apply(p):
        mul.inputs[1].default_value = max(p['fire'], 0)
        drift(p['t'] * 2)
        c = p['cam']
        kit.aim(cam, (.25 - .25 * c, -7.4 + .6 * c, .10), (0, 0, 0), (0, 0, 0))

    return apply
