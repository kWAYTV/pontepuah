"""The monument to the soldier at the end of the Alameda, by Alfonso Vilar Lamelas (1986): a cross sixteen metres tall that
grows out of curved shoulders, three soldiers in front, and a soldier holding a fallen one on each side."""
from mathutils import Vector

from landmarks import explanada_cruz_caidos as lawn
from monuments.bronze import MOSS, STONE, STONE_DARK, STONE_PALE
from monuments.spot import Spot
from monuments.stonework import bowl, inscription
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, shoulders, torso
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import box, ellipsoid, loft

SPOT = Spot(42.429765, -8.649676, 317, 3.9, 16.4)
FIGURES = srgb("a79f8f")
# They are cut thick, in heavy winter clothes.
BULK = 1.25
HEIGHT = 16

# Half the width of the shoulders at every height: upright at the foot, then a curve that closes on the shaft.
SHOULDERS = [(1.74, 0), (1.72, 2.5), (1.5, 2.66), (1.33, 2.95), (1.2, 3.4), (1.12, 3.9), (1.05, 4.7), (0.9, 4.8), (0.72, 5.05), (0.62, 5.4), (0.58, 6.2), (0.53, 8.5), (0.48, 8.6)]
SHAFT = 0.33
# Where the plinths of the side groups stand, and the curved wall that ties them to the cross.
SIDE = 3.15
TIE = [(2.55, 1.32), (2.4, 1.3), (2.25, 1.02), (2.05, 0.82), (1.7, 0.74)]


def build():
    stone = Model()
    cross = stone.at(0, 0, lawn.LEVEL - lawn.GROUND.at(*lawn.world(lawn.MIDDLE, 5.5)))
    box(cross, (-1.2, -4.0, -0.5), (1.9, 4.0, 0.06), STONE_PALE)
    shoulders_of_stone(cross)
    box(cross, (-SHAFT, -SHAFT, 0), (SHAFT, SHAFT, HEIGHT), STONE)
    box(cross, (SHAFT, -SHAFT, 0), (0.52, SHAFT, 8.6), STONE)
    box(cross, (-SHAFT - 0.02, -1.73, 13.7), (SHAFT + 0.02, 1.73, 14.4), STONE, underside=True)
    plinth(cross)
    soldiers(cross.at(1.05, 0, 3.72))
    bowl(cross.at(2.1, 0), 0.62, 0.26, 0.2, 0.07, STONE_DARK)
    box(cross, (1.98, -0.12, 0), (2.22, 0.12, 0.44), STONE)
    for side in (-1, 1):
        foot = cross.at(0.35, side * SIDE)
        box(foot, (-0.6, -0.68, 0), (0.6, 0.68, 1.5), STONE_PALE)
        box(foot, (-0.66, -0.74, 1.48), (0.66, 0.74, 1.6), STONE, underside=True)
        fallen(foot.at(0, 0, 1.58), side)
        tie(cross, side)
    return {"cruz-caidos": aged(stone, 1.0, 0.75, MOSS, 0.35, 0.18)}


def shoulders_of_stone(cross):
    """A slab cut to the curve, thinner than the shaft it holds."""
    front, back = 0.42, -0.5
    for (low, z0), (high, z1) in zip(SHOULDERS, SHOULDERS[1:]):
        cross.face([(front, -low, z0), (front, low, z0), (front, high, z1), (front, -high, z1)], STONE)
        cross.face([(back, low, z0), (back, -low, z0), (back, -high, z1), (back, high, z1)], STONE)
        cross.face([(back, -low, z0), (front, -low, z0), (front, -high, z1), (back, -high, z1)], STONE)
        cross.face([(front, low, z0), (back, low, z0), (back, high, z1), (front, high, z1)], STONE)
    top, z = SHOULDERS[-1]
    cross.face([(back, -top, z), (front, -top, z), (front, top, z), (back, top, z)], STONE)


def plinth(cross):
    """The block under the three soldiers, which narrows upwards and carries the inscription."""
    levels = [(0.95, 1.95, 0), (0.93, 1.9, 1.55), (0.88, 1.84, 1.6), (0.64, 1.62, 3.44)]
    rings = [[(0.3, -half, z), (front, -half, z), (front, half, z), (0.3, half, z)] for half, front, z in levels]
    loft(cross, rings, STONE_PALE)
    box(cross, (0.3, -0.72, 3.44), (1.72, 0.72, 3.72), STONE, underside=True)
    lean = (1.84 - 1.62) / (3.44 - 1.6)
    inscription(cross, lambda u, v: (1.845 - v * lean - 0.55 * lean, u, 2.15 + v), 4, 1.1, 0.95, STONE_DARK)


def tie(cross, side):
    low, high = 0.15, 0.5
    for (y0, z0), (y1, z1) in zip(TIE, TIE[1:]):
        for x, flip in ((high, side > 0), (low, side < 0)):
            sheet = [(x, side * y1, 0), (x, side * y0, 0), (x, side * y0, z0), (x, side * y1, z1)]
            cross.face(sheet if flip else sheet[::-1], STONE)
        cap = [(high, side * y1, z1), (high, side * y0, z0), (low, side * y0, z0), (low, side * y1, z1)]
        cross.face(cap if side > 0 else cap[::-1], STONE_PALE)


def soldier(clay, neck, hips=(0, 0, 0.95), hem=(0, 0, 0.78)):
    torso(clay, hips, neck, FIGURES, hem=hem, flare=1.05, stout=1.25)
    if hem:
        limb(clay, [((0, 0, 0.98), 0.17, 0.125), ((0, 0, 1.03), 0.17, 0.125)], FIGURES, sides=12, up=(1, 0, 0))


def helmet(head):
    limb(head.clay, [((-0.01, 0, 0.0), 0.128, 0.145), ((-0.01, 0, 0.045), 0.118, 0.132), ((-0.01, 0, 0.11), 0.1, 0.11), ((-0.01, 0, 0.165), 0.05, 0.055)], FIGURES, sides=14, up=(1, 0, 0))


def soldiers(stone):
    """Two hold up the wounded one in the middle."""
    clay = lump()
    for x, y, turn, tall in ((-0.28, -0.05, 0, 0.22), (-0.12, 0.33, -20, 0.06), (0.12, -0.18, 5, 0)):
        man, neck = clay.at(x, y, tall, turn), Vector((0.02, 0, 1.46))
        soldier(man, neck)
        left, right = shoulders(neck)
        front = tall == 0
        arm(man, left, (0.22, 0.06, 1.1) if not front else (0.08, 0.24, 0.92), (-0.2, 1, 0), FIGURES, FIGURES, thick=BULK)
        arm(man, right, (0.2, -0.1, 1.05) if not front else (0.06, -0.26, 0.9), (-0.3, -1, 0), FIGURES, FIGURES, thick=BULK)
        leg(man, (0, 0.09, 0.92), (0.02 if not front else 0.2, 0.12, 0.08), (1, 0, 0), FIGURES, FIGURES, thick=BULK)
        leg(man, (0, -0.09, 0.92), (-0.04, -0.12, 0.08), (1, 0, 0), FIGURES, FIGURES, thick=BULK)
        head = Head(man, (0.04 if not front else 0.12, 0, 1.62 if not front else 1.58), yaw=0 if front else turn, pitch=-38 if front else -4, size=1.12)
        head.face(FIGURES, neck=neck)
        if tall > 0.2:
            helmet(head)
        else:
            head.hair(FIGURES)
    ellipsoid(clay, (-0.02, 0.03, 0.02), (0.42, 0.44, 0.14), FIGURES, rings=6, sides=14)
    ellipsoid(clay, (-0.25, 0.05, 0.05), (0.35, 0.42, 0.26), FIGURES, rings=6, sides=12)
    melt(stone, clay, 0.016, 2600, soften=1, scale=1.6)


def fallen(stone, side):
    """One kneels upright, the other lies across his lap with his head towards the cross."""
    clay, neck = lump(), Vector((-0.02, 0.05, 1.0))
    torso(clay, (-0.1, 0.05, 0.45), neck, FIGURES, stout=BULK)
    left, right = shoulders(neck)
    arm(clay, left, (0.25, 0.42, 0.62), (0, 1, -0.4), FIGURES, FIGURES, thick=BULK)
    arm(clay, right, (0.3, -0.18, 0.55), (0, -1, -0.4), FIGURES, FIGURES, thick=BULK)
    leg(clay, (-0.08, 0.15, 0.42), (0.3, 0.25, 0.08), (0.7, 0, 1), FIGURES, FIGURES, thick=BULK)
    leg(clay, (-0.08, -0.08, 0.4), (-0.42, -0.1, 0.08), (1, 0, -1), FIGURES, FIGURES, toes=(-1, 0, 0), thick=BULK)
    head = Head(clay, (0.05, 0.05, 1.17), pitch=-25, size=1.15)
    head.face(FIGURES, neck=neck)
    helmet(head)
    body, chest = Vector((0.22, -0.3, 0.42)), Vector((0.24, 0.42, 0.62))
    torso(clay, body, chest, FIGURES, facing=(0.4, -0.2, 1), stout=BULK)
    leg(clay, body + Vector((0.07, 0, 0)), (0.42, -0.72, 0.1), (0.5, -0.5, 1), FIGURES, FIGURES, toes=(0.3, -1, 0), thick=BULK)
    leg(clay, body - Vector((0.07, 0, 0)), (0.2, -0.86, 0.08), (0, -0.5, 1), FIGURES, FIGURES, toes=(0.1, -1, 0), thick=BULK)
    limb(clay, [(chest + Vector((0.12, -0.05, 0)), 0.05, 0.05), ((0.45, 0.2, 0.36), 0.045, 0.045), ((0.48, 0.12, 0.12), 0.035, 0.03)], FIGURES)
    second = Head(clay, (0.27, 0.62, 0.68), yaw=60, pitch=55, size=1.15)
    second.face(FIGURES, neck=chest)
    second.hair(FIGURES)
    for middle, radii in (((0.05, 0, 0.05), (0.5, 0.72, 0.16)), ((0.1, 0.25, 0.22), (0.3, 0.35, 0.28))):
        ellipsoid(clay, middle, radii, FIGURES, rings=6, sides=12)
    group = Model()
    melt(group, clay, 0.017, 1400, soften=1, scale=1.05)
    for points, color in group.faces:
        stone.face([(x, -y, z) for x, y, z in reversed(points)] if side > 0 else points, color)
