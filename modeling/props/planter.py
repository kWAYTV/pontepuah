"""A square granite planter with a clipped shrub and flowers."""
from math import cos, pi, sin

from monuments.bronze import MOSS, STONE_PALE
from monuments.stonework import boulder
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import ellipsoid, loft

LEAVES, SOIL = srgb("3f5f2b"), srgb("3b2d20")
FLOWERS = [srgb("c8324a"), srgb("e8c53a"), srgb("d9d3df")]


def build():
    planter = Model()
    levels = [(0, 0.86), (0.05, 0.9), (0.46, 1.0), (0.5, 1.04), (0.58, 1.04), (0.58, 0.88), (0.5, 0.86)]
    loft(planter, [[(x, y, z) for x, y in rectangle(side, side, 0, -side / 2)] for z, side in levels], STONE_PALE)
    planter.face([(x, y, 0.51) for x, y in rectangle(0.88, 0.88, 0, -0.44)], SOIL)
    boulder(planter, [((0, 0, 0.8), (0.33, 0.33, 0.4)), ((0, 0, 1.1), (0.25, 0.25, 0.28))], 260, LEAVES, grain=0.05, rough=0.07, size=0.12)
    for i in range(16):
        a = 2 * pi * i / 16
        reach = 0.36 / max(abs(cos(a)), abs(sin(a)))
        ellipsoid(planter, (reach * cos(a), reach * sin(a), 0.58), (0.055, 0.055, 0.06), FLOWERS[i % 3] if i % 2 else LEAVES, rings=4, sides=6)
    return {"planter": aged(planter, 0.3, 0.7, MOSS, 0.06)}
