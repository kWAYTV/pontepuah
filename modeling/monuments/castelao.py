"""Castelao on his boulder in Avenida de Santa María: the coat opens into the wind and leaves a hole under the arm."""
from monuments.bronze import MOSS, STONE, VERDIGRIS
from monuments.spot import Spot
from monuments.stonework import boulder
from shapes.clay import lump, melt
from shapes.figure import Head
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged

SPOT = Spot(42.432901, -8.647105, 210, 1.5, 4.1)
METAL = srgb("5f7470")
ROCK = 1.95


def build():
    rock, bronze = Model(), Model()
    lumps = [((0.1, 0, 0.7), (0.95, 0.85, 1.15)), ((0.05, 0.05, 1.45), (0.62, 0.55, 0.55)), ((-0.9, 0.05, 0.45), (0.95, 0.7, 0.95)), ((-1.5, 0.1, 0.2), (0.65, 0.6, 0.7))]
    boulder(rock, lumps, 1000, STONE, grain=0.06, rough=0.16, size=0.7)
    figure(bronze.at(0.05, 0, ROCK - 0.12))
    monument = Model()
    monument.faces += aged(rock, 0.9, 0.7, MOSS, 0.4, 0.2).faces
    monument.faces += aged(bronze, 0.5, 0.75, VERDIGRIS, 0.25, 0.12).faces
    return {"castelao": monument}


def figure(bronze):
    """A long coat like a leaf, thin at the feet and full at the hips, blown to his left."""
    clay, top = lump(), lump()
    coat = [((0, -0.02, 0.0), 0.12, 0.1), ((0, 0.0, 0.12), 0.13, 0.12), ((-0.02, 0.06, 0.45), 0.23, 0.15), ((-0.03, 0.09, 0.8), 0.3, 0.17), ((-0.02, 0.05, 1.1), 0.27, 0.16), ((0, -0.04, 1.3), 0.17, 0.12)]
    limb(clay, coat, METAL, sides=16, up=(1, 0, 0))
    limb(clay, [((0.0, -0.13, 0.9), 0.05, 0.09), ((0.0, -0.14, 1.3), 0.055, 0.1), ((0, -0.1, 1.65), 0.09, 0.1), ((0, -0.05, 1.86), 0.09, 0.09), ((0, -0.04, 1.96), 0.055, 0.06)], METAL, sides=12, up=(1, 0, 0))
    limb(clay, [((0, -0.08, 1.85), 0.09, 0.09), ((0, 0.12, 1.8), 0.075, 0.08), ((-0.02, 0.27, 1.62), 0.07, 0.075), ((-0.02, 0.33, 1.4), 0.075, 0.07), ((-0.02, 0.29, 1.2), 0.1, 0.09), ((-0.02, 0.18, 1.02), 0.12, 0.1)], METAL, sides=10)
    limb(clay, [((-0.02, 0.33, 1.42), 0.07, 0.065), ((0.18, 0.17, 1.38), 0.062, 0.06), ((0.27, 0.04, 1.56), 0.055, 0.05), ((0.29, 0.0, 1.66), 0.05, 0.045)], METAL, sides=10)
    limb(clay, [((0.29, 0.0, 1.66), 0.03, 0.03), ((0.3, -0.02, 1.75), 0.046, 0.026), ((0.27, -0.03, 1.83), 0.04, 0.02), ((0.22, -0.03, 1.87), 0.024, 0.014)], METAL, sides=8)
    for i in range(9):
        t = i / 8
        limb(clay, [((0.1, -0.12 + 0.03 * i, 1.25 - 0.05 * i), 0.012, 0.012), ((0.15, -0.1 + 0.05 * i, 0.75 - 0.03 * i), 0.026, 0.022), ((0.1, -0.05 + 0.02 * i, 0.1), 0.012, 0.012)], METAL, sides=5)
        limb(clay, [((-0.12, -0.17 + 0.01 * i, 1.75 - 0.1 * i), 0.018, 0.03), ((-0.2 - 0.05 * (1 - t), -0.24 + 0.02 * i, 1.62 - 0.11 * i), 0.022, 0.03)], METAL, sides=5)
    head = Head(top, (0.05, -0.04, 2.13), pitch=-8, size=1.12)
    head.face(METAL, neck=(0, -0.04, 1.92))
    head.hair(METAL)
    melt(bronze, clay, 0.013, 2300, soften=1, roughness=0.012, rough_size=0.09)
    melt(bronze, top, 0.006, 1000, soften=1)
