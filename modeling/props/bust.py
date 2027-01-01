"""A bronze bust on a granite pedestal, for the ones nobody has modelled yet."""
from monuments.bronze import BRONZE, MOSS, STONE_PALE
from monuments.stonework import inscription, tapered
from shapes.clay import lump, melt
from shapes.figure import Head
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged

TOP = 1.5


def build():
    bust, clay = Model(), lump()
    tapered(bust, [(0.42, -0.2), (0.42, 0.14), (0.3, 0.2), (0.25, TOP - 0.16), (0.32, TOP - 0.08), (0.32, TOP)], STONE_PALE)
    inscription(bust, lambda u, v: (0.3 - (0.75 + v - 0.2) * 0.0439 + 0.006, u, 0.75 + v), 3, 0.38, 0.3, srgb("4a443c"))
    chest = [((0, 0, 0), 0.13, 0.1), ((0, 0, 0.05), 0.1, 0.08), ((0, 0, 0.12), 0.2, 0.12), ((0, 0, 0.26), 0.25, 0.13), ((-0.01, 0, 0.36), 0.2, 0.11), ((-0.01, 0, 0.42), 0.1, 0.085), ((0, 0, 0.52), 0.07, 0.072)]
    limb(clay, chest, BRONZE, sides=14, up=(1, 0, 0))
    head = Head(clay, (0.03, 0, 0.6), size=1.15)
    head.face(BRONZE, neck=(-0.01, 0, 0.36))
    head.hair(BRONZE)
    head.moustache(BRONZE)
    melt(bust.at(0, 0, TOP - 0.01), clay, 0.0085, 1500, soften=1)
    return {"bust": aged(bust, 0.35, 0.72, MOSS, 0.1)}
