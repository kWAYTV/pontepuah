"""The cross of Praza da Leña."""
from monuments.bronze import STONE, STONE_PALE
from monuments.spot import Spot
from monuments.stone_cross import capital, christ, cross, finished, shaft, virgin
from monuments.stonework import steps, tapered
from shapes.model import Model

SPOT = Spot(42.432651, -8.643274, 300, 1.9, 6.4)


def build():
    stone = Model()
    top = steps(stone, [1.95, 1.5, 1.08, 0.7], 0.2, STONE)
    tapered(stone, [(0.44, top), (0.44, top + 0.06), (0.4, top + 0.1), (0.4, top + 0.62), (0.44, top + 0.66), (0.44, top + 0.74)], STONE_PALE)
    foot = top + 0.74
    shaft(stone, foot, 4.35, 0.155)
    capital(stone, 4.35, 0.27, 0.42)
    arms = cross(stone, 4.77, 1.55, 0.5)
    christ(stone, arms, 0.5, 0.6)
    virgin(stone, 4.8, 0.56)
    return finished("cruceiro-lena", stone)
