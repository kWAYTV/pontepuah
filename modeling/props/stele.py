"""An upright granite stone with an inscription."""
from monuments.bronze import MOSS, STONE
from monuments.stonework import inscription
from shapes.clay import lump, melt
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import box


def build():
    stone, clay = Model(), lump()
    box(clay, (-0.13, -0.42, -0.3), (0.13, 0.42, 1.75), STONE, underside=True)
    box(clay, (-0.13, -0.3, 1.7), (0.13, 0.3, 1.9), STONE, underside=True)
    melt(stone, clay, 0.045, 420, soften=2, roughness=0.025, rough_size=0.25)
    box(stone, (0.1, -0.27, 0.85), (0.155, 0.27, 1.5), srgb("5a5750"), underside=True)
    inscription(stone, lambda u, v: (0.159, u, 0.9 + v), 6, 0.46, 0.55, srgb("c9bfa8"))
    return {"stele": aged(stone, 0.35, 0.72, MOSS, 0.35, 0.16)}
