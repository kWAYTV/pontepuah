"""A Galician stone cross: stepped base, octagonal shaft, capital and a figure on each side."""
from math import pi

from shapes.model import Model
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT
from shapes.solids import box, ellipsoid, lathe

SHAFT = [(0.2, 1.15), (0.2, 1.3), (0.15, 1.42), (0.125, 3.35), (0.17, 3.4), (0.17, 3.46)]
CAPITAL = [(0.17, 3.46), (0.3, 3.8), (0.34, 3.82), (0.34, 3.92), (0, 3.92)]
STEPS = [(1.1, -0.3, 0.22, GRANITE_DARK), (0.8, 0.22, 0.44, GRANITE), (0.52, 0.44, 0.66, GRANITE), (0.34, 0.66, 1.15, GRANITE_LIGHT)]


def build():
    cross = Model()
    for half, bottom, top, color in STEPS:
        box(cross, (-half, -half, bottom), (half, half, top), color)
    lathe(cross, SHAFT, 8, GRANITE, start=pi / 8)
    lathe(cross, CAPITAL, 4, GRANITE_LIGHT, start=pi / 4)
    box(cross, (-0.09, -0.11, 3.92), (0.09, 0.11, 5.05), GRANITE)
    box(cross, (-0.09, -0.48, 4.5), (0.09, 0.48, 4.7), GRANITE, underside=True)
    christ(cross)
    ellipsoid(cross, (-0.12, 0, 4.25), (0.08, 0.13, 0.32), GRANITE_LIGHT, rings=5, sides=8)
    return {"cruceiro": cross}


def christ(cross):
    ellipsoid(cross, (0.12, 0, 4.42), (0.07, 0.1, 0.24), GRANITE_LIGHT, rings=5, sides=8)
    ellipsoid(cross, (0.14, 0, 4.72), (0.07, 0.065, 0.085), GRANITE_LIGHT, rings=4, sides=6)
    box(cross, (0.09, -0.4, 4.57), (0.14, 0.4, 4.64), GRANITE_LIGHT, underside=True)
    box(cross, (0.09, -0.06, 4.0), (0.16, 0.06, 4.25), GRANITE_LIGHT, underside=True)
