"""A street bench with cast-iron legs and wooden slats."""
from shapes.model import Model
from shapes.palette import IRON, srgb
from shapes.solids import beam, box

SLAT = srgb("8a5a36")
LENGTH = 1.8


def build():
    bench = Model()
    half = LENGTH / 2
    for x in (-0.16, 0.0, 0.16):
        box(bench, (x - 0.065, -half, 0.42), (x + 0.065, half, 0.46), SLAT, underside=True)
    for x, z in ((-0.27, 0.58), (-0.33, 0.74)):
        box(bench, (x - 0.02, -half, z), (x + 0.02, half, z + 0.12), SLAT, underside=True)
    for y in (-half + 0.25, half - 0.25):
        beam(bench, (0.2, y, 0), (0.16, y, 0.42), 0.07, IRON)
        beam(bench, (-0.28, y, 0), (-0.18, y, 0.42), 0.07, IRON)
        beam(bench, (0.2, y, 0.4), (-0.22, y, 0.4), 0.05, IRON)
        beam(bench, (-0.2, y, 0.4), (-0.36, y, 0.86), 0.05, IRON)
    return {"bench": bench}
