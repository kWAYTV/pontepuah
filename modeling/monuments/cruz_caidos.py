"""The monument to the soldier at the end of the Alameda: a tall cross that grows out of a curved buttress, three
soldiers in front, and a soldier holding a fallen one on each side."""
from mathutils import Vector

from monuments.bronze import MOSS, STONE, STONE_PALE
from monuments.spot import Spot
from monuments.stonework import tapered
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, shoulders, torso
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import box, ellipsoid

SPOT = Spot(42.429763, -8.649673, 45, 4.6, 18.5)
FIGURES = srgb("a79f8f")


def build():
    stone = Model()
    box(stone, (-2.6, -5.0, -0.4), (2.6, 5.0, 0.18), STONE_PALE)
    buttress = [(1.55, 0.18), (1.42, 0.6), (1.2, 1.3), (1.02, 2.1), (0.92, 2.9), (0.88, 3.0), (0.78, 3.05), (0.66, 6.4), (0.6, 6.55)]
    tapered(stone, buttress, STONE, deep=1.25)
    tapered(stone, [(0.42, 6.4), (0.38, 18.5)], STONE)
    box(stone, (-0.38, -1.95, 15.5), (0.38, 1.95, 16.3), STONE, underside=True)
    box(stone, (0.7, -0.75, 0.18), (1.95, 0.75, 1.5), STONE)
    box(stone, (0.65, -0.82, 1.5), (2.02, 0.82, 1.72), STONE_PALE)
    soldiers(stone.at(1.35, 0, 1.7))
    for side in (-1, 1):
        plinth = stone.at(0.2, side * 3.9, 0.18)
        box(plinth, (-0.6, -0.85, 0), (0.6, 0.85, 1.35), STONE)
        box(plinth, (-0.68, -0.93, 1.35), (0.68, 0.93, 1.5), STONE_PALE)
        fallen(plinth.at(0, 0, 1.46), side)
    return {"cruz-caidos": aged(stone, 1.0, 0.75, MOSS, 0.35, 0.18)}


def soldier(clay, neck, hips=(0, 0, 0.95), hem=(0, 0, 0.78)):
    torso(clay, hips, neck, FIGURES, hem=hem, flare=1.05)
    if hem:
        limb(clay, [((0, 0, 0.98), 0.17, 0.125), ((0, 0, 1.03), 0.17, 0.125)], FIGURES, sides=12, up=(1, 0, 0))


def helmet(head):
    limb(head.clay, [((-0.01, 0, 0.02), 0.095, 0.115), ((-0.01, 0, 0.045), 0.092, 0.11), ((-0.01, 0, 0.1), 0.08, 0.092), ((-0.01, 0, 0.135), 0.045, 0.05)], FIGURES, sides=14, up=(1, 0, 0))


def soldiers(stone):
    """Two hold up the wounded one in the middle."""
    clay = lump()
    for x, y, turn, tall in ((-0.28, -0.05, 0, 0.22), (-0.12, 0.33, -20, 0.06), (0.12, -0.18, 5, 0)):
        man, neck = clay.at(x, y, tall, turn), Vector((0.02, 0, 1.46))
        soldier(man, neck)
        left, right = shoulders(neck)
        front = tall == 0
        arm(man, left, (0.22, 0.06, 1.1) if not front else (0.08, 0.24, 0.92), (-0.2, 1, 0), FIGURES, FIGURES)
        arm(man, right, (0.2, -0.1, 1.05) if not front else (0.06, -0.26, 0.9), (-0.3, -1, 0), FIGURES, FIGURES)
        leg(man, (0, 0.09, 0.92), (0.02 if not front else 0.2, 0.12, 0.08), (1, 0, 0), FIGURES, FIGURES)
        leg(man, (0, -0.09, 0.92), (-0.04, -0.12, 0.08), (1, 0, 0), FIGURES, FIGURES)
        head = Head(man, (0.04 if not front else 0.12, 0, 1.62 if not front else 1.58), yaw=0 if front else turn, pitch=-38 if front else -4)
        head.face(FIGURES, neck=neck)
        if tall > 0.2:
            helmet(head)
        else:
            head.hair(FIGURES)
    ellipsoid(clay, (0, 0, 0.02), (0.6, 0.62, 0.16), FIGURES, rings=6, sides=14)
    ellipsoid(clay, (-0.25, 0.05, 0.05), (0.35, 0.42, 0.26), FIGURES, rings=6, sides=12)
    melt(stone, clay, 0.016, 2100, soften=1, scale=1.28)


def fallen(stone, side):
    """One kneels upright, the other lies across his lap."""
    clay, neck = lump(), Vector((-0.02, 0.05, 1.0))
    torso(clay, (-0.1, 0.05, 0.45), neck, FIGURES, stout=1.1)
    left, right = shoulders(neck)
    arm(clay, left, (0.25, 0.42, 0.62), (0, 1, -0.4), FIGURES, FIGURES)
    arm(clay, right, (0.3, -0.18, 0.55), (0, -1, -0.4), FIGURES, FIGURES)
    leg(clay, (-0.08, 0.15, 0.42), (0.3, 0.25, 0.08), (0.7, 0, 1), FIGURES, FIGURES)
    leg(clay, (-0.08, -0.08, 0.4), (-0.42, -0.1, 0.08), (1, 0, -1), FIGURES, FIGURES, toes=(-1, 0, 0))
    head = Head(clay, (0.05, 0.05, 1.17), pitch=-25)
    head.face(FIGURES, neck=neck)
    helmet(head)
    body, chest = Vector((0.22, -0.3, 0.42)), Vector((0.24, 0.42, 0.62))
    torso(clay, body, chest, FIGURES, facing=(0.4, -0.2, 1))
    leg(clay, body + Vector((0.07, 0, 0)), (0.42, -0.72, 0.1), (0.5, -0.5, 1), FIGURES, FIGURES, toes=(0.3, -1, 0))
    leg(clay, body - Vector((0.07, 0, 0)), (0.2, -0.86, 0.08), (0, -0.5, 1), FIGURES, FIGURES, toes=(0.1, -1, 0))
    limb(clay, [(chest + Vector((0.12, -0.05, 0)), 0.05, 0.05), ((0.45, 0.2, 0.36), 0.045, 0.045), ((0.48, 0.12, 0.12), 0.035, 0.03)], FIGURES)
    second = Head(clay, (0.27, 0.62, 0.68), yaw=60, pitch=55)
    second.face(FIGURES, neck=chest)
    second.hair(FIGURES)
    for middle, radii in (((0.05, 0, 0.05), (0.5, 0.72, 0.16)), ((0.1, 0.25, 0.22), (0.3, 0.35, 0.28))):
        ellipsoid(clay, middle, radii, FIGURES, rings=6, sides=12)
    turned = stone.at(0, 0, 0, 0 if side > 0 else 8)
    melt(turned, clay, 0.017, 1150, soften=1, scale=1.2)
