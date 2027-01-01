"""The bronze bust of Alexandre Bóveda on a tall granite cylinder, with the star and scythe of his party."""
from math import cos, pi, sin

from monuments.bronze import VERDIGRIS
from monuments.spot import Spot
from shapes.clay import lump, melt
from shapes.figure import Head
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import beam, lathe

SPOT = Spot(42.431999, -8.644933, 120, 0.5, 3.6)
GRANITE, METAL = srgb("6c7175"), srgb("3f4340")
TOP = 2.75


def build():
    monument, clay = Model(), lump()
    lathe(monument, [(1.5, -0.2), (1.5, 0.03), (0.36, 0.04)], 28, srgb("7d7c77"))
    lathe(monument, [(0.36, 0.03), (0.36, 1.38), (0.352, 1.385), (0.36, 1.39), (0.36, TOP - 0.02), (0.34, TOP), (0, TOP)], 28, GRANITE)
    chest = [((0, 0, 0), 0.07, 0.06), ((0, 0, 0.12), 0.09, 0.07), ((0.0, 0, 0.26), 0.17, 0.095), ((0, 0, 0.37), 0.25, 0.1), ((-0.01, 0, 0.42), 0.21, 0.095), ((-0.01, 0, 0.47), 0.1, 0.085), ((0, 0, 0.6), 0.072, 0.075)]
    limb(clay, chest, METAL, sides=16, up=(1, 0, 0))
    head = Head(clay, (0.03, 0, 0.67), size=1.25)
    head.face(METAL, neck=(-0.01, 0, 0.45))
    head.hair(METAL, volume=0.98)
    melt(monument.at(0, 0, TOP - 0.02), clay, 0.0075, 3300, soften=1)
    star(monument.at(0.365, 0, 2.2))
    return {"alexandre-boveda": aged(monument, 0.4, 0.7, VERDIGRIS, 0.1)}


def star(place):
    points = [(0.2 * cos(pi / 2 + pi * i / 5), 0.2 * sin(pi / 2 + pi * i / 5)) if i % 2 == 0 else (0.085 * cos(pi / 2 + pi * i / 5), 0.085 * sin(pi / 2 + pi * i / 5)) for i in range(10)]

    def at(p):
        return 0.36 * cos(p[0] / 0.36) - 0.36, p[0], p[1]

    for a, b in zip(points, [*points[1:], points[0]]):
        beam(place, at(a), at(b), 0.028, METAL)
    blade = [(-0.02 + 0.12 * cos(a), 0.0 + 0.1 * sin(a)) for a in (0.6, 1.3, 2.0, 2.8, 3.6)]
    for a, b in zip(blade, blade[1:]):
        beam(place, at(a), at(b), 0.03, METAL)
    beam(place, at((-0.05, 0.03)), at((0.12, -0.12)), 0.045, METAL)
