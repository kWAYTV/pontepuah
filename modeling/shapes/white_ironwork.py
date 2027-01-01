"""White cast iron of the city's houses around 1900: balconies and glazed bow windows."""
from math import cos, pi, sin

from shapes.facades import corbel
from shapes.palette import GRANITE_LIGHT, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.walls import panel

GLASS = srgb("6f7f88")
IRONWORK = srgb("eceae2")
LACE = srgb("d9d7ce")


def balcony(wall, left, right, floor):
    """A stone slab with a white iron railing."""
    deep = 0.65
    box(wall, (left, -deep, floor - 0.18), (right, 0, floor + 0.02), GRANITE_LIGHT, underside=True)
    middles = [(left + right) / 2] if right - left < 3 else [left + 1.15, right - 1.15]
    for middle in middles:
        for side in (-0.75, 0.75):
            corbel(wall, middle + side, floor - 0.18, 0.5, GRANITE_LIGHT, 0.24, 0.6)
    line = [(left + 0.05, 0), (left + 0.05, -deep + 0.06), (right - 0.05, -deep + 0.06), (right - 0.05, 0)]
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        beam(wall, (x0, y0, floor + 0.95), (x1, y1, floor + 0.95), 0.07, IRONWORK, caps=False)
        beam(wall, (x0, y0, floor + 0.28), (x1, y1, floor + 0.28), 0.04, IRONWORK, caps=False)
        beam(wall, (x0, y0, floor + 0.05), (x1, y1, floor + 0.05), 0.04, IRONWORK, caps=False)
        length = abs(x1 - x0) + abs(y1 - y0)
        count = max(2, round(length / 0.2))
        for i in range(count):
            t = (i + 0.5) / count
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            beam(wall, (x, y, floor + 0.05), (x, y, floor + 0.95), 0.05, IRONWORK, sides=3, caps=False)


def bow_outline(u, half, deep):
    """Flat in front with rounded corners."""
    corner = 0.4
    right = [(u + half - corner + corner * sin(a), -deep + corner - corner * cos(a)) for a in (0, pi / 6, pi / 3, pi / 2)]
    left = [(2 * u - x, y) for x, y in reversed(right)]
    return [(u - half, 0), *left, *right, (u + half, 0)]


def bow_window(wall, u, floor, half, tall):
    """A glazed gallery of white cast iron, with lace along the top and crests above it."""
    deep = 0.75
    outer = bow_outline(u, half, deep)
    base = bow_outline(u, half - 0.1, deep - 0.08)
    prism(wall, bow_outline(u, half, deep), floor - 0.2, floor, GRANITE_LIGHT, underside=True)
    for side in (-0.75, 0.75):
        corbel(wall, u + side, floor - 0.2, 0.55, GRANITE_LIGHT, 0.28, 0.6)
    prism(wall, base, floor, floor + 0.85, LACE, lid=False)
    prism(wall, bow_outline(u, half + 0.08, deep + 0.08), floor + 0.85, floor + 0.95, IRONWORK, underside=True)
    prism(wall, outer, floor + 0.95, floor + tall - 0.45, GLASS, lid=False)
    prism(wall, bow_outline(u, half + 0.01, deep + 0.01), floor + tall - 0.45, floor + tall, LACE, lid=False)
    prism(wall, bow_outline(u, half + 0.08, deep + 0.08), floor + tall, floor + tall + 0.1, IRONWORK, underside=True)
    prism(wall, bow_outline(u, half + 0.04, deep + 0.04), floor + tall - 0.5, floor + tall - 0.43, IRONWORK, underside=True)
    front_y = -deep - 0.02
    left, right = u - half + 0.4, u + half - 0.4
    posts = [left + (right - left) * i / 4 for i in range(5)]
    for i, x in enumerate(posts):
        thick = 0.045 if i % 2 else 0.09
        beam(wall, (x, front_y, floor + 0.95), (x, front_y, floor + tall), thick, IRONWORK, caps=False)
    for side in (-1, 1):
        beam(wall, (u + side * half, -0.36, floor + 0.95), (u + side * half, -0.36, floor + tall), 0.08, IRONWORK, caps=False)
    rows = 4
    for i in range(1, rows):
        z = floor + 0.95 + (tall - 1.4) * i / rows
        line = [(x, y - 0.015) for x, y in outer[1:-1]]
        for a, b in zip(line, line[1:]):
            beam(wall, (*a, z), (*b, z), 0.045, IRONWORK, sides=3, caps=False)
    for i in range(int((right - left) / 0.16)):
        x = left + 0.08 + i * 0.16
        beam(wall, (x, -deep + 0.04, floor + 0.02), (x, -deep + 0.04, floor + 0.85), 0.05, IRONWORK, sides=3, caps=False)
    top = wall.at(u, -deep, floor + tall + 0.1)
    panel(top, [(-0.55, 0), (0.55, 0), (0.3, 0.12), (0.12, 0.2), (0, 0.42), (-0.12, 0.2), (-0.3, 0.12)], IRONWORK, 0.03)
    for x in (-half + 0.2, -0.75, 0.75, half - 0.2):
        lathe(top.at(x, 0.05), [(0.05, 0), (0.03, 0.08), (0.09, 0.2), (0, 0.32)], 5, IRONWORK)
