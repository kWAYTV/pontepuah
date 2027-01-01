"""The violinist Manuel Quiroga, by Francisco Asorey (1949): a granite head on a pillar before a mossy slab."""
from monuments.bronze import MOSS, STONE, STONE_PALE
from monuments.spot import Spot
from monuments.stonework import inscription
from shapes.clay import lump, melt
from shapes.figure import Head
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import beam, box, loft

SPOT = Spot(42.431395, -8.648637, 90, 1.35, 3.0)
PLAQUE, RED = srgb("33433e"), srgb("8c4a35")


def build():
    slab, front = Model(), Model()
    box(slab, (-1.3, -1.8, -0.3), (1.5, 1.8, 0.08), STONE)
    levels = [(1.24, 0.08), (1.2, 0.24), (1.14, 0.98), (1.13, 1.0), (1.14, 1.02), (1.05, 1.92), (1.04, 1.94), (1.05, 1.96), (0.95, 2.9)]
    rings = [[(-0.75 + (z * 0.09), -half, z), (0.1 - z * 0.04, -half, z), (0.1 - z * 0.04, half, z), (-0.75 + (z * 0.09), half, z)] for half, z in levels]
    loft(slab, rings, STONE, end_cap=True)
    loft(front, [[(0.0, -half, z), (depth, -half, z), (depth, half, z), (0.0, half, z)] for half, depth, z in ((0.33, 0.62, 0.08), (0.27, 0.52, 2.12))], STONE_PALE, end_cap=True)
    face = front.at(0.525, 0, 0)
    box(face, (-0.02, -0.225, 1.42), (0.04, 0.225, 2.06), PLAQUE, underside=True)
    inscription(face, lambda u, v: (0.044, u, 1.75 + v), 5, 0.38, 0.28, srgb("8b8a62"))
    violin(face)
    inscription(face, lambda u, v: (0.095 - (0.55 + v) * 0.049 + 0.01, u, 0.55 + v), 5, 0.42, 0.78, RED)
    bust(front.at(0.27, 0, 2.08))
    monument = Model()
    monument.faces += aged(slab, 0.8, 0.6, MOSS, 0.75, 0.25).faces
    monument.faces += aged(front, 0.35, 0.7, MOSS, 0.12).faces
    return {"manuel-quiroga": monument}


def violin(face):
    beam(face, (0.05, -0.12, 1.5), (0.05, 0.0, 1.6), 0.07, srgb("5f6b55"), sides=6)
    beam(face, (0.05, 0.0, 1.6), (0.05, 0.13, 1.7), 0.022, srgb("5f6b55"))


def bust(front):
    clay = lump()
    limb(clay, [((0, 0, 0), 0.24, 0.17), ((0, 0, 0.1), 0.25, 0.18), ((-0.01, 0, 0.2), 0.22, 0.15), ((-0.01, 0, 0.27), 0.12, 0.11), ((0.0, 0, 0.38), 0.085, 0.09)], STONE_PALE, sides=14, up=(1, 0, 0), square=0.8)
    head = Head(clay, (0.03, 0, 0.55), yaw=-14, pitch=-6, size=1.42)
    head.face(STONE_PALE, neck=(-0.01, 0, 0.22), strong=1.15)
    head.hair(STONE_PALE, volume=1.06)
    melt(front, clay, 0.0085, 2700, soften=1, roughness=0.004, rough_size=0.04)
