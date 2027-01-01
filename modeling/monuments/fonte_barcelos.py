"""The fountain of the Praza de Barcelos: a wide round pool of pale stone, a carved pillar and a bowl that spills over its rim."""
from math import cos, pi, sin

from monuments.bronze import MOSS
from monuments.spot import Spot
from monuments.stonework import SPRAY, WATER, jet, tapered
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import box, lathe

SPOT = Spot(42.430981, -8.640277, 90, 2.9, 4.4)
STONE, PALE, CARVED = srgb("b3a78c"), srgb("c8bfa8"), srgb("6f6450")
SIDES = 12
SPOUTS = 8


def build():
    stone, water = Model(), Model()
    lathe(stone, [(3.35, -0.4), (3.35, 0.1), (3.0, 0.1), (3.0, 0.22), (2.55, 0.22)], 28, STONE)
    lathe(stone, [(2.5, 0.2), (2.5, 0.66), (2.64, 0.68), (2.64, 0.9), (2.24, 0.9), (2.24, 0.4), (0, 0.4)], SIDES, PALE)
    lathe(water, [(2.25, 0.78), (0, 0.78)], SIDES, WATER)
    pillar(stone)
    lathe(stone, [(0.3, 2.72), (0.62, 2.84), (1.0, 2.98), (1.06, 3.0), (1.06, 3.16), (0.92, 3.16), (0.84, 3.06), (0, 3.02)], 8, PALE)
    lathe(water, [(0.9, 3.13), (0, 3.13)], 8, WATER)
    lathe(stone, [(0.1, 3.02), (0.1, 3.3), (0, 3.3)], 8, STONE)
    limb(water, [((0, 0, 3.28), 0.03, 0.03), ((0, 0, 3.8), 0.06, 0.06), ((0, 0, 4.2), 0.07, 0.07), ((0, 0, 4.4), 0.02, 0.02)], SPRAY, sides=6)
    for i in range(SPOUTS):
        turn = pi * (2 * i + 1) / SPOUTS
        jet(water, (1.02 * cos(turn), 1.02 * sin(turn), 3.13), 0.55, 2.33, 0.016, turn)
    return {"fonte-barcelos": aged(stone, 0.9, 0.7, MOSS, 0.35, 0.14), "water": water}


def pillar(stone):
    tapered(stone, [(0.34, 0.4), (0.34, 1.05), (0.27, 1.1), (0.25, 1.14), (0.23, 2.3)], PALE)
    tapered(stone, [(0.31, 2.3), (0.33, 2.36), (0.31, 2.42), (0.25, 2.46), (0.3, 2.7), (0.3, 2.74)], STONE)
    for side in range(4):
        face = stone.at(0, 0, 0, side * 90)
        for i, (v, width) in enumerate(((1.3, 0.2), (1.45, 0.08), (1.6, 0.22), (1.75, 0.12), (1.9, 0.2), (2.05, 0.08))):
            shift = 0.05 * (-1) ** i
            box(face, (shift - width / 2, -0.262, v), (shift + width / 2, -0.24, v + 0.05), CARVED)
        box(face, (-0.02, -0.262, 1.28), (0.02, -0.24, 2.15), CARVED)
