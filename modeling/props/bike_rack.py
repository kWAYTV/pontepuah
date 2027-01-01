"""Three steel hoops to lock bicycles, one behind another along y."""
from shapes.limbs import pipe
from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import lathe

STEEL = srgb("a3a8ab")


def build():
    rack = Model()
    for y in (-0.9, 0, 0.9):
        hoop = [(-0.36, y, -0.05), (-0.36, y, 0.62), (-0.33, y, 0.74), (-0.24, y, 0.8), (0.24, y, 0.8), (0.33, y, 0.74), (0.36, y, 0.62), (0.36, y, -0.05)]
        pipe(rack, hoop, 0.025, STEEL, sides=8)
        for x in (-0.36, 0.36):
            lathe(rack.at(x, y), [(0.07, -0.02), (0.07, 0.012), (0.03, 0.012)], 10, STEEL)
    return {"bike-rack": rack}
