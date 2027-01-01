"""The bare granite walls inside old houses, stone by stone."""
from random import Random

from shapes.outlines import rectangle
from shapes.palette import srgb
from shapes.walls import panel

STONE = srgb("a08f78")
JOINT = srgb("5d5244")


def stone_wall(wall, length, bottom, top, holes=(), seed=1, stone=STONE):
    """`holes` are (left, right, low, high) and are left open."""
    chance = Random(seed)
    for left, right, low, high in _around(length, bottom, top, holes):
        panel(wall, [(left, low), (right, low), (right, high), (left, high)], JOINT, 0)
    z = bottom
    while z < top - 0.05:
        course = min(chance.uniform(0.3, 0.48), top - z)
        u = -chance.uniform(0, 0.4)
        while u < length:
            width = chance.uniform(0.45, 1.0)
            left, right = max(u, 0) + 0.007, min(u + width, length) - 0.007
            for start, end in _clear(left, right, z, z + course, holes):
                if end - start > 0.06:
                    tone = chance.uniform(0.6, 1.15)
                    outline = _worn(rectangle(end - start, course - 0.014, (start + end) / 2, z + 0.007), chance)
                    panel(wall, outline, tuple(min(1, c * tone) for c in stone), chance.uniform(0.012, 0.05))
            u += width
        z += course


def _worn(corners, chance):
    """A cut stone whose edges have lost their straightness."""
    outline = []
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        steps = max(1, round((abs(bx - ax) + abs(by - ay)) / 0.25))
        for i in range(steps):
            x, y = ax + (bx - ax) * i / steps, ay + (by - ay) * i / steps
            depth = chance.uniform(0, 0.022)
            middle_x, middle_y = (corners[0][0] + corners[1][0]) / 2, (corners[0][1] + corners[2][1]) / 2
            outline.append((x + depth * ((middle_x > x) - (middle_x < x)), y + depth * ((middle_y > y) - (middle_y < y))))
    return outline


def _clear(left, right, low, high, holes):
    """The parts of a stone that no hole takes."""
    parts = [(left, right)]
    for start, end, bottom, top in holes:
        if low < top - 0.05 and high > bottom + 0.05:
            parts = [piece for a, b in parts for piece in ((a, min(b, start)), (max(a, end), b)) if piece[1] > piece[0]]
    return parts


def _around(length, bottom, top, holes):
    """Rectangles that cover a wall except for its holes, which must not overlap."""
    u = 0
    for left, right, low, high in sorted(holes):
        yield u, left, bottom, top
        if low > bottom:
            yield left, right, bottom, low
        if high < top:
            yield left, right, high, top
        u = right
    yield u, length, bottom, top
