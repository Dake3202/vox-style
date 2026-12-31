"""Night meadow: dark uneven ground and bent, frosted grass blades (Blender objects)."""
import numpy as np
from rigs.kit import K, material, mesh, strands


def height(x, y): return .05 * np.sin(x * 1.3 + 1) * np.cos(y * .9) + .03 * np.sin(x * 3.1 + y * 2)


def make(z, x0, x1, bands, seed=4):
    """bands: (y0, y1, blades, length, thickness)."""
    rng = np.random.default_rng(seed)
    xs, ys = np.linspace(x0, x1, 120), np.linspace(-6, 7, 90)
    X, Y = np.meshgrid(xs, ys)
    v = np.stack([X, Y, height(X, Y) + z], -1).reshape(-1, 3)
    n = len(xs)
    f = np.array([(i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j) for i in range(len(ys) - 1) for j in range(n - 1)])
    mesh('ground', v, f, material('soil', (.010, .022, .023), .95, spec=.05), None)
    s = np.linspace(0, 1, K)[None, :, None]
    for y0, y1, count, length, thick in bands:
        x, y = rng.uniform(x0, x1, count), rng.uniform(y0, y1, count)
        root = np.stack([x, y, height(x, y) + z - .02], 1)
        L = length * rng.uniform(.45, 1.2, count)[:, None]
        lean = rng.normal(0, .45, (count, 2)); lean[:, 0] += .25
        up = np.concatenate([lean * .45, np.ones((count, 1))], 1); bend = np.concatenate([lean, -.55 * np.ones((count, 1))], 1)
        P = root[:, None] + L[:, None] * (up[:, None] * s + bend[:, None] * s ** 2 * .7)
        shade = rng.uniform(.5, 1.2, (count, 1))
        strands('grass', dict(P=P.astype('f'), base=np.array([.005, .022, .024]) * shade, tip=np.array([.022, .078, .086]) * shade), None, thick)
