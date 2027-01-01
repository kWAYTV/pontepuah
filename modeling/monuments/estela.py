"""Estela, by Ulrich Rückriem: one tall block of granite, split and put together again."""
from monuments.bronze import MOSS, STONE, STONE_PALE
from monuments.spot import Spot
from shapes.clay import lump, melt
from shapes.limbs import limb
from shapes.model import Model
from shapes.patina import aged
from shapes.solids import lathe

SPOT = Spot(42.438696, -8.633541, 20, 0.85, 6.2)


def build():
    stone = Model()
    for low, high, color in ((-0.3, 1.52, STONE), (1.54, 4.3, STONE_PALE), (4.32, 6.2, STONE)):
        block, half = lump(), 0.6
        limb(block, [((0, 0, z), half, half * 0.94) for z in (low, (low + high) / 2, high)], color, sides=4, up=(1, 1, 0))
        melt(stone, block, 0.055, 420, soften=0, roughness=0.055, rough_size=0.5)
    lathe(stone, [(0.3, 1.3), (0.3, 4.5)], 8, STONE)
    return {"estela": aged(stone, 0.6, 0.7, MOSS, 0.3, 0.2)}
