"""Rock pillar with broken facets and a grassy top (Blender objects)."""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
from rigs.kit import K, add, bpy, material, mesh, strands


def facets(p, cell, rng, tilt):
    """Offset of the randomly tilted plane belonging to each point's nearest cell: chunky split stone."""
    lo, hi = p.min(0) - cell, p.max(0) + cell
    c = rng.uniform(lo, hi, (int(np.prod((hi - lo) / cell)) + 8, 3))
    i = cKDTree(c).query(p)[1]
    return rng.uniform(-1, 1, len(c))[i] + ((p - c[i]) * rng.normal(0, tilt / cell, (len(c), 3))[i]).sum(1)


def make(center, half, top, depth, seed=1, grass=9000, blade=.26, name='cliff'):
    """Pillar around center (x, y) with half sizes (hx, hy); flat top at z = top, reaching `depth` below it."""
    rng = np.random.default_rng(seed)
    hx, hy = half
    nt, nz, nc = 420, 230, 40
    th = np.linspace(0, 2 * np.pi, nt, endpoint=False)
    c, s = np.cos(th), np.sin(th)
    sq = (np.abs(c) ** 3.2 + np.abs(s) ** 3.2) ** (-1 / 3.2)
    rows = [(1 - .05 * (1 - k) ** 2 + .10 * k ** 2, -depth * k) for k in np.linspace(1, 0, nz)] + [(1 - k, 0) for k in np.linspace(.004, .999, nc)]
    v = np.array([np.stack([hx * sq * c * r, hy * sq * s * r, np.full(nt, z)], -1) for r, z in rows])
    p = v.reshape(-1, 3)
    d = .26 * facets(p * [1, 1, .55], 1.5, rng, .8) + .085 * facets(p, .50, rng, .7) + .030 * facets(p, .15, rng, .8)
    d = gaussian_filter(d.reshape(len(rows), nt), .55, mode=('nearest', 'wrap'))
    out = np.stack([c / hx, s / hy, 0 * c], -1); out /= np.linalg.norm(out, axis=1, keepdims=True)
    side = np.clip(-v[..., 2] / .9, 0, 1) ** .7
    v = v + out[None] * ((np.clip(d, -.45, .45) + .05) * side)[..., None]
    v[..., 2] += np.where(v[..., 2] > -.01, .05 * np.sin(v[..., 0] * 1.7) * np.cos(v[..., 1] * 1.3), 0)
    tone = np.clip(.75 + .5 * d, .35, 1.3)[..., None]
    col = np.array([.085, .092, .090]) * tone * (1 - .80 * np.exp(-side * 5)[..., None])
    n = len(rows); i, j = np.meshgrid(np.arange(n - 1), np.arange(nt), indexing='ij'); j2 = (j + 1) % nt
    f = np.stack([i * nt + j, i * nt + j2, (i + 1) * nt + j2, (i + 1) * nt + j], -1).reshape(-1, 4)
    m = material(name, (1, 1, 1), .82, spec=.25)
    at = m.node_tree.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'col'
    m.node_tree.links.new(at.outputs['Color'], m.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    o = mesh(name, v.reshape(-1, 3), f, m, None); o.location = (*center, top)
    o.data.attributes.new('col', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([col, np.ones((n, nt, 1))], -1).astype('f').ravel())
    if grass:
        a, r = rng.uniform(0, 2 * np.pi, grass), np.sqrt(rng.uniform(0, .97, grass))
        q = (np.abs(np.cos(a)) ** 3.2 + np.abs(np.sin(a)) ** 3.2) ** (-1 / 3.2) * r
        root = np.stack([hx * q * np.cos(a), hy * q * np.sin(a), np.full(grass, -.03)], 1) + [*center, top]
        k = np.linspace(0, 1, K)[None, :, None]
        L = blade * rng.uniform(.4, 1.2, grass)[:, None]; lean = rng.normal(0, .5, (grass, 2))
        up = np.concatenate([lean * .45, np.ones((grass, 1))], 1); bend = np.concatenate([lean, -.55 * np.ones((grass, 1))], 1)
        P = root[:, None] + L[:, None] * (up[:, None] * k + bend[:, None] * k ** 2 * .7)
        sh = rng.uniform(.5, 1.2, (grass, 1))
        strands('grass', dict(P=P.astype('f'), base=np.array([.006, .022, .022]) * sh, tip=np.array([.030, .078, .080]) * sh), None, .011)
    return o


def boulder(center, radii, top, seed=1, name='boulder', flat=.62):
    """Weathered rock with a flattened top at z = top."""
    rng = np.random.default_rng(seed)
    n, m = 200, 320
    a, b = np.meshgrid(np.linspace(.001, np.pi - .001, n), np.linspace(0, 2 * np.pi, m, endpoint=False), indexing='ij')
    u = np.stack([np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)], -1)
    p = u.reshape(-1, 3)
    d = .13 * facets(p, .85, rng, .9) + .035 * facets(p, .30, rng, .8) + .010 * facets(p, .09, rng, .8)
    d = gaussian_filter(np.clip(d, -.35, .30).reshape(n, m), .7, mode=('nearest', 'wrap'))
    v = u * (1 + d)[..., None] * radii
    cap = flat * radii[2]; over = v[..., 2] - cap
    v[..., 2] = np.where(over > 0, cap + .10 * over, v[..., 2])
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); j2 = (j + 1) % m
    f = np.stack([i * m + j, (i + 1) * m + j, (i + 1) * m + j2, i * m + j2], -1).reshape(-1, 4)
    o = mesh(name, v.reshape(-1, 3), f, material(name, (.070, .072, .070), .85, spec=.2), None)
    o.location = (*center, top - cap)
    return o
