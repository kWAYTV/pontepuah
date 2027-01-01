"""Os 36 Xustos, by Fernando Casás: thirty-six dark granite stones that lean among the eucalyptus."""
from math import cos, pi, sin
from random import Random

from mathutils import Matrix, Vector

from monuments.bronze import MOSS
from monuments.spot import Spot
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged

SPOT = Spot(42.442841, -8.634378, 0, 0, 1.3)
DARK, LIGHT = srgb("55585a"), srgb("6d7071")
APART = 4.2


def build():
    stones, chance = Model(), Random(36)
    for i in range(36):
        x = (i % 6 - 2.5) * APART + chance.uniform(-1.2, 1.2)
        y = (i // 6 - 2.5) * APART + chance.uniform(-1.2, 1.2)
        stone(stones.at(x, y, 0, chance.uniform(0, 360)), chance)
    return {"xustos": aged(stones, 0.8, 0.7, MOSS, 0.35, 0.2)}


def stone(place, chance):
    """A split drum with drilled ridges, cut at an angle on top."""
    height, radius = chance.uniform(0.85, 1.25), chance.uniform(0.2, 0.27)
    lean = Matrix.Rotation(chance.uniform(0.05, 0.22), 3, "Y")
    sides = 9
    levels = [-0.45, 0.0, height * 0.33, height * 0.66, height]
    rings = []
    for z in levels:
        ring = []
        for k in range(sides):
            a = 2 * pi * k / sides
            r = radius * (1 + chance.uniform(-0.05, 0.05)) * (1.12 if k % 2 else 0.94)
            cut = 0.1 * cos(a) if z == height else 0
            ring.append(lean @ Vector((r * cos(a) * 0.8, r * sin(a), z + cut)))
        rings.append(ring)
    for lower, upper in zip(rings, rings[1:]):
        for k in range(sides):
            n = (k + 1) % sides
            place.face([lower[k], lower[n], upper[n], upper[k]], LIGHT if k % 2 else DARK)
    place.face(rings[-1], LIGHT)
