"""Ravachol, the pharmacist's parrot, on his bent steel perch at the end of Rúa Michelena, by José Luis Penado."""
from math import cos, radians, sin

from mathutils import Vector

from monuments.bronze import MOSS
from monuments.spot import Spot
from shapes.clay import lump, melt
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import ellipsoid, lathe

SPOT = Spot(42.430799, -8.644327, 20, 0.95, 2.85)
PLUMAGE, FEATHER, BEAK, STEEL = srgb("6a4234"), srgb("553429"), srgb("4a302a"), srgb("4b3429")
TILT = radians(46)


def along(forward, up, side=0):
    """Bird space: forward along the back towards the head, up away from the belly."""
    x = 0.42 + forward * cos(TILT) - up * sin(TILT)
    z = 2.28 + forward * sin(TILT) + up * cos(TILT)
    return Vector((x, side, z))


def build():
    statue = Model()
    lathe(statue, [(0.95, 0), (0.93, 0.035), (0.75, 0.085), (0.45, 0.125), (0.13, 0.15), (0, 0.15)], 28, STEEL)
    blade = [((0.0, 0, 0.1), 0.05, 0.11), ((0.0, 0, 0.6), 0.045, 0.1), ((0.05, 0, 1.15), 0.04, 0.09), ((0.17, 0, 1.7), 0.036, 0.075), ((0.36, 0, 2.17), 0.03, 0.055)]
    limb(statue, blade, STEEL, sides=8, up=(1, 0, 0), square=0.6)
    bird = lump()
    ahead = (-sin(TILT), 0, cos(TILT))
    body = [(-0.42, 0.0, 0.06, 0.05), (-0.28, 0.0, 0.11, 0.09), (-0.05, -0.015, 0.17, 0.155), (0.17, -0.01, 0.175, 0.16), (0.36, 0.01, 0.13, 0.12), (0.47, 0.03, 0.1, 0.1), (0.56, 0.035, 0.085, 0.085)]
    limb(bird, [(along(f, u), w, d) for f, u, w, d in body], PLUMAGE, sides=14, up=ahead)
    skull = [((0.42, 0.03), 0.09), ((0.52, 0.045), 0.105), ((0.6, 0.035), 0.1), ((0.67, 0.005), 0.07)]
    limb(bird, [(along(*p), r, r) for p, r in skull], PLUMAGE, sides=14, up=ahead)
    beak = [((0.63, 0.02), 0.06, 0.055), ((0.72, -0.005), 0.05, 0.05), ((0.765, -0.06), 0.032, 0.035), ((0.755, -0.12), 0.012, 0.014)]
    limb(bird, [(along(*p), w, d) for p, w, d in beak], BEAK, sides=10, up=ahead)
    limb(bird, [(along(0.62, -0.05), 0.04, 0.03), (along(0.7, -0.09), 0.025, 0.015)], BEAK, sides=8, up=ahead)
    for side in (-1, 1):
        ellipsoid(bird, along(0.6, 0.04, side * 0.085), (0.03, 0.022, 0.03), BEAK, rings=6, sides=8)
        wing(bird, side, ahead)
        limb(bird, [(along(-0.02, -0.12, side * 0.06), 0.045, 0.045), (along(-0.03, -0.17, side * 0.05), 0.035, 0.035), (along(0.02, -0.2, side * 0.045), 0.03, 0.022)], FEATHER, sides=8)
    for side, reach in ((-0.035, -0.98), (0.035, -0.93), (-0.075, -0.78), (0.075, -0.75), (0, -0.86)):
        limb(bird, [(along(-0.25, 0.03, side * 0.6), 0.03, 0.018), (along(-0.55, 0.02, side), 0.038, 0.014), (along(reach + 0.06, 0.01, side), 0.034, 0.012), (along(reach, 0.01, side), 0.012, 0.008)], FEATHER, sides=8, up=ahead)
    melt(statue, bird, 0.0085, 4300, soften=1)
    return {"ravachol": aged(statue, 0.35, 0.7, MOSS, 0.12)}


def wing(bird, side, ahead):
    """Three overlapping rows of feathers."""
    for row, (start, count, length, width) in enumerate(((0.33, 3, 0.26, 0.05), (0.14, 4, 0.34, 0.042), (-0.08, 4, 0.5, 0.034))):
        for i in range(count):
            up = 0.1 - i * 0.062
            y = side * (0.115 + 0.045 * sin(i * 0.9 + 0.4) + 0.012 - row * 0.004)
            back = start - length * (1 - 0.1 * i)
            feather = [(along(start + 0.02, up * 0.8, y * 0.93), width * 0.6, 0.02), (along(start - length * 0.35, up, y * 1.02), width, 0.022), (along(back + 0.05, up * 0.75, y * (0.93 - row * 0.16)), width * 0.85, 0.016), (along(back, up * 0.65, y * (0.88 - row * 0.2)), width * 0.3, 0.01)]
            limb(bird, feather, FEATHER if row else PLUMAGE, sides=8, up=(0, side, 0.2))
