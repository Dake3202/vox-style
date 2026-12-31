"""Fallen trunk with cracked bark, a gnawed notch and flying wood chips (Blender objects)."""
import numpy as np
from rigs.kit import add, bpy, material, mesh


def trunk(a, b, r, notch=None, seed=6, name='log', snapped=0.):
    """Trunk from a to b; notch = (0..1 along the trunk, depth, width, angle) bares pale wood. Origin at a.
    snapped: length of the splinters where the trunk is torn off at b."""
    rng = np.random.default_rng(seed)
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a); ax = (b - a) / L
    e1 = np.cross(ax, [0, 1., 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
    ns, nt = int(max(L / r * 60, 160)), 260
    s, th = np.meshgrid(np.linspace(0, L, ns), np.linspace(0, 2 * np.pi, nt, endpoint=False), indexing='ij')
    u = s / r
    ph = rng.uniform(0, 6, 8)
    warp = .5 * np.sin(u * .9 + ph[0]) + .3 * np.sin(u * 2.3 + ph[1])
    ridge = np.abs(np.sin(th * 7 + warp * 3 + 1.6 * np.sin(th * 2 + u * 1.1) + 1.1 * np.sin(u * 3.1 + ph[2]))) ** .6 * (.7 + .3 * np.sin(u * 5.3 + 4 * np.sin(th * 3 + ph[3])))
    R = r * (.90 + .12 * ridge + .05 * np.sin(u * .7 + ph[4]) + .03 * np.sin(th * 2 + u * .5) + .007 * rng.normal(0, 1, s.shape))
    bark = np.stack([.030 + .040 * ridge, .019 + .026 * ridge, .013 + .017 * ridge], -1)
    if notch:
        at, depth, width, ang = notch
        d = np.hypot((s - at * L) / width, np.angle(np.exp(1j * (th - ang))) * r / (width * .9))
        k = np.clip(1.15 - d + .10 * np.sin(th * 23 + u * 9), 0, 1); k = k * k * (3 - 2 * k)
        groove = .5 + .5 * np.sin(s / width * 26 + 3 * np.sin(th * 7))
        R = R - k * depth * (.85 + .15 * groove)
        bark = bark * (1 - k[..., None]) + np.array([.42, .235, .105]) * (.7 + .5 * groove[..., None]) * k[..., None]
    if snapped:
        k = np.clip((s - (L - 1.2 * r)) / (1.2 * r), 0, 1)
        teeth = np.abs(np.sin(th * 6.5 + 2 * np.sin(th * 2))) * .6 + np.abs(np.sin(th * 15 + 1)) * .4
        close = np.clip((k - .55) / .45, 0, 1)
        s = s + snapped * teeth * np.sin(np.clip(k / .55, 0, 1) * np.pi / 2) * (1 - 1.5 * close)
        R = R * np.sqrt(np.clip(1 - close ** 2, 0, 1))
        pale = np.clip((k - .30 + .15 * np.sin(th * 11)) * 5, 0, 1)[..., None]
        bark = bark * (1 - pale) + np.array([.42, .235, .105]) * (.55 + .5 * teeth[..., None]) * pale
    v = s[..., None] * ax + R[..., None] * (np.cos(th)[..., None] * e1 + np.sin(th)[..., None] * e2)
    i, j = np.meshgrid(np.arange(ns - 1), np.arange(nt), indexing='ij'); j2 = (j + 1) % nt
    f = np.stack([i * nt + j, i * nt + j2, (i + 1) * nt + j2, (i + 1) * nt + j], -1).reshape(-1, 4)
    m = material(name, (1, 1, 1), .88, spec=.15)
    at_ = m.node_tree.nodes.new('ShaderNodeAttribute'); at_.attribute_name = 'col'
    m.node_tree.links.new(at_.outputs['Color'], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    o = mesh(name, v.reshape(-1, 3), f, m, None); o.location = a
    o.data.attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([bark, np.ones((*s.shape, 1))], -1).astype('f').ravel())
    return o


def chips(origin, bites, n=9, seed=2, size=.035, speed=1.5):
    """Splinters thrown from `origin` at each bite time; returns apply(t)."""
    rng = np.random.default_rng(seed)
    m = material('chip', (.50, .29, .13), .8, spec=.2)
    P = []
    for b in bites:
        for _ in range(n):
            L, w = size * rng.uniform(.6, 1.9), size * rng.uniform(.18, .40)
            v = np.array([[-L, 0, 0], [0, -w, w * .3], [L, 0, 0], [0, w, -w * .2], [0, 0, w * .7]])
            o = mesh('chip', v, np.array([[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [0, 3, 1], [1, 3, 2]]), m, None)
            P.append((o, b + rng.uniform(0, .06), np.array([rng.uniform(-.2, 1.), rng.uniform(-.8, .3), rng.uniform(.5, 1.5)]) * speed, rng.uniform(-14, 14, 3)))

    def apply(t):
        for o, b, vel, spin in P:
            q = t - b
            o.hide_render = not 0 < q < 1.1
            o.location = np.array(origin) + vel * q + np.array([0, 0, -2.6]) * q * q
            o.rotation_euler = spin * q
    return apply
