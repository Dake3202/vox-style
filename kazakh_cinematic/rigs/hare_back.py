"""Foreground hares of shot 01, seen from behind."""
import numpy as np
from mathutils import Euler, Matrix
from characters import hare
from .kit import *  # noqa: F403


def make(quality=1.):
    R = hare.build(quality)
    hares = {}
    for k, loc, rz, sc in (('hare_l', (-.70, -1.62, -.74), -.80, .82), ('hare_r', (.74, -1.58, -.76), .84, .84)):
        g = add(k, None); g.location, g.scale = loc, (sc,) * 3
        mesh(k, R['body']['v'], R['body']['f'], RSKIN, g); strands(k + 'f', R['body'], g, .0024)
        es = []
        for s in (-1, 1):
            e = add(k + 'ear', None, g); e.location = (s * .085, -.07, .16)
            mesh('hear', R['ear']['v'], R['ear']['f'], RSKIN, e); strands('hearf', R['ear'], e, .0028)
            es.append((e, s))
            c = (s * .184, .117, .063)
            eyeball('heye', c, .056, (s * 1, -.22, .16), 1.0, .40, (.40, .125, .040), (.14, .034, .014), g)
            eyelid(c, .0600, (s * 1, -.38, .02), 1.12, .56, g, tilt=s * .30)
            d = np.array([s * 1, -.30, .30]); ball('glint', np.array(c) + d / np.linalg.norm(d) * .0555, .0046, GLINT, g, seg=16)
        rw = np.random.default_rng(8)
        q = np.linspace(0, 1, K)[:, None]
        hw = np.array([np.array([s * .085, .33, -.075 + rw.uniform(-.03, .02)]) + np.array([s, rw.uniform(-.5, .25), rw.uniform(-.35, .25)]) * rw.uniform(.20, .34) * q
                       + np.array([0, -.05, -.07]) * q ** 2 for s in (-1, 1) for _ in range(9)], 'f')
        strands('hwh', dict(P=hw, base=np.full((18, 3), .10), tip=np.full((18, 3), .45)), g, .0011)
        ball('hnose', (0, .402, -.045), .024, HNOSE, g, (1.1, .6, .75), 20)
        hares[k] = (g, es, rz)

    def apply(p):
        for k, (g, es, rz) in hares.items():
            back, tremble = p[k]
            g.rotation_euler = (.22, 0, rz + tremble)
            for e, s in es:
                lean = Euler((.55 + back * 1.6, s * (.55 + .3 * back), s * -.75)).to_matrix().to_4x4()
                e.matrix_basis = Matrix.Translation((s * .085, -.07, .16)) @ lean @ Matrix.Rotation(s * -.55, 4, 'Z')   # pink side turned to camera

    return apply
