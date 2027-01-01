"""A Fonte dos Nenos in Praza de Galicia: a girl with a hoop, another sitting on the ground and a boy who reaches for
the water, on a disc of granite with letters around it."""
from math import cos, pi, sin

from mathutils import Vector

from monuments.bronze import STEEL, STONE_PALE, folds
from monuments.spot import Spot
from monuments.stonework import jet
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, ring_body, shoulders, torso
from shapes.limbs import limb, torus
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import lathe

SPOT = Spot(42.429363, -8.64298, 180, 2.3, 2.6)
METAL = srgb("3f403c")
PAVING = srgb("77756f")
SIZE = 0.76


def build():
    group, water = Model(), Model()
    ground(group)
    standing_girl(group.at(-0.7, 1.5, 0.05, 15))
    sitting_girl(group.at(0.25, 1.75, 0.05, -5))
    kneeling_boy(group.at(1.1, -1.5, 0.05, 25))
    jets(group, water)
    return {"fonte-nenos": aged(group, 0.35, 0.75, mottle=0.12), "water": water}


def ground(group):
    lathe(group, [(4.6, -0.3), (4.6, 0.03), (3.7, 0.05)], 36, srgb("4a4a49"))
    lathe(group, [(3.7, 0.05), (0, 0.05)], 36, PAVING)
    letters = {"A": [(-0.12, 0, -0.03, 0.3), (0.12, 0, 0.03, 0.3), (-0.07, 0.11, 0.07, 0.11)], "E": [(-0.08, 0, -0.08, 0.3), (-0.08, 0.02, 0.1, 0.02), (-0.08, 0.15, 0.07, 0.15), (-0.08, 0.28, 0.1, 0.28)], "I": [(0, 0, 0, 0.3)], "D": [(-0.08, 0, -0.08, 0.3), (-0.08, 0.02, 0.06, 0.04), (0.08, 0.05, 0.08, 0.25), (-0.08, 0.28, 0.06, 0.26)]}
    for i, letter in enumerate("AEIDAEIDAEID"):
        place = group.at(0, 0, 0, i * 30)
        for x0, y0, x1, y1 in letters[letter]:
            a, b = Vector((x0, y0)), Vector((x1, y1))
            side = Vector((-(b - a).y, (b - a).x)).normalized() * 0.018
            place.face([(4.0 + q.y, -q.x, 0.048) for q in (a - side, b - side, b + side, a + side)], STONE_PALE)


def child(clay, hips, neck, dress=True):
    torso(clay, hips, neck, METAL, broad=0.85, stout=0.95)
    if dress:
        limb(clay, [(Vector(hips) + Vector((0, 0, 0.03)), 0.14, 0.12), (Vector(hips) + Vector((0, 0, 0.0)), 0.15, 0.125)], METAL, up=(1, 0, 0), sides=12)


def long_hair(head):
    head.hair(METAL, back=0.12, volume=1.14)
    for side in (-1, 1):
        for i in range(3):
            limb(head.clay, [((-0.02 - i * 0.03, side * 0.075, 0.03), 0.022, 0.022), ((-0.03 - i * 0.025, side * 0.1, -0.08), 0.03, 0.028), ((-0.03 - i * 0.02, side * 0.085, -0.17), 0.02, 0.02)], METAL, sides=6)


def standing_girl(group):
    clay, neck = lump(), Vector((0, 0, 1.45))
    child(clay, (0, 0, 0.98), neck)
    ring_body(clay, [((0, 0, 0.66), 0.25, 0.23), ((0, 0, 0.82), 0.21, 0.18), ((0, 0, 1.02), 0.15, 0.12)], METAL)
    for i in range(12):
        a = 2 * pi * i / 12
        folds(clay, [((0.13 * cos(a), 0.16 * sin(a), 0.98), (0.225 * cos(a), 0.25 * sin(a), 0.66))], METAL, 0.022)
    left, right = shoulders(neck, width=0.15)
    arm(clay, left, (0.05, 0.19, 1.03), (-0.3, 1, 0), METAL, METAL, thick=0.9, reach=(0.5, -0.8, 0))
    arm(clay, right, (0.05, -0.19, 1.03), (-0.3, -1, 0), METAL, METAL, thick=0.9, reach=(0.5, 0.8, 0))
    for side in (-1, 1):
        leg(clay, (0, side * 0.075, 0.9), (0.03 * side, side * 0.09, 0.08), (1, 0, 0), METAL, METAL, bare=True)
    head = Head(clay, (0.02, 0, 1.62), size=1.14)
    head.face(METAL, neck=neck)
    long_hair(head)
    melt(group, clay, 0.011, 1350, soften=1, scale=SIZE)
    torus(group.at(0, 0, 0, -20), (-0.08, 0.38, 0.45), 0.41, 0.012, STEEL, axis="x", sides=26, tube=4)


def sitting_girl(group):
    clay, hips, neck = lump(), Vector((0, 0, 0.14)), Vector((0.12, 0, 0.62))
    child(clay, hips, neck)
    left, right = shoulders(neck, width=0.15)
    for side, shoulder in ((1, left), (-1, right)):
        arm(clay, shoulder, (0.27, side * 0.06, 0.66), (0.6, side * 0.4, -1), METAL, METAL, thick=0.9, reach=(-0.1, side * 0.3, 1))
        limb(clay, [((0.0, side * 0.08, 0.13), 0.09, 0.09), ((0.2, side * 0.3, 0.12), 0.08, 0.08), ((0.32, side * 0.38, 0.1), 0.065, 0.065), ((0.38, side * 0.1, 0.075), 0.055, 0.055), ((0.36, side * -0.12, 0.05), 0.045, 0.04)], METAL, sides=10)
    head = Head(clay, (0.2, 0, 0.8), pitch=-4, size=1.14)
    head.face(METAL, neck=neck)
    long_hair(head)
    melt(group, clay, 0.011, 1050, soften=1, scale=SIZE)


def kneeling_boy(group):
    clay, hips, neck = lump(), Vector((-0.15, 0, 0.42)), Vector((0.25, 0.02, 0.78))
    torso(clay, hips, neck, METAL, broad=0.92, facing=(0.6, 0, -0.7), stout=1.1)
    left, right = shoulders(neck, facing=(1, 0, 0), width=0.16)
    arm(clay, right, (0.42, -0.2, 0.2), (0, -1, 0.3), METAL, METAL, reach=(0.4, 0.2, -1))
    arm(clay, left, (0.33, 0.12, 0.5), (0, 1, 0.3), METAL, METAL, reach=(0.6, -0.4, -0.2))
    leg(clay, (-0.12, 0.1, 0.42), (0.28, 0.15, 0.08), (0.8, 0, 1), METAL, METAL, wide=1.1)
    leg(clay, (-0.12, -0.1, 0.4), (-0.42, -0.12, 0.07), (1, 0, -1), METAL, METAL, wide=1.1, toes=(-1, 0, 0))
    head = Head(clay, (0.41, 0.0, 0.83), pitch=-48, size=1.1)
    head.face(METAL, neck=neck)
    head.hair(METAL, volume=1.08)
    melt(group, clay, 0.012, 1050, soften=1, scale=SIZE * 1.12)


def jets(group, water):
    spots = [(0.9 * cos(a), 0.9 * sin(a), 1.2 + 0.25 * (i % 3)) for i, a in enumerate(2 * pi * k / 8 for k in range(8))]
    for x, y, top in [(-2.0 + u, v, h) for u, v, h in spots] + [(-2.0, 0, 2.5), (1.62, -1.1, 0.45)]:
        lathe(group.at(x, y, 0.05), [(0.09, 0), (0.09, 0.012), (0, 0.012)], 8, STEEL)
        for side in range(3):
            jet(water, (x, y, 0.05), 0.12 + 0.05 * top, 0, 0.011, side * 2 * pi / 3 + x, top)
