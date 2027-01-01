"""Teucro the archer, legendary founder of the city, holding up his bow. He stands on the corner tower of the old
Café Moderno, so the game must place him on the roof."""
from mathutils import Vector

from monuments.bronze import STONE_PALE, VERDIGRIS
from monuments.spot import Spot
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, shoulders, torso
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import ellipsoid, lathe

SPOT = Spot(42.429149, -8.645935, 330, 0.6, 3.6)
SCALE = 1.7
METAL = srgb("4d6a60")


def build():
    statue, clay = Model(), lump()
    hips, neck = Vector((0, 0, 0.98)), Vector((0.0, 0.05, 1.48))
    torso(clay, hips, neck, METAL, broad=0.92, stout=0.92)
    muscles(clay)
    left, right = shoulders(neck)
    arm(clay, right + Vector((0, 0.02, 0.06)), (0.06, -0.2, 2.02), (0.3, -1, 0), METAL, METAL, bare=True, fist=True)
    arm(clay, left, (0.16, 0.33, 1.1), (-0.8, 0.8, 0), METAL, METAL, bare=True, fist=True)
    leg(clay, (0, 0.085, 0.95), (-0.02, 0.05, 0.1), (1, 0, 0), METAL, METAL, bare=True, toes=(1, 0.2, -0.2))
    leg(clay, (0, -0.085, 0.95), (0.05, -0.27, 0.2), (1, -0.6, 0), METAL, METAL, bare=True, toes=(0.7, -0.3, -0.9))
    head = Head(clay, (0.03, 0.08, 1.65), yaw=-25, pitch=14)
    head.face(METAL, neck=neck)
    head.hair(METAL, volume=1.12)
    melt(statue, clay, 0.0085, 4000, soften=1, scale=SCALE)
    bow(statue)
    lathe(statue, [(0.5, -0.1), (0.5, 0.06), (0, 0.06)], 16, STONE_PALE)
    return {"teucro": aged(statue, 0.5, 0.7, VERDIGRIS, 0.35)}


def muscles(clay):
    for side in (-1, 1):
        ellipsoid(clay, (0.1, side * 0.07 + 0.02, 1.34), (0.045, 0.075, 0.06), METAL, rings=6, sides=10)
        ellipsoid(clay, (-0.09, side * 0.08, 0.95), (0.075, 0.085, 0.09), METAL, rings=6, sides=10)
        for z in (1.2, 1.12, 1.04):
            ellipsoid(clay, (0.105, side * 0.035 + 0.01, z), (0.02, 0.032, 0.035), METAL, rings=5, sides=8)


def bow(statue):
    middle = Vector((0.08, -0.2, 2.07)) * SCALE
    for side in (-1, 1):
        reach = [(0, 0, 0.026), (0.35, 0.05, 0.04), (0.75, -0.08, 0.036), (1.15, -0.32, 0.026), (1.42, -0.52, 0.012)]
        limb(statue, [(middle + Vector((0.25 * u, side * u, v)), r, r * 0.7) for u, v, r in reach], METAL, sides=6)
