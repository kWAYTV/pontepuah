"""What a billiard hall needs."""
from math import cos, pi, sin

from venues.furniture import BLACK
from shapes.lettering import lettering
from shapes.outlines import circle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, ellipsoid, lathe
from shapes.walls import panel

CLOTH = srgb("1f7a55")
CUSHION = srgb("17634a")
MAHOGANY = srgb("7a2f20")
BRASS = srgb("b89a5c")
BALLS = [srgb(tone) for tone in ("e8b923", "24489c", "c8342c", "55307c", "e07a25", "1f7a45", "7c2530", "17171a")]
LENGTH, WIDTH, BED = 2.54, 1.42, 0.8


def pool_table(model, is_racked=False, seed=0):
    """Seven feet, along y, with six pockets."""
    for x in (-0.46, 0.46):
        for y in (-0.92, 0.92):
            box(model, (x - 0.11, y - 0.11, 0), (x + 0.11, y + 0.11, 0.5), srgb("1d1a19"))
    box(model, (-WIDTH / 2 + 0.08, -LENGTH / 2 + 0.08, 0.45), (WIDTH / 2 - 0.08, LENGTH / 2 - 0.08, 0.72), srgb("221d1b"), underside=True)
    box(model, (-WIDTH / 2, -LENGTH / 2, 0.72), (WIDTH / 2, LENGTH / 2, BED - 0.01), MAHOGANY, underside=True)
    inner_x, inner_y = WIDTH / 2 - 0.14, LENGTH / 2 - 0.14
    model.face([(-inner_x, -inner_y, BED), (inner_x, -inner_y, BED), (inner_x, inner_y, BED), (-inner_x, inner_y, BED)], CLOTH)
    for side in (-1, 1):
        x0, x1 = sorted((side * inner_x, side * WIDTH / 2))
        box(model, (x0, -LENGTH / 2, BED - 0.02), (x1, LENGTH / 2, BED + 0.05), MAHOGANY)
        c0, c1 = sorted((side * inner_x, side * (inner_x - 0.05)))
        for a, b in ((-inner_y + 0.08, -0.07), (0.07, inner_y - 0.08)):
            box(model, (c0, a, BED), (c1, b, BED + 0.045), CUSHION)
        y0, y1 = sorted((side * inner_y, side * LENGTH / 2))
        box(model, (-WIDTH / 2, y0, BED - 0.02), (WIDTH / 2, y1, BED + 0.05), MAHOGANY)
        d0, d1 = sorted((side * inner_y, side * (inner_y - 0.05)))
        box(model, (-inner_x + 0.08, d0, BED), (inner_x - 0.08, d1, BED + 0.045), CUSHION)
        for y in (-inner_y, 0, inner_y):
            disc(model, side * (inner_x + 0.015), y, BED + 0.052, 0.062, BLACK)
        for y in (-0.85, -0.55, -0.28, 0.28, 0.55, 0.85):
            disc(model, side * (WIDTH / 2 - 0.05), y, BED + 0.053, 0.012, WHITE, 4)
        for end in (-1, 1):
            x, y = side * (WIDTH / 2 - 0.05), end * (LENGTH / 2 - 0.05)
            box(model, (x - 0.06, y - 0.06, BED - 0.09), (x + 0.06, y + 0.06, BED + 0.045), BRASS)
    if is_racked:
        spots = [(0.058 * (k - row / 2), 0.55 + 0.051 * row) for row in range(5) for k in range(row + 1)]
    else:
        spots = [(0.48 * sin(seed + i * 2.4), 0.95 * cos(seed * 2 + i * 1.7)) for i in range(8)]
    for i, (x, y) in enumerate(spots):
        ellipsoid(model, (x, y, BED + 0.029), (0.029,) * 3, BALLS[(i * 3 + seed) % 8], rings=5, sides=8)
    ellipsoid(model, (0.07, -0.62, BED + 0.029), (0.029,) * 3, WHITE, rings=5, sides=8)


def disc(model, x, y, z, radius, color, sides=10):
    model.face([(x + u, y + v, z) for u, v in circle(radius, sides)], color)


def table_lamps(room, glow, ceiling, z=1.72):
    """Two domes of green glass on a brass bar, over a table along y."""
    for y in (-0.55, 0.55):
        beam(room, (0, y, z + 0.34), (0, y, ceiling), 0.02, BRASS, sides=5, caps=False)
        lathe(room.at(0, y, z), [(0.27, 0), (0.26, 0.07), (0.19, 0.18), (0.07, 0.27), (0.03, 0.34), (0, 0.34)], 16, srgb("1c8a5c"))
        lathe(glow.at(0, y, z), [(0, 0.015), (0.25, 0.015)], 16, srgb("fff0c4"))
        lathe(glow.at(0, y, z), [(0.275, -0.012), (0.275, 0.02)], 16, srgb("8fe0b4"))
    beam(room, (0, -0.75, z + 0.36), (0, 0.75, z + 0.36), 0.03, BRASS)


def cue_rack(wall):
    """Hangs on a wall that faces -y, with its middle at the origin."""
    for z in (0.35, 1.45):
        box(wall, (-0.5, -0.09, z), (0.5, 0, z + 0.09), MAHOGANY, underside=True)
    for i in range(7):
        x = -0.42 + i * 0.14
        beam(wall, (x, -0.06, 0.3), (x, -0.05, 1.0), 0.028, BLACK, sides=5)
        beam(wall, (x, -0.05, 1.0), (x, -0.045, 1.74), 0.018, srgb("d9b27a"), sides=5)


def trophy(model, height=0.38):
    gold = srgb("cfd2d6")
    box(model, (-0.06, -0.06, 0), (0.06, 0.06, 0.08), BLACK)
    lathe(model.at(0, 0, 0.08), [(0.05, 0), (0.015, height * 0.2), (0.02, height * 0.4), (0.08, height * 0.6), (0.095, height * 0.85), (0.07, height * 0.85), (0, height * 0.55)], 10, gold)
    for side in (-1, 1):
        beam(model, (side * 0.085, 0, 0.08 + height * 0.8), (side * 0.13, 0, 0.08 + height * 0.66), 0.014, gold, sides=4)
        beam(model, (side * 0.13, 0, 0.08 + height * 0.66), (side * 0.05, 0, 0.08 + height * 0.48), 0.014, gold, sides=4)


def eight_ball(wall, u, v, radius, reach):
    """Painted flat on a sign: a black ball with its white spot and a shine."""
    panel(wall, circle(radius, 28, u, v), srgb("cfd1d4"), reach)
    panel(wall, circle(radius * 0.94, 28, u, v), srgb("0d0d10"), reach + 0.004)
    panel(wall, circle(radius * 0.5, 22, u - radius * 0.15, v - radius * 0.05), srgb("e9eaec"), reach + 0.008)
    lettering(wall, "8", u - radius * 0.15, v - radius * 0.35, radius * 0.6, srgb("0d0d10"), reach + 0.012)
    shine = [(u + radius * r * cos(a), v + radius * r * sin(a)) for r, a in ((0.82, 0.15), (0.84, 0.5), (0.82, 0.9), (0.72, 0.9), (0.68, 0.5), (0.72, 0.15))]
    panel(wall, shine, srgb("e9eaec"), reach + 0.008)
