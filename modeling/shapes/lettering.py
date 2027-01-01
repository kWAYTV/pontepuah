"""Names carved or fixed on buildings, in plain capitals."""
from shapes.palette import IRON
from shapes.walls import panel

# Straight strokes from point to point, on a grid two units wide and four high.
LETTERS = {
    "A": ((0, 0, 1, 4), (1, 4, 2, 0), (0.4, 1.5, 1.6, 1.5)),
    "B": ((0, 0, 0, 4), (0, 4, 1.7, 4), (1.7, 4, 1.7, 2.2), (0, 2.1, 2, 2.1), (2, 2, 2, 0), (2, 0, 0, 0)),
    "C": ((2, 0, 0, 0), (0, 0, 0, 4), (0, 4, 2, 4)),
    "D": ((0, 0, 0, 4), (0, 4, 1.4, 4), (1.4, 4, 2, 3), (2, 3, 2, 1), (2, 1, 1.4, 0), (1.4, 0, 0, 0)),
    "E": ((0, 0, 0, 4), (0, 0, 2, 0), (0, 2, 1.6, 2), (0, 4, 2, 4)),
    "F": ((0, 0, 0, 4), (0, 2, 1.6, 2), (0, 4, 2, 4)),
    "G": ((2, 4, 0, 4), (0, 4, 0, 0), (0, 0, 2, 0), (2, 0, 2, 1.8), (2, 1.8, 1, 1.8)),
    "H": ((0, 0, 0, 4), (2, 0, 2, 4), (0, 2, 2, 2)),
    "I": ((1, 0, 1, 4),),
    "K": ((0, 0, 0, 4), (0, 1.8, 2, 4), (0.5, 2.3, 2, 0)),
    "L": ((0, 0, 0, 4), (0, 0, 2, 0)),
    "M": ((0, 0, 0, 4), (0, 4, 1, 1.6), (1, 1.6, 2, 4), (2, 4, 2, 0)),
    "N": ((0, 0, 0, 4), (0, 4, 2, 0), (2, 0, 2, 4)),
    "O": ((0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 0), (2, 0, 0, 0)),
    "P": ((0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 2), (2, 2, 0, 2)),
    "R": ((0, 0, 0, 4), (0, 4, 2, 4), (2, 4, 2, 2), (2, 2, 0, 2), (0.8, 2, 2, 0)),
    "S": ((0, 0, 2, 0), (2, 0, 2, 2), (2, 2, 0, 2), (0, 2, 0, 4), (0, 4, 2, 4)),
    "T": ((1, 0, 1, 4), (0, 4, 2, 4)),
    "V": ((0, 4, 1, 0), (1, 0, 2, 4)),
    "U": ((0, 4, 0, 0), (0, 0, 2, 0), (2, 0, 2, 4)),
    "X": ((0, 0, 2, 4), (0, 4, 2, 0)),
    "8": ((0, 0, 0, 4), (2, 0, 2, 4), (0, 0, 2, 0), (0, 2, 2, 2), (0, 4, 2, 4)),
}
ADVANCE = 3.1
HALF_STROKE = 0.28


def lettering(wall, text, u, v, height, color=IRON, reach=0.05):
    """Centred on `u`, standing on `v`. Spaces leave a gap."""
    unit = height / 4
    start = u - len(text) * unit * ADVANCE / 2
    for i, letter in enumerate(text):
        for x0, z0, x1, z1 in LETTERS.get(letter, ()):
            length = ((x1 - x0) ** 2 + (z1 - z0) ** 2) ** 0.5
            nx, nz = -(z1 - z0) / length * HALF_STROKE, (x1 - x0) / length * HALF_STROKE
            stroke = [(x0 - nx, z0 - nz), (x1 - nx, z1 - nz), (x1 + nx, z1 + nz), (x0 + nx, z0 + nz)]
            panel(wall, [(start + i * unit * ADVANCE + x * unit, v + z * unit) for x, z in stroke], color, reach)
