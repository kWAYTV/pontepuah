"""The cross of As Cinco Rúas (1773): a broad terrace of steps, and Adam, Eve and the serpent carved on the shaft."""
from math import cos, pi, sin

from mathutils import Vector

from monuments.bronze import STONE, STONE_DARK, STONE_PALE
from monuments.spot import Spot
from monuments.stone_cross import capital, christ, cross, finished, virgin
from monuments.stonework import inscription, steps, tapered
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, shoulders, torso
from shapes.limbs import limb
from shapes.model import Model
from shapes.solids import box, ellipsoid

SPOT = Spot(42.433589, -8.646112, 130, 2.9, 8.2)


def build():
    stone = Model()
    top = steps(stone, [2.9, 2.35], 0.42, STONE)
    for i, half in enumerate((1.75, 1.3, 0.92)):
        box(stone, (-half, -half, top + 0.2 * i), (half, half, top + 0.2 * i + 0.2), STONE_PALE if i % 2 else STONE)
    top += 0.6
    tapered(stone, [(0.6, top), (0.6, top + 0.08), (0.48, top + 0.16), (0.42, top + 0.42), (0.46, top + 0.5), (0.36, top + 0.58), (0.36, top + 0.64)], STONE_PALE)
    foot = top + 0.64
    tapered(stone, [(0.2, foot), (0.19, foot + 1.7), (0.23, foot + 1.74), (0.23, foot + 1.84), (0.165, foot + 1.92), (0.15, 6.05), (0.18, 6.1), (0.18, 6.17)], STONE)
    carvings(stone, foot)
    capital(stone, 6.17, 0.28, 0.42)
    arms = cross(stone, 6.59, 1.55, 0.52)
    christ(stone, arms, 0.5, 0.6, 750)
    virgin(stone, 6.61, 0.56, 400)
    return finished("cruceiro-cinco-ruas", stone)


def carvings(stone, foot):
    clay = lump()
    for side in (-1, 1):
        nude(clay.at(0.1, side * 0.27, foot + 0.02, side * 25))
    coil = []
    for i in range(15):
        a = i * 0.95
        coil.append((((0.21 + 0.02 * sin(i)) * cos(a), 0.21 * sin(a), foot + 0.95 + i * 0.075), 0.035, 0.035))
    limb(clay, coil, STONE, sides=6)
    for z, y in ((foot + 0.25, 0.0), (foot + 0.22, 0.1), (foot + 0.22, -0.1)):
        ellipsoid(clay, (0.2, y, z), (0.06, 0.055, 0.09), STONE, rings=6, sides=8)
        ellipsoid(clay, (0.2, y, z + 0.12), (0.045, 0.045, 0.055), STONE, rings=6, sides=8)
    for i in range(6):
        a = i * pi / 3
        ellipsoid(clay, (0.17 * cos(a), 0.17 * sin(a), foot + 2.35 + 0.22 * (i % 3)), (0.05, 0.05, 0.09), STONE, rings=5, sides=7)
    melt(stone, clay, 0.012, 1500, soften=1)
    inscription(stone, lambda u, v: (-0.198 - 0.002, -u, foot + 0.3 + v), 9, 0.3, 1.2, STONE_DARK)


def nude(clay):
    """A figure 1.1 m tall."""
    size = 0.62
    small = lump()
    neck = Vector((0, 0, 1.45))
    torso(small, (0, 0, 0.95), neck, STONE_PALE, broad=0.92)
    for side, shoulder in zip((1, -1), shoulders(neck)):
        arm(small, shoulder, (0.15, side * 0.05, 0.9), (-0.3, side, 0), STONE_PALE, STONE_PALE, bare=True)
        leg(small, (0, side * 0.08, 0.92), (0, side * 0.09, 0.08), (1, 0, 0), STONE_PALE, STONE_PALE, bare=True)
    head = Head(small, (0.03, 0, 1.6))
    head.face(STONE_PALE, neck=neck)
    head.hair(STONE_PALE, back=0.1, volume=1.1)
    for points, color in small.faces:
        clay.face([point * size for point in points], color)
