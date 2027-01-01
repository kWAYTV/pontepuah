"""O Fiel Contraste, by Ramón Conde: a strongman who holds the public scales."""
from mathutils import Vector

from monuments.bronze import RUST, VERDIGRIS, folds
from monuments.spot import Spot
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, shoulders, torso
from shapes.limbs import limb, torus
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import beam, box, ellipsoid

SPOT = Spot(42.43209, -8.646679, 200, 0.8, 2.25)
SCALE = 1.24
SKIN, CLOTH = srgb("44483f"), srgb("55604f")


def build():
    statue, clay, top = Model(), lump(), lump()
    hips, neck = Vector((-0.01, 0, 1.0)), Vector((-0.01, 0, 1.49))
    torso(clay, hips, neck, SKIN, broad=1.14, stout=1.12)
    muscles(clay)
    left, right = shoulders(neck, width=0.225, drop=0.08)
    arm(clay, left, (0.5, 0.36, 1.45), (0, 1, -0.3), SKIN, SKIN, bare=True, fist=True, thick=1.45)
    arm(clay, right, (0.06, -0.21, 1.03), (-0.5, -1, 0), SKIN, SKIN, bare=True, thick=1.45, reach=(0.6, 0.9, -0.3), palm=(-1, 0, 0))
    trousers(clay)
    head = Head(top, (0.03, 0, 1.655), pitch=-2, size=0.98)
    head.face(SKIN, neck=(0, 0, 1.45), strong=1.3)
    ellipsoid(head.clay, (-0.02, 0, 0.045), (0.09, 0.076, 0.082), SKIN, rings=10, sides=14)
    melt(statue, clay, 0.0085, 3000, soften=1, scale=SCALE)
    melt(statue, top, 0.0048, 1000, soften=1, scale=SCALE)
    scales(statue)
    return {"fiel-contraste": aged(statue, 0.35, 0.75, VERDIGRIS, 0.16)}


def muscles(clay):
    for side in (-1, 1):
        ellipsoid(clay, (0.115, side * 0.088, 1.345), (0.055, 0.095, 0.07), SKIN, rings=8, sides=12)
        ellipsoid(clay, (0, side * 0.215, 1.4), (0.08, 0.08, 0.085), SKIN, rings=8, sides=12)
        ellipsoid(clay, (-0.02, side * 0.1, 1.47), (0.06, 0.09, 0.045), SKIN, rings=6, sides=10)
        ellipsoid(clay, (-0.1, side * 0.13, 1.28), (0.06, 0.08, 0.13), SKIN, rings=8, sides=10)
        for z in (1.23, 1.155, 1.08):
            ellipsoid(clay, (0.125, side * 0.043, z), (0.024, 0.04, 0.036), SKIN, rings=6, sides=8)


def trousers(clay):
    limb(clay, [((0, 0, 0.9), 0.185, 0.14), ((0, 0, 1.0), 0.185, 0.137), ((0, 0, 1.045), 0.182, 0.135), ((0, 0, 1.06), 0.17, 0.125)], CLOTH, sides=16, up=(1, 0, 0))
    leg(clay, (0, -0.095, 0.93), (0.06, -0.2, 0.08), (1, 0, 0), CLOTH, SKIN, toes=(1, -0.45, 0), thick=1.15, wide=1.3)
    leg(clay, (0, 0.095, 0.93), (0.02, 0.18, 0.08), (1, 0, 0), CLOTH, SKIN, toes=(1, 0.35, 0), thick=1.15, wide=1.3)
    for side in (-1, 1):
        pleats = [((0.12, side * 0.05, 1.0), (0.13, side * 0.12, 0.6)), ((0.11, side * 0.11, 0.99), (0.1, side * 0.2, 0.62))]
        pleats += [((0.13, side * 0.1, 0.35), (0.12, side * 0.21, 0.24)), ((0.12, side * 0.16, 0.26), (0.14, side * 0.24, 0.14))]
        folds(clay, pleats, CLOTH, 0.016)


def scales(statue):
    """A steelyard hanging from his left hand: hook, beam, sliding weight and pan."""
    ring = statue.at(0.555 * SCALE, 0.4 * SCALE, 1.44 * SCALE - 0.1)
    torus(ring, (0, 0, 0), 0.095, 0.014, RUST, axis="x", sides=14, tube=5)
    box(ring, (-0.016, -0.03, -0.17), (0.016, 0.03, -0.09), RUST, underside=True)
    box(ring, (-0.014, -0.62, -0.2), (0.014, 0.42, -0.165), RUST, underside=True)
    box(ring, (-0.035, -0.5, -0.42), (0.035, -0.42, -0.2), RUST, underside=True)
    for u in (-0.13, 0.13):
        beam(ring, (0, 0.38, -0.2), (0, 0.38 + u, -0.58), 0.014, RUST)
    limb(ring, [((0, 0.38, -0.64), 0.06, 0.06), ((0, 0.38, -0.6), 0.15, 0.12), ((0, 0.38, -0.575), 0.16, 0.13)], RUST, sides=10)
    for u, size in ((-0.06, 0.05), (0.03, 0.06), (0.09, 0.04)):
        ellipsoid(ring, (0, 0.38 + u, -0.55), (size,) * 3, RUST, rings=5, sides=7)
