"""The granite crosses of the old town: steps, a pedestal, a tall shaft, a carved capital and a cross with Christ on
one side and the Virgin on the other. They face +x."""
from math import pi

from mathutils import Vector

from monuments.bronze import MOSS, STONE, STONE_PALE, folds
from monuments.stonework import tapered
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, ring_body, shoulders, torso
from shapes.limbs import limb
from shapes.patina import aged
from shapes.solids import box, ellipsoid


def finished(name, stone):
    return {name: aged(stone, 0.6, 0.75, MOSS, 0.35, 0.18)}


def shaft(stone, foot, top, half, sides=8):
    """Square at the foot, then chamfered to eight sides, and slightly thinner upwards."""
    tapered(stone, [(half * 1.35, foot), (half * 1.35, foot + 0.12), (half * 1.15, foot + 0.2), (half * 1.15, foot + 0.34)], STONE)
    turn = pi / 8 if sides == 8 else None
    tapered(stone, [(half * 1.05, foot + 0.3), (half, foot + 0.5), (half * 0.84, top - 0.12), (half * 1.05, top - 0.08), (half * 1.05, top)], STONE, sides=sides, turn=turn)


def capital(stone, foot, half, height):
    """A flaring capital with small heads and leaves."""
    tapered(stone, [(half * 0.62, foot), (half * 0.7, foot + height * 0.3), (half * 0.95, foot + height * 0.68), (half, foot + height * 0.72), (half, foot + height)], STONE_PALE)
    for i in range(4):
        side = stone.at(0, 0, foot, 90 * i)
        ellipsoid(side, (half * 0.86, 0, height * 0.42), (half * 0.22, half * 0.26, height * 0.26), STONE, rings=6, sides=8)
        for y in (-1, 1):
            ellipsoid(side, (half * 0.8, y * half * 0.62, height * 0.5), (half * 0.2, half * 0.22, height * 0.2), STONE, rings=5, sides=7)


def cross(stone, foot, height, reach, half=0.085, ends="plain"):
    """`reach` is half the span of the arms. Returns the height of the arms."""
    arms = foot + height * 0.68
    box(stone, (-half, -half, foot), (half, half, foot + height), STONE)
    box(stone, (-half * 0.98, -reach, arms - half), (half * 0.98, reach, arms + half), STONE, underside=True)
    if ends == "carved":
        for y, z in ((reach, arms), (-reach, arms), (0, foot + height)):
            for dy, dz in ((0, 0.02), (0.075, -0.02), (-0.075, -0.02)):
                if y:
                    dy, dz = (dz if y > 0 else -dz), dy
                ellipsoid(stone, (0, y + dy, z + dz), (half * 1.1, 0.075, 0.075), STONE, rings=5, sides=7)
        for i in range(5):
            for side in (-1, 1):
                t = 0.18 + i * (reach - 0.2) / 5
                ellipsoid(stone, (0, side * t, arms + half), (half * 0.9, 0.035, 0.035), STONE, rings=4, sides=6)
                ellipsoid(stone, (0, side * (half + 0.005), foot + 0.1 + i * height * 0.11), (half * 0.9, 0.032, 0.04), STONE, rings=4, sides=6)
    return arms


def christ(stone, arms, reach, scale=0.62, triangles=900):
    """Nailed to the front of the cross."""
    clay = lump()
    hips, neck = Vector((0.0, 0.02, 0.95)), Vector((0.03, 0, 1.44))
    torso(clay, hips, neck, STONE_PALE, broad=0.88, stout=0.85)
    limb(clay, [((0.0, 0.02, 0.8), 0.15, 0.115), ((0, 0.02, 0.93), 0.165, 0.12), ((0, 0.02, 0.99), 0.155, 0.11)], STONE, sides=12, up=(1, 0, 0))
    folds(clay, [((0.1, -0.12, 0.96), (0.12, 0.1, 0.86)), ((0.1, -0.1, 0.9), (0.12, 0.08, 0.8)), ((0.05, 0.16, 0.97), (0.06, 0.2, 0.74))], STONE, 0.018)
    left, right = shoulders(neck)
    span = reach / scale * 0.93
    for shoulder, side in ((left, 1), (right, -1)):
        arm(clay, shoulder, (0.0, side * min(span, 0.72), 1.56), (0, 0, -1), STONE_PALE, STONE_PALE, bare=True, reach=(0, side, 0.2))
    leg(clay, (0, 0.08, 0.92), (0.03, 0.02, 0.12), (1, 0.3, 0), STONE_PALE, STONE_PALE, bare=True, toes=(0.5, 0, -1))
    leg(clay, (0, -0.08, 0.92), (0.08, -0.01, 0.13), (1, -0.3, 0), STONE_PALE, STONE_PALE, bare=True, toes=(0.5, 0, -1))
    head = Head(clay, (0.1, -0.03, 1.57), yaw=-18, pitch=-22, roll=-10)
    head.face(STONE_PALE, neck=neck)
    head.hair(STONE_PALE, back=0.14)
    head.beard(STONE_PALE, 0.03, 0.5)
    melt(stone.at(0.085 + 0.055, 0, arms - 1.57 * scale), clay, 0.013, triangles, soften=1, scale=scale)


def virgin(stone, foot, scale=0.55, triangles=500):
    """A praying figure in a long cloak on the back of the cross."""
    clay = lump()
    cloak = [((0, 0, 0), 0.2, 0.15), ((0, 0, 0.45), 0.19, 0.14), ((0, 0, 0.9), 0.17, 0.13), ((0, 0, 1.25), 0.19, 0.13), ((0, 0, 1.42), 0.11, 0.09)]
    ring_body(clay, cloak, STONE_PALE)
    for side in (-1, 1):
        arm(clay, (0.02, side * 0.15, 1.32), (0.18, side * 0.03, 1.18), (0, side, -0.8), STONE_PALE, STONE_PALE, reach=(0.4, 0, 1))
        folds(clay, [((0.12, side * 0.06, 1.0), (0.16, side * 0.1, 0.05)), ((0.11, side * 0.13, 0.9), (0.12, side * 0.17, 0.05))], STONE_PALE, 0.024)
    head = Head(clay, (0.03, 0, 1.57))
    head.face(STONE_PALE, neck=(0, 0, 1.4))
    head.hair(STONE_PALE, back=0.2, volume=1.12)
    melt(stone.at(-0.1, 0, foot, 180), clay, 0.014, triangles, soften=1, scale=scale)
