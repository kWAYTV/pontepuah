"""The fountain of Praza do Peirao (1876): a round pool, a fluted pillar, a wide bowl and a stone boy with a horn."""
from math import cos, pi, sin

from mathutils import Vector

from monuments.bronze import MOSS, STONE, STONE_DARK
from monuments.spot import Spot
from monuments.stonework import basin, bowl, jet, tapered
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, shoulders, torso
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import box, ellipsoid, lathe

SPOT = Spot(42.43479, -8.645758, 0, 3.4, 5.1)
RUSTY = srgb("94694a")


def build():
    stone, water = Model(), Model()
    lathe(stone, [(3.45, -0.3), (3.45, 0.14), (2.8, 0.16)], 28, STONE)
    basin(stone.at(0, 0, 0.14), 2.75, 0.85, 0.28, water.at(0, 0, 0.14), STONE, sides=28)
    pillar(stone)
    bowl(stone, 2.78, 1.05, 0.42, 0.3, RUSTY, 24, water)
    lathe(stone, [(0.22, 2.55), (0.2, 3.0), (0.27, 3.06), (0.34, 3.2), (0.36, 3.36), (0.36, 3.5), (0.3, 3.55), (0.24, 3.72), (0.2, 3.78)], 16, STONE_DARK)
    for i in range(6):
        a = pi / 3 * i
        ellipsoid(stone, (0.36 * cos(a), 0.36 * sin(a), 3.4), (0.085, 0.085, 0.1), STONE_DARK, rings=5, sides=7)
        jet(water, (0.43 * cos(a), 0.43 * sin(a), 3.38), 0.3, 0.66, 0.01, a)
    for i in range(8):
        a = pi / 4 * i + 0.2
        jet(water, (1.04 * cos(a), 1.04 * sin(a), 2.72), 0.25, 1.95, 0.011, a)
    boy(stone.at(0, 0, 3.74))
    return {"fonte-peirao": aged(stone, 0.7, 0.75, MOSS, 0.5, 0.18), "water": water}


def pillar(stone):
    tapered(stone, [(0.62, 0.3), (0.62, 0.95), (0.5, 1.02), (0.5, 1.14), (0.38, 1.2)], RUSTY)
    lathe(stone, [(0.36, 1.2), (0.3, 1.32), (0.29, 2.1), (0.36, 2.18), (0.36, 2.3), (0.28, 2.38)], 16, RUSTY)
    for i in range(12):
        a = 2 * pi * i / 12
        rib = stone.at(0.285 * cos(a), 0.285 * sin(a), 0, 30 * i)
        box(rib, (-0.03, -0.03, 1.34), (0.035, 0.03, 2.1), RUSTY)


def boy(stone):
    clay, neck = lump(), Vector((0, 0, 1.44))
    torso(clay, (0, 0.02, 0.95), neck, STONE, broad=0.95)
    limb(clay, [((0.02, 0, 0.72), 0.19, 0.15), ((0, 0, 0.9), 0.18, 0.13), ((0, 0, 1.0), 0.16, 0.12)], STONE, sides=12, up=(1, 0, 0))
    left, right = shoulders(neck, width=0.165)
    arm(clay, right, (0.2, -0.16, 1.55), (0, -1, 0.1), STONE, STONE, fist=True)
    arm(clay, left, (0.02, 0.24, 1.0), (-0.3, 1, 0.1), STONE, STONE)
    limb(clay, [((0.12, -0.02, 1.58), 0.012, 0.012), ((0.24, -0.16, 1.62), 0.03, 0.03), ((0.3, -0.24, 1.64), 0.055, 0.055)], STONE, sides=8)
    leg(clay, (0, 0.085, 0.92), (0.05, 0.13, 0.08), (1, 0, 0), STONE, STONE, bare=True)
    leg(clay, (0, -0.085, 0.92), (-0.02, -0.1, 0.08), (1, 0, 0), STONE, STONE, bare=True)
    limb(clay, [((-0.12, 0.1, 1.35), 0.08, 0.03), ((-0.16, 0.2, 0.9), 0.16, 0.05), ((-0.1, 0.32, 0.4), 0.12, 0.08), ((0.0, 0.28, 0.1), 0.12, 0.1)], STONE, sides=8, up=(1, 0, 0))
    ellipsoid(clay, (0, 0.04, 0.02), (0.3, 0.32, 0.1), STONE, rings=6, sides=12)
    head = Head(clay, (0.03, 0, 1.61), yaw=-35, size=1.08)
    head.face(STONE, neck=neck)
    head.hair(STONE, volume=1.12)
    melt(stone, clay, 0.012, 1700, soften=1, scale=0.76)
