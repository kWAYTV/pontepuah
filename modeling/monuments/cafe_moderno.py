"""The literary circle of the Café Moderno in Praza de San Xosé, by César Lombera: five bronze regulars around
their tables while Manuel Quiroga plays the violin. Life size, on a round granite platform."""
from mathutils import Vector

from monuments.bronze import BLACK_BRONZE, BRONZE_DARK, BRONZE_WARM, BRONZE_WORN, STONE_GREY, VERDIGRIS, lapels
from monuments.spot import Spot
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, shoulders, torso
from shapes.limbs import limb, pipe
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import beam, lathe

SPOT = Spot(42.429354, -8.645944, 200, 3.6, 2.4)
FLOOR = 0.42
GREEN, BLUE = srgb("4e6a58"), srgb("3b4858")
SEAT = 0.46
EACH = 495


def build():
    group = Model()
    lathe(group, [(3.55, -0.4), (3.55, 0.36), (3.6, 0.38), (3.6, FLOOR), (0, FLOOR)], 40, STONE_GREY)
    for x, y in ((0.55, -0.75), (-1.35, 1.15)):
        table(group.at(x, y, FLOOR))
    violinist(group.at(1.9, 1.35, FLOOR, 35))
    seated(group.at(-0.05, -1.25, FLOOR, 50), hat=True, hands=((0.36, 0.12, 0.74), (0.3, -0.14, 0.74)))
    seated(group.at(0.95, -1.5, FLOOR, 105), hands=((0.2, 0.1, 0.66), (0.24, -0.03, 0.69)))
    seated(group.at(-1.5, 0.35, FLOOR, 70), glasses=True, crossed=True)
    seated(group.at(-0.2, 1.75, FLOOR, 200), hands=((0.22, 0.04, 0.68), (0.23, -0.04, 0.71)))
    standing(group.at(0.2, -2.15, FLOOR, 75))
    chair(group.at(1.3, -0.2, FLOOR, 200))
    chair(group.at(-2.2, 1.3, FLOOR, 0))
    felt_hat(group.at(-1.35, 1.1, FLOOR + 0.75))
    return {"cafe-moderno": aged(group, 0.35, 0.7, VERDIGRIS, 0.08)}


def table(model):
    lathe(model, [(0.38, 0.72), (0.4, 0.725), (0.4, 0.75), (0, 0.75)], 18, BLACK_BRONZE)
    lathe(model, [(0.22, 0), (0.2, 0.03), (0.04, 0.09), (0.032, 0.68), (0.1, 0.72)], 8, BLACK_BRONZE)
    lathe(model.at(0.18, 0.12, 0.75), [(0.03, 0), (0.038, 0.07), (0, 0.06)], 8, BRONZE_WORN)


def chair(model, taken=False):
    """A bentwood chair, open to the front."""
    lathe(model, [(0.2, SEAT - 0.035), (0.21, SEAT - 0.01), (0.2, SEAT), (0, SEAT - 0.005)], 12, BLACK_BRONZE)
    for side in (-1, 1):
        beam(model, (0.15, side * 0.13, SEAT - 0.02), (0.2, side * 0.18, 0), 0.032, BLACK_BRONZE, caps=False)
        beam(model, (-0.15, side * 0.13, SEAT - 0.02), (-0.22, side * 0.17, 0), 0.032, BLACK_BRONZE, caps=False)
    for half, top in ((0.19, 0.92), (0.11, 0.8))[: 1 if taken else 2]:
        hoop = [(-0.17, -half, SEAT - 0.02), (-0.24, -half, top - 0.13), (-0.26, -half * 0.55, top), (-0.26, half * 0.55, top), (-0.24, half, top - 0.13), (-0.17, half, SEAT - 0.02)]
        pipe(model, hoop, 0.014, BLACK_BRONZE, sides=4)


def felt_hat(model):
    clay = lump()
    Head(clay, (0.01, 0, -0.06)).hat(BRONZE_DARK)
    melt(model, clay, 0.012, 160, soften=1)


def seated(model, hat=False, glasses=False, crossed=False, hands=None, cloth=BRONZE_DARK, skin=BRONZE_WARM):
    chair(model, taken=True)
    clay, hips, neck = lump(), Vector((-0.04, 0, 0.56)), Vector((-0.06, 0, 1.07))
    torso(clay, hips, neck, cloth, stout=1.05)
    lapels(clay, neck, (-0.04, 0, 0.74), cloth, depth=0.13)
    limb(clay, [((-0.12, 0, SEAT + 0.07), 0.17, 0.085), ((0.05, 0, SEAT + 0.075), 0.165, 0.08)], cloth, sides=10)
    left, right = shoulders(neck)
    if crossed:
        arm(clay, left, (0.17, -0.09, 0.83), (0.2, 1, -0.6), cloth, skin, reach=(-0.1, -1, 0.1))
        arm(clay, right, (0.2, 0.08, 0.8), (0.2, -1, -0.6), cloth, skin, reach=(-0.1, 1, 0.2))
        leg(clay, (0, 0.09, SEAT + 0.07), (0.42, 0.06, 0.08), (0.3, 0, 1), cloth, skin)
        leg(clay, (0, -0.09, SEAT + 0.09), (0.6, 0.1, 0.27), (0.1, 0, 1), cloth, skin, toes=(1, 0.2, -0.5))
    else:
        arm(clay, left, hands[0], (-0.4, 1, -0.4), cloth, skin, reach=(0.6, -0.7, -0.2))
        arm(clay, right, hands[1], (-0.4, -1, -0.4), cloth, skin, reach=(0.6, 0.7, -0.1))
        for side in (-1, 1):
            leg(clay, (0, side * 0.09, SEAT + 0.07), (0.44, side * 0.12, 0.08), (0.3, 0, 1), cloth, skin, toes=(1, side * 0.25, 0))
    head = Head(clay, (-0.02, 0, 1.23), pitch=-2, yaw=-8 if hat else 6)
    head.face(skin, neck=neck)
    head.hair(cloth)
    if hat:
        head.hat(cloth)
    melt(model, clay, 0.011, EACH, soften=1)
    if glasses:
        head.glasses(model, BLACK_BRONZE)


def standing(model):
    """Carlos Casares with his hands on the shoulders of the others."""
    clay, neck = lump(), Vector((0.05, 0, 1.47))
    torso(clay, (0, 0, 0.95), neck, GREEN, hem=(0, 0, 0.8))
    lapels(clay, neck, (0.02, 0, 1.08), GREEN)
    left, right = shoulders(neck)
    arm(clay, left, (0.36, 0.42, 1.12), (-0.2, 1, -0.5), GREEN, BRONZE_DARK, reach=(0.6, 0.4, -0.5))
    arm(clay, right, (0.36, -0.42, 1.12), (-0.2, -1, -0.5), GREEN, BRONZE_DARK, reach=(0.6, -0.4, -0.5))
    for side in (-1, 1):
        leg(clay, (0, side * 0.09, 0.92), (0, side * 0.13, 0.08), (1, 0, 0), BLUE, BLACK_BRONZE, toes=(1, side * 0.3, 0))
    head = Head(clay, (0.1, 0, 1.63), pitch=-6)
    head.face(BRONZE_WARM, neck=neck)
    head.hair(BRONZE_DARK)
    melt(model, clay, 0.011, EACH, soften=1)


def violinist(model):
    """Manuel Quiroga, with the violin under his chin and the bow across it."""
    clay, neck = lump(), Vector((0, 0, 1.47))
    torso(clay, (0, 0, 0.95), neck, GREEN, hem=(0, 0, 0.77))
    lapels(clay, neck, (0.01, 0, 1.08), GREEN)
    left, right = shoulders(neck)
    arm(clay, left, (0.37, 0.4, 1.47), (0.1, 0.6, -1), GREEN, BRONZE_DARK, reach=(0.1, -0.3, 1), thick=0.95)
    arm(clay, right, (0.33, -0.02, 1.5), (-0.1, -1, -0.15), GREEN, BRONZE_DARK, reach=(0.7, 0.5, -0.2), thick=0.95)
    for side in (-1, 1):
        leg(clay, (0, side * 0.09, 0.92), (0.02 * side, side * 0.11, 0.08), (1, 0, 0), GREEN, BLACK_BRONZE, toes=(1, side * 0.35, 0))
    head = Head(clay, (0.03, 0.02, 1.63), yaw=38, pitch=-6)
    head.face(BRONZE_WARM, neck=neck)
    head.hair(BLACK_BRONZE)
    melt(model, clay, 0.011, EACH, soften=1)
    violin(model)


def violin(model):
    body = [((0.13, 0.12, 1.5), 0.05, 0.02), ((0.17, 0.165, 1.505), 0.085, 0.024), ((0.23, 0.23, 1.51), 0.055, 0.024), ((0.28, 0.285, 1.515), 0.07, 0.024), ((0.31, 0.315, 1.52), 0.04, 0.02)]
    limb(model, body, BRONZE_WORN, sides=8, up=(0, 0, 1))
    beam(model, (0.3, 0.305, 1.53), (0.44, 0.45, 1.55), 0.026, BLACK_BRONZE, end_thickness=0.02)
    beam(model, (0.42, -0.02, 1.52), (0.08, 0.5, 1.62), 0.012, BLACK_BRONZE)
