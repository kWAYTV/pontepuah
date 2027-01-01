"""The tribute to Dr Manuel Barreiro Cabanelas, by Francisco Asorey: a gaunt man who folds his arms and rests one leg
on a tree stump, on a tall pedestal in front of the provincial hospital."""
from mathutils import Vector

from monuments.bronze import MOSS, STONE, STONE_PALE
from monuments.spot import Spot
from monuments.stonework import inscription, tapered
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, shoulders, torso
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import ellipsoid

SPOT = Spot(42.429122, -8.637479, 180, 0.8, 4.3)
LETTERS = srgb("35302b")
TOP = 2.15


def build():
    stone = Model()
    tapered(stone, [(0.7, -0.2), (0.7, 0.1), (0.56, 0.16), (0.52, 1.9), (0.6, 1.98), (0.64, 2.02), (0.64, TOP)], STONE_PALE)
    ellipsoid(stone, (0.53, 0, 1.6), (0.05, 0.11, 0.15), LETTERS, rings=6, sides=10)
    inscription(stone, lambda u, v: (0.545 + (1.35 - 1.0 - v) * 0.02 + 0.006, u, 1.0 + v), 3, 0.6, 0.36, LETTERS)
    man(stone.at(0, 0, TOP - 0.02))
    return {"manuel-barreiro": aged(stone, 0.5, 0.75, MOSS, 0.32, 0.16)}


def man(stone):
    clay, hips, neck = lump(), Vector((-0.05, 0.0, 1.0)), Vector((0.0, 0.0, 1.49))
    torso(clay, hips, neck, STONE, broad=0.94, stout=0.9)
    limb(clay, [((-0.03, 0, 0.84), 0.17, 0.14), ((-0.04, 0, 0.96), 0.18, 0.135), ((-0.04, 0, 1.03), 0.165, 0.12)], STONE, sides=12, up=(1, 0, 0))
    limb(clay, [((0.1, -0.12, 0.98), 0.03, 0.03), ((0.15, 0.03, 0.9), 0.045, 0.03), ((0.12, 0.17, 0.94), 0.03, 0.03)], STONE)
    left, right = shoulders(neck)
    arm(clay, right, (0.19, 0.08, 1.13), (0.2, -1, -0.6), STONE, STONE, bare=True, fist=True, reach=(-0.2, 1, 0.1))
    arm(clay, left, (0.21, -0.06, 1.24), (0.2, 1, -0.4), STONE, STONE, bare=True, fist=True, reach=(-0.1, -1, 0.3))
    leg(clay, (-0.05, -0.09, 0.95), (0.0, -0.12, 0.1), (1, 0, 0), STONE, STONE, bare=True)
    leg(clay, (-0.05, 0.09, 0.95), (0.2, 0.2, 0.5), (1, 0.4, 0.7), STONE, STONE, bare=True, toes=(0.8, 0.1, -0.7))
    stump = [((-0.22, 0.05, 0.0), 0.32, 0.3), ((-0.24, 0.05, 0.3), 0.2, 0.19), ((-0.24, 0.04, 0.7), 0.17, 0.16), ((-0.22, 0.03, 0.86), 0.16, 0.13)]
    limb(clay, stump, STONE, sides=10, up=(1, 0, 0))
    for middle, radii in (((0, 0, 0.02), (0.48, 0.48, 0.12)), ((0.12, 0.22, 0.22), (0.2, 0.2, 0.24)), ((-0.1, -0.25, 0.1), (0.25, 0.18, 0.14))):
        ellipsoid(clay, middle, radii, STONE, rings=7, sides=12)
    head = Head(clay, (0.05, 0, 1.67), yaw=-40, pitch=8)
    head.face(STONE, neck=neck)
    head.hair(STONE, back=0.13)
    head.beard(STONE, 0.03, 0.5)
    melt(stone, clay, 0.0105, 4200, soften=1, scale=1.2)
