"""A steel litter bin with a lid, on a short post."""
from math import cos, pi, sin

from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import box, lathe

BODY, DARK, RIM = srgb("3f4a45"), srgb("15181a"), srgb("8d9396")


def build():
    litter = Model()
    lathe(litter, [(0.17, -0.05), (0.17, 0.03), (0.05, 0.05), (0.05, 0.16)], 12, DARK)
    lathe(litter, [(0.0, 0.15), (0.19, 0.15), (0.225, 0.22), (0.235, 0.78), (0.245, 0.79), (0.245, 0.83), (0.215, 0.83), (0.205, 0.68), (0, 0.68)], 16, BODY)
    lathe(litter, [(0.238, 0.6), (0.238, 0.64)], 16, RIM)
    for i in range(3):
        a = 2 * pi * i / 3 + 0.5
        box(litter.at(0.215 * cos(a), 0.215 * sin(a), 0, 120 * i + 28.6), (-0.012, -0.03, 0.8), (0.012, 0.03, 1.0), DARK)
    lathe(litter, [(0, 0.985), (0.25, 0.985), (0.25, 1.01), (0.17, 1.07), (0, 1.09)], 16, BODY)
    return {"bin": litter}
