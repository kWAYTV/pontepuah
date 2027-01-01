"""Two metres of the parapet of the Lérez promenade, along x: granite blocks threaded by a thick iron pipe."""
from monuments.bronze import MOSS
from shapes.limbs import pipe
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import loft
from shapes.outlines import rectangle

CONCRETE, PIPE, WORN = srgb("9a958a"), srgb("66625f"), srgb("a9a9a6")


def build():
    stone, iron = Model(), Model()
    block = stone.at(-1.0)
    rings = [[(x, y, z) for x, y in rectangle(0.3 * s, 0.52 * s, 0, -0.26 * s)] for z, s in ((-0.2, 1), (0.6, 1), (0.63, 0.94))]
    loft(block, rings, CONCRETE, end_cap=True)
    pipe(iron, [(-0.86, 0, 0.38), (-0.4, 0, 0.38), (0.1, 0, 0.38), (0.5, 0, 0.38), (0.86, 0, 0.38)], 0.07, PIPE, sides=10)
    pipe(iron, [(0.12, 0, 0.38), (0.45, 0, 0.38)], 0.072, WORN, sides=10)
    railing = Model()
    railing.faces += aged(stone, 0.4, 0.75, MOSS, 0.25, 0.2).faces + iron.faces
    return {"river-railing": railing}
