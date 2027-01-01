"""The monument to the heroes of Ponte Sampaio (1909), by Julio González Pola: a rocky granite tower with a mother
who calls her sons to fight, and above her soldiers and peasants around a flag."""
from mathutils import Vector

from monuments.bronze import MOSS, STONE, STONE_PALE, VERDIGRIS
from monuments.spot import Spot
from monuments.stonework import boulder, steps, tapered
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, ring_body, shoulders, torso
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import beam, box, ellipsoid

SPOT = Spot(42.431605, -8.647476, 40, 5.4, 16.6)
METAL = srgb("4c5f55")
TOP = 10.9
GROUP = 1.62


def build():
    stone, bronze = Model(), Model()
    steps(stone, [5.2, 4.75, 4.3], 0.34, STONE_PALE)
    masonry(stone)
    rocks(stone)
    mother(bronze.at(2.75, 0, 4.15))
    defenders(bronze.at(0, 0, TOP))
    arms(bronze)
    monument = Model()
    monument.faces += aged(stone, 1.6, 0.7, MOSS, 0.3, 0.14).faces
    monument.faces += aged(bronze, 0.7, 0.75, VERDIGRIS, 0.35).faces
    return {"heroes-ponte-sampaio": monument}


def masonry(stone):
    """The base with its two wings and the battered tower, in courses of ashlar."""
    box(stone, (-3.2, -3.35, 1.0), (2.6, 3.35, 1.5), STONE)
    box(stone, (-3.0, -3.15, 1.5), (2.4, 3.15, 3.5), STONE)
    box(stone, (-3.15, -3.3, 3.5), (2.55, 3.3, 3.75), STONE_PALE)
    z, half = 3.75, 2.25
    while z < TOP - 0.75:
        tint = tuple(c * (1.0 if round(z / 0.6) % 2 else 1.1) for c in STONE)
        tapered(stone.at(-0.55), [(half, z), (half - 0.045, z + 0.56), (half - 0.075, z + 0.6)], tint, deep=0.98)
        z, half = z + 0.6, half - 0.062
    tapered(stone.at(-0.55), [(half + 0.02, z), (half + 0.16, z + 0.2), (half + 0.16, z + 0.42), (half + 0.05, z + 0.5), (half - 0.1, TOP)], STONE_PALE)


def rocks(stone):
    """Natural rock that spills over the front and climbs the sides."""
    lumps = [((2.9, 0.0, 2.2), (1.35, 1.45, 1.5)), ((3.35, 0.2, GROUP), (1.2, 1.35, 0.9)), ((2.35, -0.2, 3.55), (1.5, 1.8, 0.75)), ((1.5, 1.5, 4.5), (1.2, 1.2, 0.8))]
    lumps += [((1.35, -1.45, 4.7), (1.25, 1.25, 0.9)), ((1.3, 0.2, 5.4), (1.0, 1.5, 1.1)), ((0.9, 1.5, 5.9), (0.8, 0.8, 0.7)), ((0.9, -1.0, 6.4), (0.7, 0.9, 0.8))]
    lumps += [((-0.7, 2.1, 4.4), (1.7, 0.8, 0.9)), ((-0.7, -2.1, 4.4), (1.8, 0.8, 1.0)), ((-1.2, 1.9, 6.6), (0.7, 0.6, 1.6)), ((-0.9, -2.0, 5.6), (0.9, 0.5, 1.0))]
    boulder(stone, lumps, 850, STONE, grain=0.13, rough=0.42, size=1.3)


def arms(bronze):
    """The coats of arms on both wings."""
    for y in (-2.35, 2.35):
        shield = [((2.42, y, 1.85), 0.05, 0.03), ((2.44, y, 2.1), 0.36, 0.06), ((2.45, y, 2.75), 0.45, 0.07), ((2.44, y, 2.85), 0.42, 0.05)]
        limb(bronze, shield, METAL, sides=8, up=(1, 0, 0), square=0.7)
        for dy in (-0.25, 0, 0.25):
            limb(bronze, [((2.44, y + dy, 2.85), 0.1, 0.05), ((2.45, y + dy * 1.25, 3.08), 0.05, 0.04)], METAL, sides=6, up=(1, 0, 0))


def mother(bronze):
    clay, hips, neck = lump(), Vector((0, 0, 0.98)), Vector((0.05, 0.02, 1.49))
    skirt = [((0.02, 0, 0.02), 0.34, 0.33), ((0.0, 0, 0.3), 0.3, 0.27), ((0, 0, 0.7), 0.23, 0.19), ((0, 0, 1.0), 0.17, 0.13)]
    ring_body(clay, skirt, METAL)
    torso(clay, hips, neck, METAL, broad=0.88)
    limb(clay, [((-0.02, -0.19, 0.98), 0.07, 0.05), ((0.12, -0.05, 0.84), 0.09, 0.05), ((0.05, 0.2, 0.72), 0.08, 0.05), ((-0.18, 0.2, 0.55), 0.06, 0.05)], METAL)
    for i in range(6):
        y = -0.26 + i * 0.1
        limb(clay, [((0.13, y * 0.5, 0.92), 0.012, 0.014), ((0.26, y * 0.9, 0.45), 0.026, 0.03), ((0.33, y * 1.1, 0.04), 0.03, 0.035)], METAL, sides=6)
    left, right = shoulders(neck, width=0.16)
    arm(clay, right, (0.34, -0.5, 1.68), (0, -0.4, -1), METAL, METAL, reach=(0.6, -0.8, 0.4))
    arm(clay, left, (0.2, 0.34, 1.0), (-0.3, 1, 0), METAL, METAL, reach=(0.3, 0.2, -1))
    limb(clay, [((0.24, 0.42, 0.05), 0.09, 0.05), ((0.24, 0.42, 0.3), 0.21, 0.07), ((0.23, 0.41, 0.85), 0.24, 0.08), ((0.23, 0.41, 0.95), 0.2, 0.06)], METAL, sides=10, square=0.6, up=(1, 0, 0))
    head = Head(clay, (0.09, 0.0, 1.66), yaw=-15, pitch=8)
    head.face(METAL, neck=neck)
    head.hair(METAL, back=0.12, volume=1.06)
    melt(bronze, clay, 0.018, 950, soften=1, scale=1.38)


def defenders(bronze):
    """An officer with a raised sabre, fighters crouched around him and the flag above all."""
    clay = lump()
    officer(clay)
    crouched(clay.at(0.55, 0.35, 0, 15))
    crouched(clay.at(0.5, -0.45, 0, -30))
    crouched(clay.at(-0.35, -0.75, 0.05, -80))
    crouched(clay.at(-0.6, 0.35, 0.1, 160))
    crouched(clay.at(0.05, -0.15, 0.35, -10))
    for middle, radii in (((0, 0, -0.02), (0.95, 1.0, 0.2)), ((-0.1, -0.1, 0.15), (0.6, 0.65, 0.25))):
        ellipsoid(clay, middle, radii, METAL, rings=8, sides=14)
    limb(clay, [((-0.15, -0.28, 0.2), 0.03, 0.03), ((-0.2, -0.3, 3.55), 0.025, 0.025)], METAL, sides=6)
    flag = [((-0.17, -0.42, 1.25), 0.09, 0.05), ((-0.2, -0.5, 1.75), 0.27, 0.08), ((-0.2, -0.45, 2.3), 0.24, 0.09), ((-0.2, -0.38, 2.9), 0.13, 0.07), ((-0.2, -0.31, 3.4), 0.03, 0.03)]
    limb(clay, flag, METAL, sides=8, up=(1, 0, 0))
    melt(bronze, clay, 0.02, 2100, soften=1, scale=GROUP)
    beam(bronze, (0.0, 0.62 * GROUP, 2.13 * GROUP), (-0.1, 0.5 * GROUP, 2.85 * GROUP), 0.05, METAL, end_thickness=0.015)


def officer(clay):
    place = clay.at(-0.05, 0.4, 0.28, 10)
    hips, neck = Vector((0, 0, 0.95)), Vector((0.03, 0, 1.47))
    torso(place, hips, neck, METAL, hem=(0, 0, 0.72), flare=1.1)
    left, right = shoulders(neck)
    arm(place, left, (0.02, 0.24, 1.85), (0.2, 1, 0), METAL, METAL, fist=True)
    arm(place, right, (0.22, -0.3, 1.0), (-0.5, -1, 0), METAL, METAL, fist=True)
    for side in (-1, 1):
        leg(place, (0, side * 0.09, 0.92), (side * 0.14, side * 0.12, 0.08), (1, 0, 0), METAL, METAL)
    head = Head(place, (0.07, 0, 1.63), pitch=8)
    head.face(METAL, neck=neck)
    head.hair(METAL)


def crouched(clay):
    hips, neck = Vector((-0.1, 0, 0.5)), Vector((0.12, 0, 0.98))
    torso(clay, hips, neck, METAL, stout=1.1)
    left, right = shoulders(neck)
    arm(clay, left, (0.5, 0.06, 0.78), (0, 1, -0.6), METAL, METAL, fist=True)
    arm(clay, right, (0.3, -0.14, 0.68), (-0.4, -1, -0.5), METAL, METAL, fist=True)
    leg(clay, (-0.08, 0.1, 0.48), (0.3, 0.14, 0.08), (0.6, 0, 1), METAL, METAL)
    leg(clay, (-0.08, -0.1, 0.46), (-0.4, -0.12, 0.12), (1, 0, -0.2), METAL, METAL)
    head = Head(clay, (0.2, 0, 1.13), pitch=4)
    head.face(METAL, neck=neck)
    if clay.frame.translation.y > 0:
        head.hat(METAL, crown=0.14, brim=0.1)
    else:
        head.hair(METAL)
    limb(clay, [((0.05, -0.2, 0.55), 0.02, 0.025), ((0.75, 0.15, 0.95), 0.014, 0.014)], METAL, sides=6)
