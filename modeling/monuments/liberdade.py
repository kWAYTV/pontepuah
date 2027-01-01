"""The monument to peace and liberty: a green bronze woman whose arms are wings, among bushes in a round bed."""
from mathutils import Vector

from monuments.bronze import MOSS, STONE_PALE, VERDIGRIS
from monuments.spot import Spot
from monuments.stonework import boulder
from shapes.clay import lump, melt
from shapes.figure import Head, ring_body, torso
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import ellipsoid, lathe

SPOT = Spot(42.428477, -8.646308, 150, 3.3, 3.4)
METAL = srgb("3f7a68")
LEAVES, DARK_LEAVES, RED_LEAVES, SOIL = srgb("4d6b2c"), srgb("35502a"), srgb("7a3f33"), srgb("4a3a2a")
SCALE = 1.55
BED = 0.55


def build():
    bed, bronze = Model(), Model()
    lathe(bed, [(3.25, -0.3), (3.25, BED), (2.85, BED), (2.85, BED - 0.12), (0, BED + 0.1)], 14, STONE_PALE)
    lathe(bed, [(2.84, BED - 0.1), (0, BED + 0.13)], 14, SOIL)
    bushes(bed)
    figure(bronze.at(0, 0, BED + 0.02))
    monument = Model()
    monument.faces += aged(bed, 0.6, 0.6, MOSS, 0.2).faces
    monument.faces += aged(bronze, 0.6, 0.75, VERDIGRIS, 0.5, 0.16).faces
    return {"liberdade": monument}


def bushes(bed):
    round_ones = [(1.7, 1.2, 0.6, LEAVES), (1.8, -1.0, 0.62, DARK_LEAVES), (0.2, 1.9, 0.7, RED_LEAVES), (0.1, -1.9, 0.68, LEAVES), (-1.6, 0.9, 0.62, DARK_LEAVES), (-1.6, -0.9, 0.6, RED_LEAVES)]
    for x, y, r, color in round_ones:
        boulder(bed, [((x, y, BED + r * 0.6), (r, r, r * 0.82))], 170, color, grain=0.06, rough=0.09, size=0.16, soften=1)


def figure(bronze):
    clay, hips, neck = lump(), Vector((0, 0, 0.98)), Vector((0.02, 0, 1.45))
    skirt = [((0.0, 0, 0.0), 0.33, 0.34), ((0, 0, 0.12), 0.3, 0.31), ((0.03, 0, 0.5), 0.24, 0.23), ((0.0, 0, 0.8), 0.215, 0.18), ((-0.01, 0, 1.0), 0.15, 0.12)]
    ring_body(clay, skirt, METAL)
    limb(clay, [((0, -0.08, 0.86), 0.12, 0.12), ((0.24, -0.1, 0.78), 0.105, 0.11), ((0.26, -0.1, 0.4), 0.1, 0.1), ((0.27, -0.1, 0.02), 0.13, 0.12)], METAL, sides=12)
    torso(clay, hips, neck, METAL, broad=0.8, stout=0.85)
    for side in (-1, 1):
        ellipsoid(clay, (0.1, side * 0.072, 1.27), (0.065, 0.06, 0.06), METAL, rings=8, sides=10)
        wing(clay, side)
    for i in range(7):
        y = -0.26 + i * 0.09
        limb(clay, [((0.08, y * 0.4, 0.9), 0.01, 0.01), ((0.2, y * 0.8, 0.5), 0.02, 0.02), ((0.31, y * 1.15, 0.02), 0.028, 0.028)], METAL, sides=5)
    head = Head(clay, (0.04, 0, 1.64), pitch=8)
    head.face(METAL, neck=neck)
    head.hair(METAL, volume=0.98)
    melt(bronze, clay, 0.013, 3700, soften=1, roughness=0.006, rough_size=0.05, scale=SCALE)


def wing(clay, side):
    """From the shoulder up and outwards, deep in the middle and with a rounded tip."""
    sections = [((0.0, 0.13, 1.37), 0.05, 0.05), ((-0.02, 0.3, 1.36), 0.11, 0.035), ((-0.06, 0.6, 1.42), 0.185, 0.03), ((-0.12, 0.95, 1.55), 0.2, 0.026), ((-0.2, 1.25, 1.72), 0.15, 0.022), ((-0.26, 1.42, 1.85), 0.06, 0.018)]
    limb(clay, [((x, side * y, z), w, d) for (x, y, z), w, d in sections], METAL, sides=10, up=(side, 0, 0))
    for i in range(6):
        drop = -0.13 + i * 0.05
        limb(clay, [((0.03, side * 0.35, 1.37 + drop * 0.5), 0.01, 0.01), ((-0.03, side * 0.7, 1.46 + drop), 0.016, 0.016), ((-0.16, side * 1.2, 1.7 + drop), 0.012, 0.012)], METAL, sides=5)
