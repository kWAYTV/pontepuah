"""Two metres of steel railing along x, for bridges and river banks. Modules share their end posts."""
from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import beam, box

STEEL = srgb("59616a")
RAIL = srgb("7b838b")
HALF, HEIGHT = 1.0, 1.05


def build():
    railing = Model()
    box(railing, (-HALF - 0.03, -0.03, -0.15), (-HALF + 0.03, 0.03, HEIGHT - 0.03), STEEL)
    box(railing, (-HALF - 0.07, -0.07, 0), (-HALF + 0.07, 0.07, 0.02), STEEL)
    beam(railing, (-HALF, 0, HEIGHT), (HALF, 0, HEIGHT), 0.07, RAIL, sides=8)
    for z in (0.12, 0.9):
        box(railing, (-HALF + 0.03, -0.018, z), (HALF - 0.03, 0.018, z + 0.035), STEEL, underside=True)
    count = 15
    for i in range(count):
        x = -HALF + (i + 1) * 2 * HALF / (count + 1)
        box(railing, (x - 0.009, -0.009, 0.155), (x + 0.009, 0.009, 0.9), STEEL)
    return {"railing": railing}
