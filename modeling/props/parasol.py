"""A big square parasol for the terraces."""
from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import beam, box, lathe

CANVAS, POLE, BASE = srgb("e6dcc4"), srgb("5d4632"), srgb("6b6d6c")
HALF, EDGE, TIP = 1.45, 2.2, 2.75


def build():
    parasol = Model()
    box(parasol, (-0.3, -0.3, 0), (0.3, 0.3, 0.1), BASE)
    lathe(parasol, [(0.045, 0.1), (0.03, 0.4), (0.03, TIP + 0.08), (0, TIP + 0.12)], 8, POLE)
    rim = [(HALF, -HALF), (HALF, 0), (HALF, HALF), (0, HALF), (-HALF, HALF), (-HALF, 0), (-HALF, -HALF), (0, -HALF)]
    for i, (a, b) in enumerate(zip(rim, [*rim[1:], rim[0]])):
        shade = tuple(c * (1.0 if i % 4 < 2 else 0.94) for c in CANVAS)
        sag = [(*(c * 0.55 for c in p), EDGE + (TIP - EDGE) * 0.38) for p in (a, b)]
        edge = [(*p, EDGE + (0.04 if 0 in p else 0)) for p in (a, b)]
        hem = [(*p, z - 0.16) for (*p, z) in edge]
        for quad in ([edge[0], edge[1], sag[1], sag[0]], [sag[0], sag[1], (0, 0, TIP)], [hem[0], hem[1], edge[1], edge[0]]):
            parasol.face(quad, shade)
            parasol.face(quad[::-1], tuple(c * 0.72 for c in CANVAS))
        beam(parasol, (0, 0, EDGE - 0.12), (a[0] * 0.55, a[1] * 0.55, EDGE + (TIP - EDGE) * 0.36), 0.022, POLE)
    return {"parasol": parasol}
