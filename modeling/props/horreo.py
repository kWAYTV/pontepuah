"""A Galician granary: granite legs with mushroom caps, slatted stone walls and a tiled roof with cross and pinnacle."""
from monuments.bronze import MOSS, STONE, STONE_DARK, STONE_PALE
from monuments.stonework import tapered
from shapes.model import Model
from shapes.palette import TERRACOTTA, srgb
from shapes.patina import aged
from shapes.solids import box, loft

HALF, SIDE = 2.0, 0.62
FLOOR, EAVES, RIDGE = 1.25, 2.75, 3.3
BAYS = 3


def build():
    stone = Model()
    legs(stone)
    walls(stone)
    roof(stone)
    return {"horreo": aged(stone, 0.5, 0.65, MOSS, 0.35, 0.16)}


def legs(stone):
    for i in range(BAYS + 1):
        x = -HALF + 0.15 + i * (2 * HALF - 0.3) / BAYS
        for y in (-0.42, 0.42):
            tapered(stone.at(x, y), [(0.14, -0.3), (0.1, 0.85)], STONE)
            tapered(stone.at(x, y), [(0.1, 0.85), (0.3, 0.88), (0.3, 0.95), (0.14, 1.02)], STONE_PALE, sides=8)
    for y in (-0.42, 0.42):
        box(stone, (-HALF, y - 0.12, 1.02), (HALF, y + 0.12, FLOOR), STONE, underside=True)


def walls(stone):
    dark = srgb("2a2622")
    box(stone, (-HALF + 0.08, -SIDE + 0.09, FLOOR), (HALF - 0.08, SIDE - 0.09, EAVES), dark, underside=True)
    for y in (-SIDE, SIDE):
        low, high = sorted((y, y * 0.84))
        for i in range(BAYS + 1):
            x = -HALF + i * (2 * HALF - 0.2) / BAYS
            box(stone, (x, low, FLOOR), (x + 0.2, high, EAVES), STONE_PALE)
        for z in (FLOOR, EAVES - 0.14):
            box(stone, (-HALF, low - 0.01, z), (HALF, high + 0.01, z + 0.14), STONE, underside=True)
        for bay in range(BAYS):
            start = -HALF + 0.2 + bay * (2 * HALF - 0.2) / BAYS
            for k in range(6):
                x = start + 0.04 + k * 0.18
                box(stone, (x, low + 0.02, FLOOR + 0.14), (x + 0.12, high, EAVES - 0.14), STONE)
    for end in (-1, 1):
        low, high = sorted((end * HALF, end * (HALF - 0.12)))
        gable(stone, end)
        box(stone, (low, -SIDE + 0.0, FLOOR), (high, SIDE, EAVES), STONE_PALE)
        x = end * (HALF + 0.015)
        low, high = sorted((x, end * HALF))
        box(stone, (low, -0.26, FLOOR + 0.16), (high, 0.26, EAVES - 0.2), srgb("5a3b2a"), underside=True)


def gable(stone, end):
    outline = [(-SIDE - 0.05, EAVES), (SIDE + 0.05, EAVES), (0, RIDGE - 0.06)]
    out, back = end * (HALF + 0.02), end * (HALF - 0.14)
    front = [(out, y, z) for y, z in outline]
    rear = [(back, y, z) for y, z in outline]
    loft(stone, [rear, front] if end > 0 else [rear[::-1], front[::-1]], STONE_PALE, end_cap=True)
    top = stone.at(end * (HALF - 0.08), 0, RIDGE - 0.05)
    if end > 0:
        box(top, (-0.05, -0.05, 0), (0.05, 0.05, 0.55), STONE_DARK)
        box(top, (-0.045, -0.18, 0.3), (0.045, 0.18, 0.4), STONE_DARK, underside=True)
    else:
        tapered(top, [(0.09, 0), (0.05, 0.1), (0.11, 0.2), (0.0001, 0.55)], STONE_DARK)


def roof(stone):
    rows, reach, eaves = 14, SIDE + 0.22, EAVES - 0.07
    for side in (-1, 1):
        for i in range(rows):
            x0 = -HALF + 0.03 + i * (2 * HALF - 0.06) / rows
            x1 = x0 + (2 * HALF - 0.06) / rows
            middle, lift = (x0 + x1) / 2, 0.055
            shade = tuple(c * (0.88 + 0.1 * ((i * 5) % 4)) for c in TERRACOTTA)
            low = [(x0, side * reach, eaves), (middle, side * reach, eaves + lift), (x1, side * reach, eaves)]
            high = [(x, 0, RIDGE + (z - eaves)) for x, _, z in low]
            for a, b, c, d in ((low[0], low[1], high[1], high[0]), (low[1], low[2], high[2], high[1])):
                stone.face([a, b, c, d] if side < 0 else [d, c, b, a], shade)
        edge = [(-HALF, side * reach, eaves), (HALF, side * reach, eaves), (HALF, side * SIDE * 0.9, EAVES), (-HALF, side * SIDE * 0.9, EAVES)]
        stone.face(edge[::-1] if side < 0 else edge, STONE_DARK)
    box(stone, (-HALF + 0.05, -0.08, RIDGE), (HALF - 0.05, 0.08, RIDGE + 0.09), TERRACOTTA)
