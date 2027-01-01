"""The small cross of O Campiño, behind Santa María."""
from monuments.bronze import STONE
from monuments.spot import Spot
from monuments.stone_cross import capital, christ, cross, finished, shaft, virgin
from monuments.stonework import steps
from shapes.model import Model

SPOT = Spot(42.434019, -8.647553, 0, 1.2, 4.9)


def build():
    stone = Model()
    top = steps(stone, [1.2, 0.85, 0.5], 0.22, STONE, sides=8)
    shaft(stone, top, 3.2, 0.14)
    capital(stone, 3.2, 0.24, 0.36)
    arms = cross(stone, 3.56, 1.32, 0.45, 0.08, ends="carved")
    christ(stone, arms, 0.45, 0.52, 800)
    virgin(stone, 3.58, 0.48, 450)
    return finished("cruceiro-campino", stone)
