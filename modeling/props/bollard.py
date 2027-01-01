"""The iron bollard that keeps cars off the pavement."""
from shapes.model import Model
from shapes.palette import IRON, srgb
from shapes.solids import lathe

BAND = srgb("b9bdbe")


def build():
    bollard = Model()
    lathe(bollard, [(0.1, -0.1), (0.1, 0.05), (0.06, 0.09), (0.052, 0.72), (0.07, 0.74), (0.07, 0.77), (0.05, 0.79)], 12, IRON)
    lathe(bollard, [(0.05, 0.79), (0.066, 0.83), (0.062, 0.88), (0.035, 0.915), (0, 0.925)], 12, IRON)
    lathe(bollard, [(0.0555, 0.6), (0.0545, 0.67)], 12, BAND)
    return {"bollard": bollard}
