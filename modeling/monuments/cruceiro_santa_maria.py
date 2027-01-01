"""The slender cross in front of Santa María a Maior, with a square shaft and a richly carved head."""
from monuments.bronze import STONE, STONE_PALE
from monuments.spot import Spot
from monuments.stone_cross import christ, cross, finished, virgin
from monuments.stonework import steps, tapered
from shapes.model import Model
from shapes.solids import box, ellipsoid

SPOT = Spot(42.433559, -8.647582, 190, 1.7, 6.9)


def build():
    stone = Model()
    top = steps(stone, [1.7, 1.32, 0.95, 0.62], 0.19, STONE, sides=8)
    tapered(stone, [(0.36, top), (0.36, top + 0.2), (0.24, top + 0.32), (0.2, top + 0.36), (0.165, 4.7), (0.2, 4.75), (0.2, 4.82)], STONE)
    box(stone, (-0.27, -0.27, 4.82), (0.27, 0.27, 5.3), STONE, underside=True)
    for z in (4.8, 5.22):
        box(stone, (-0.31, -0.31, z), (0.31, 0.31, z + 0.09), STONE_PALE, underside=True)
    for i in range(4):
        side = stone.at(0, 0, 0, 90 * i)
        for y, z, r in ((0, 5.06, 0.09), (-0.16, 5.0, 0.06), (0.16, 5.0, 0.06), (-0.14, 5.14, 0.05), (0.14, 5.14, 0.05)):
            ellipsoid(side, (0.27, y, z), (0.045, r, r), STONE_PALE, rings=5, sides=7)
    arms = cross(stone, 5.3, 1.5, 0.56, ends="carved")
    christ(stone, arms, 0.5, 0.56)
    virgin(stone, 5.32, 0.5)
    return finished("cruceiro-santa-maria", stone)
