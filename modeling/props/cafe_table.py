"""A table of a pavement café with its four chairs."""
from shapes.limbs import pipe
from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import box, lathe, loft

METAL, TOP, WEAVE = srgb("9da2a4"), srgb("c9ccca"), srgb("7a5a3c")


def build():
    table = Model()
    lathe(table, [(0.0, 0.7), (0.36, 0.7), (0.36, 0.735), (0, 0.735)], 18, TOP)
    lathe(table, [(0.24, 0.0), (0.24, 0.025), (0.035, 0.05), (0.03, 0.7)], 12, METAL)
    for i in range(4):
        chair(table.at(0, 0, 0, 45 + 90 * i).at(0.72, 0, 0, 180 + (6, -9, 4, -3)[i]))
    return {"cafe-table": table}


def chair(table):
    """It looks towards +x."""
    for y in (-0.21, 0.21):
        pipe(table, [(0.21, y, 0), (0.2, y, 0.42), (0.18, y, 0.64), (-0.12, y, 0.66), (-0.2, y, 0.62)], 0.012, METAL, sides=5)
        pipe(table, [(-0.25, y, 0), (-0.19, y, 0.43), (-0.26, y * 0.95, 0.84)], 0.012, METAL, sides=5)
    seat = [[(x, y, z) for x, y in ((-0.2, -0.19), (0.2, -0.2), (0.2, 0.2), (-0.2, 0.19))] for z in (0.415, 0.445)]
    loft(table, seat, WEAVE, start_cap=True, end_cap=True)
    for i in range(3):
        z = 0.54 + i * 0.105
        x = -0.205 - (z - 0.43) * 0.13
        box(table, (x - 0.01, -0.2, z), (x + 0.01, 0.2, z + 0.08), WEAVE, underside=True)
