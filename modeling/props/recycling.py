"""The row of containers on every other corner: rest, paper, packaging and the glass igloo. They open towards +x."""
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import box, lathe, loft

DARK, LID = srgb("1b1e20"), srgb("2c3032")
GREY, BLUE, YELLOW, GREEN = srgb("51585a"), srgb("1f5fa8"), srgb("e2b21c"), srgb("2f7d43")


def build():
    row = Model()
    for y, body, lid in ((-2.55, GREY, srgb("d9762b")), (-0.85, BLUE, BLUE), (0.85, YELLOW, YELLOW)):
        container(row.at(0, y), body, lid)
    igloo(row.at(0, 2.45))
    return {"recycling": row}


def container(row, body, lid):
    levels = [(0.08, 1.02, 1.42), (0.3, 1.12, 1.5), (1.15, 1.2, 1.52)]
    loft(row, [[(x, y, z) for x, y in rectangle(deep, wide, 0, -wide / 2)] for z, deep, wide in levels], body)
    top = [(1.15, 1.26, 1.58, 0), (1.22, 1.26, 1.58, 0), (1.45, 1.0, 1.5, -0.1), (1.58, 0.5, 1.3, -0.16)]
    loft(row, [[(x + move, y, z) for x, y in rectangle(deep, wide, 0, -wide / 2)] for z, deep, wide, move in top], tuple(c * 0.85 for c in lid), start_cap=True, end_cap=True)
    for y in (-0.5, 0.5):
        for x in (-0.38, 0.38):
            box(row, (x - 0.09, y - 0.06, -0.03), (x + 0.09, y + 0.06, 0.1), DARK)
        box(row, (0.5, y - 0.05, 0.25), (0.6, y + 0.05, 1.1), tuple(c * 0.8 for c in body))
    mouth = [(0.462, -0.3, 1.31), (0.462, 0.3, 1.31), (0.37, 0.3, 1.415), (0.37, -0.3, 1.415)]
    row.face([(x + 0.02, y, z + 0.02) for x, y, z in mouth], DARK)
    row.face([(0.592, -0.22, 0.55), (0.592, 0.22, 0.55), (0.602, 0.22, 0.95), (0.602, -0.22, 0.95)], WHITE)


def igloo(row):
    lathe(row, [(0.62, -0.03), (0.68, 0.12), (0.72, 0.6), (0.68, 1.0), (0.55, 1.35), (0.3, 1.58), (0.1, 1.64), (0, 1.64)], 14, GREEN)
    box(row, (-0.05, -0.12, 1.62), (0.05, 0.12, 1.74), LID)
    for side in (0, 180):
        hole = row.at(0, 0, 0, side)
        mouth = [(0.665, 0.0, 1.17), (0.65, 0.12, 1.17), (0.612, 0.13, 1.3), (0.6, 0.0, 1.33), (0.612, -0.13, 1.3), (0.65, -0.12, 1.17)]
        hole.face(mouth, DARK)
    row.face([(0.732, -0.18, 0.5), (0.732, 0.18, 0.5), (0.716, 0.18, 0.86), (0.716, -0.18, 0.86)], WHITE)
