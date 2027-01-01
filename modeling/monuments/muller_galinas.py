"""The woman who feeds her hens in Praza da Verdura, by Cuqui Piñeiro."""
from math import cos, pi, sin

from mathutils import Vector

from monuments.bronze import VERDIGRIS, folds
from monuments.spot import Spot
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, ring_body, shoulders, torso
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import ellipsoid

SPOT = Spot(42.433959, -8.643667, 270, 1.3, 1.75)
METAL = srgb("3a453e")


def build():
    group = Model()
    woman(group.at(-0.55, 0, 0))
    for x, y, turn, tail in ((0.75, 0.75, 215, 0), (1.0, 0.45, 150, 0), (0.72, 0.28, 100, 1), (0.95, -0.75, 130, 0), (1.25, -0.6, 230, 0)):
        hen(group.at(x, y, 0, turn), tail)
    return {"muller-galinas": aged(group, 0.3, 0.75, VERDIGRIS, 0.28, 0.12)}


def woman(group):
    clay, neck = lump(), Vector((0.03, 0, 1.4))
    torso(clay, (0, 0, 0.95), neck, METAL, broad=0.95)
    dress = [((0, 0, 0.46), 0.25, 0.235), ((0, 0, 0.6), 0.24, 0.22), ((0, 0, 0.85), 0.215, 0.18), ((0, 0, 1.0), 0.165, 0.13), ((0, 0, 1.04), 0.16, 0.125)]
    ring_body(clay, dress, METAL)
    for i in range(14):
        a = 2 * pi * i / 14 + 0.2
        folds(clay, [((0.14 * cos(a), 0.17 * sin(a), 0.98), (0.225 * cos(a), 0.24 * sin(a), 0.47))], METAL, 0.02)
    ellipsoid(clay, (0.18, 0.12, 0.86), (0.11, 0.17, 0.16), METAL, rings=8, sides=12)
    limb(clay, [((0.1, 0.02, 1.02), 0.02, 0.03), ((0.24, 0.02, 0.96), 0.03, 0.03), ((0.27, 0.16, 0.96), 0.03, 0.03), ((0.14, 0.26, 0.98), 0.02, 0.03)], METAL)
    left, right = shoulders(neck, width=0.165)
    arm(clay, left, (0.24, 0.13, 1.04), (-0.4, 1, -0.3), METAL, METAL, reach=(0.7, -0.4, -0.5))
    arm(clay, right, (0.4, -0.2, 1.06), (-0.4, -1, -0.5), METAL, METAL, reach=(1, 0.1, -0.1), palm=(0, 0, 1))
    leg(clay, (0, 0.08, 0.9), (0.02, 0.11, 0.08), (1, 0, 0), METAL, METAL, bare=True, toes=(1, 0.3, 0))
    leg(clay, (0, -0.08, 0.9), (0.05, -0.08, 0.08), (1, 0, 0), METAL, METAL, bare=True, toes=(1, -0.2, 0))
    head = Head(clay, (0.07, 0, 1.55), pitch=-20)
    head.face(METAL, neck=neck)
    head.hair(METAL, back=0.12, volume=1.12)
    hat = head.clay.at(-0.01, 0, 0.055)
    limb(hat, [((0, 0, -0.02), 0.155, 0.17), ((0, 0, -0.008), 0.15, 0.165), ((0, 0, 0.012), 0.095, 0.11), ((0, 0, 0.07), 0.085, 0.1), ((0, 0, 0.105), 0.06, 0.075)], METAL, sides=16, up=(1, 0, 0))
    melt(group, clay, 0.0095, 2500, soften=1)


def hen(group, cock):
    clay = lump()
    body = [((-0.2, 0, 0.27), 0.03, 0.05), ((-0.12, 0, 0.23), 0.07, 0.075), ((0.0, 0, 0.21), 0.095, 0.095), ((0.1, 0, 0.24), 0.075, 0.08), ((0.15, 0, 0.32), 0.045, 0.045), ((0.165, 0, 0.39), 0.033, 0.034)]
    limb(clay, body, METAL, sides=10)
    ellipsoid(clay, (0.175, 0, 0.415), (0.04, 0.03, 0.032), METAL, rings=6, sides=8)
    limb(clay, [((0.2, 0, 0.415), 0.012, 0.012), ((0.24, 0, 0.405), 0.005, 0.005)], METAL, sides=6)
    limb(clay, [((0.2, 0, 0.445), 0.008, 0.014), ((0.17, 0, 0.462), 0.009, 0.02), ((0.14, 0, 0.445), 0.008, 0.012)], METAL, sides=6)
    for i in range(3):
        rise = 0.36 + i * 0.03 + cock * 0.1
        limb(clay, [((-0.12, (i - 1) * 0.02, 0.25), 0.03, 0.03), ((-0.22, (i - 1) * 0.03, 0.32 + cock * 0.06), 0.022, 0.03), ((-0.27 - cock * 0.05, (i - 1) * 0.03, rise), 0.012, 0.02)], METAL, sides=6)
    for side in (-1, 1):
        ellipsoid(clay, (-0.03, side * 0.088, 0.225), (0.1, 0.025, 0.06), METAL, rings=6, sides=8)
        limb(clay, [((0.0, side * 0.045, 0.16), 0.026, 0.026), ((0.0, side * 0.05, 0.09), 0.012, 0.012), ((0.0, side * 0.05, 0.015), 0.012, 0.012), ((0.06, side * 0.055, 0.01), 0.02, 0.01)], METAL, sides=6)
    melt(group, clay, 0.0075, 440, soften=0)
