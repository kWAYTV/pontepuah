"""The 16th-century fountain in the gardens of A Ferraría: a round pool, two bowls and a carved spire."""
from math import cos, pi, sin

from monuments.bronze import MOSS, STONE, STONE_PALE
from monuments.spot import Spot
from monuments.stonework import basin, bowl, jet, tapered
from shapes.clay import lump, melt
from shapes.limbs import limb
from shapes.model import Model
from shapes.patina import aged
from shapes.solids import box, ellipsoid, lathe

SPOT = Spot(42.431304, -8.643677, 90, 4.6, 6.3)


def build():
    stone, water = Model(), Model()
    lathe(stone, [(4.6, -0.4), (4.6, 0.16), (4.15, 0.16), (4.15, 0.34), (3.4, 0.34)], 32, STONE)
    pool = stone.at(0, 0, 0.34)
    basin(pool, 3.35, 0.85, 0.3, water.at(0, 0, 0.34), STONE, sides=32)
    for i in range(8):
        pilaster = pool.at(0, 0, 0, 45 * i + 22.5)
        box(pilaster, (3.2, -0.24, 0), (3.47, 0.24, 0.8), STONE_PALE)
    pedestal(stone)
    lathe(stone, [(0.24, 1.75), (0.34, 1.8), (0.36, 1.86), (0.24, 1.93), (0.22, 2.0), (0.33, 2.25), (0.34, 2.42), (0.25, 2.7), (0.19, 2.92), (0.26, 2.98), (0.26, 3.06)], 16, STONE)
    bowl(stone, 3.55, 1.28, 0.52, 0.26, STONE, 24, water)
    lathe(stone, [(0.24, 3.3), (0.27, 3.5), (0.2, 3.58), (0.17, 3.75), (0.24, 3.98), (0.2, 4.15), (0.15, 4.28), (0.2, 4.33)], 14, STONE)
    bowl(stone, 4.62, 0.66, 0.34, 0.2, STONE, 20, water)
    spire(stone)
    spouts(stone, water)
    return {"fonte-ferraria": aged(stone, 0.9, 0.75, MOSS, 0.5, 0.16), "water": water}


def pedestal(stone):
    tapered(stone, [(0.62, 0.4), (0.62, 1.0), (0.52, 1.06), (0.44, 1.1), (0.44, 1.55), (0.52, 1.62), (0.54, 1.7), (0.4, 1.76)], STONE)
    for i in range(4):
        side = stone.at(0, 0, 0, 90 * i)
        side.face([(0.445, -0.3, 1.17), (0.445, 0.3, 1.17), (0.445, 0.3, 1.49), (0.445, -0.3, 1.49)], STONE_PALE)


def spire(stone):
    """Four lions under a tapering drum with a band of reliefs."""
    clay = lump()
    lathe(clay, [(0, 4.42), (0.2, 4.42), (0.27, 4.6), (0.3, 4.95), (0.27, 5.0), (0.29, 5.04), (0.27, 5.08), (0.235, 5.36), (0.25, 5.38), (0.25, 5.43), (0.2, 5.45), (0.13, 5.85), (0.09, 6.02), (0.1, 6.05), (0.07, 6.09), (0, 6.09)], 20, STONE)
    for i in range(4):
        a = pi / 4 + i * pi / 2
        face = clay.at(0, 0, 0, 45 + 90 * i)
        ellipsoid(face, (0.31, 0, 4.86), (0.1, 0.09, 0.11), STONE, rings=8, sides=10)
        ellipsoid(face, (0.39, 0, 4.82), (0.06, 0.055, 0.05), STONE, rings=6, sides=8)
        for side in (-1, 1):
            ellipsoid(face, (0.33, side * 0.075, 4.92), (0.05, 0.03, 0.04), STONE, rings=5, sides=6)
            limb(face, [((0.29, side * 0.08, 4.75), 0.05, 0.05), ((0.33, side * 0.06, 4.55), 0.04, 0.04)], STONE, sides=6)
    for i in range(9):
        a = 2 * pi * i / 9
        ellipsoid(clay, (0.255 * cos(a), 0.255 * sin(a), 5.22 + 0.04 * (-1) ** i), (0.05, 0.05, 0.08), STONE, rings=6, sides=8)
    ellipsoid(clay, (0, 0, 6.17), (0.09, 0.09, 0.1), STONE, rings=8, sides=10)
    melt(stone, clay, 0.018, 1700, soften=1)


def spouts(stone, water):
    for i in range(8):
        turn = pi / 4 * i
        x, y = 1.27 * cos(turn), 1.27 * sin(turn)
        ellipsoid(stone, (x, y, 3.42), (0.1, 0.1, 0.11), STONE, rings=5, sides=7)
        jet(water, (x * 1.05, y * 1.05, 3.4), 0.32, 2.45, 0.014, turn)
    for i in range(4):
        turn = pi / 4 + pi / 2 * i
        jet(water, (0.44 * cos(turn), 0.44 * sin(turn), 4.82), 0.12, 0.25, 0.01, turn)
        turn += pi / 4
        x, y = 0.64 * cos(turn), 0.64 * sin(turn)
        jet(water, (x, y, 4.55), 0.25, 1.0, 0.011, turn)
