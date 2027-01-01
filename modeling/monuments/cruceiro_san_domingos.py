"""The cross beside the ruins of San Domingos."""
from monuments.bronze import STONE_DARK
from monuments.spot import Spot
from monuments.stone_cross import capital, christ, cross, finished, shaft
from monuments.stonework import steps, tapered
from shapes.model import Model

SPOT = Spot(42.431316, -8.646957, 90, 1.35, 5.1)


def build():
    stone = Model()
    top = steps(stone, [1.35, 0.95, 0.6], 0.2, STONE_DARK)
    tapered(stone, [(0.38, top), (0.38, top + 0.4), (0.32, top + 0.48)], STONE_DARK)
    shaft(stone, top + 0.48, 3.4, 0.145)
    capital(stone, 3.4, 0.25, 0.36)
    arms = cross(stone, 3.76, 1.3, 0.44, 0.08)
    christ(stone, arms, 0.44, 0.52)
    return finished("cruceiro-san-domingos", stone)
