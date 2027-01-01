"""Letters drawn with a line: flat on a window or a sign, or bent out of a neon tube."""
from math import cos, hypot, pi, sin

from shapes.limbs import pipe
from shapes.outlines import arc

# On a grid where small letters are two units high.
PTV = [
    [(0, -1.3), (0, 2)],
    arc(0.85, 14, pi, 3 * pi, 0.85, 1),
    [(2.55, 2.9), (2.55, 0.6), (2.7, 0.15), (3.15, 0)],
    [(2.0, 2), (3.15, 2)],
    [(3.6, 2), (4.35, 0), (5.1, 2)],
]
PTV_WIDTH = 5.1

# The handwriting of the sign inside El Búho Azul.
BUHO = [
    [(0.25, 0), (0.42, 0.9), (0.6, 1.95)],
    [(0.05, 1.55), (0.4, 1.98), (0.95, 2.05), (1.25, 1.75), (1.05, 1.3), (0.6, 1.08), (1.1, 1.0), (1.35, 0.6), (1.1, 0.12), (0.55, -0.06), (0.1, 0.12)],
    [(1.6, 0.95), (1.55, 0.4), (1.72, 0.05), (2.0, 0.2), (2.22, 0.95), (2.2, 0.3), (2.38, 0.05), (2.65, 0.4), (2.95, 1.3), (3.02, 1.95), (2.86, 1.98), (2.74, 1.3), (2.68, 0), (2.85, 0.65), (3.15, 0.95), (3.3, 0.7), (3.26, 0.2), (3.45, 0.05), (3.7, 0.4)],
    [(4.15, 0.92), (3.82, 0.8), (3.72, 0.4), (3.9, 0.06), (4.22, 0.12), (4.4, 0.5), (4.25, 0.88), (4.12, 0.92), (4.4, 0.8), (4.75, 0.9)],
]
AZUL = [
    [(0, 0), (0.35, 0.45), (0.8, 1.35), (1.1, 2.0), (1.12, 1.2), (1.2, 0.3), (1.4, 0.05)],
    [(0.35, 0.72), (0.85, 0.78), (1.35, 0.74)],
    [(1.65, 0.85), (1.95, 0.95), (2.2, 0.85), (1.95, 0.45), (1.65, 0.08), (2.0, 0.12), (2.3, 0.05)],
    [(2.6, 0.95), (2.52, 0.4), (2.68, 0.05), (2.95, 0.2), (3.18, 0.95), (3.15, 0.3), (3.32, 0.05), (3.6, 0.4), (3.95, 1.3), (4.02, 1.95), (3.85, 1.98), (3.75, 1.3), (3.72, 0.3), (3.9, 0.05), (4.2, 0.35)],
]


# A plain hand, whose small letters are one unit high. Each letter has its width and its strokes.
HAND = {
    "A": (1.15, [[(0, 0), (0.55, 1.9), (1.05, 0)], [(0.2, 0.65), (0.9, 0.68)]]),
    "Á": (1.15, [[(0, 0), (0.55, 1.9), (1.05, 0)], [(0.2, 0.65), (0.9, 0.68)], [(0.55, 2.15), (0.85, 2.45)]]),
    "D": (1.45, [[(0.25, 1.85), (0.15, 0)], [(-0.1, 1.55), (0.5, 1.95), (1.2, 1.5), (1.1, 0.5), (0.5, -0.03), (0.0, 0.08)]]),
    "T": (1.0, [[(-0.1, 1.75), (0.5, 1.95), (1.3, 1.9)], [(0.62, 1.92), (0.5, 0.6), (0.35, 0)]]),
    "a": (0.95, [[(0.7, 0.85), (0.35, 1), (0.08, 0.6), (0.2, 0.06), (0.52, 0.2), (0.72, 0.95), (0.72, 0.25), (0.95, 0.05)]]),
    "c": (0.82, [[(0.7, 0.82), (0.4, 1), (0.08, 0.6), (0.22, 0.05), (0.82, 0.2)]]),
    "e": (0.88, [[(0.08, 0.45), (0.62, 0.62), (0.5, 1), (0.15, 0.8), (0.12, 0.2), (0.45, 0), (0.88, 0.25)]]),
    "i": (0.42, [[(0.1, 1), (0.12, 0.2), (0.42, 0.05)], [(0.15, 1.4), (0.18, 1.5)]]),
    "m": (1.15, [[(0.05, 1), (0.08, 0)], [(0.08, 0.6), (0.35, 1), (0.48, 0.7), (0.48, 0)], [(0.48, 0.6), (0.78, 1), (0.92, 0.7), (0.95, 0.1), (1.15, 0.02)]]),
    "n": (0.85, [[(0.05, 1), (0.08, 0)], [(0.08, 0.6), (0.4, 1), (0.58, 0.7), (0.6, 0.1), (0.85, 0.02)]]),
    "o": (0.92, [[(0.45, 1), (0.1, 0.7), (0.12, 0.2), (0.45, 0), (0.78, 0.35), (0.7, 0.85), (0.45, 1), (0.92, 0.9)]]),
    "p": (0.88, [[(0.1, 1), (0.02, -0.85)], [(0.08, 0.7), (0.42, 1), (0.74, 0.6), (0.45, 0.02), (0.1, 0.2)]]),
    "r": (0.62, [[(0.05, 1), (0.08, 0)], [(0.08, 0.6), (0.3, 0.95), (0.58, 0.92)]]),
    "s": (0.72, [[(0.62, 0.85), (0.32, 1), (0.12, 0.76), (0.55, 0.35), (0.35, 0), (0.02, 0.12)]]),
    "t": (0.62, [[(0.35, 1.6), (0.25, 0.2), (0.6, 0.05)], [(0, 1.05), (0.6, 1.08)]]),
    " ": (0.8, []),
}


def written(text, lean=0.0):
    """The strokes of some words in that hand, and how wide they are."""
    strokes, along = [], 0
    for letter in text:
        width, lines = HAND[letter]
        strokes += [[(along + u + v * lean, v) for u, v in line] for line in lines]
        along += width
    return strokes, along


def flat_letters(wall, strokes, u, v, unit, color, reach, thickness=0.42):
    """Drawn on the frame of a wall, from its lower left corner."""
    place = lambda point: (u + point[0] * unit, -reach, v + point[1] * unit)
    for stroke in strokes:
        sides = _sides(stroke, thickness / 2)
        for (left, right), (next_left, next_right) in zip(sides, sides[1:]):
            wall.face([place(left), place(right), place(next_right), place(next_left)], color)


def _sides(stroke, half):
    """The points on both sides of a thick line, which meet at its corners."""
    is_closed = hypot(stroke[0][0] - stroke[-1][0], stroke[0][1] - stroke[-1][1]) < 1e-6
    normals = []
    for (ax, ay), (bx, by) in zip(stroke, stroke[1:]):
        length = hypot(bx - ax, by - ay)
        normals.append((-(by - ay) / length, (bx - ax) / length))
    before = [normals[-1] if is_closed else normals[0], *normals]
    after = [*normals, normals[0] if is_closed else normals[-1]]
    sides = []
    for (x, y), a, b in zip(stroke, before, after):
        reach = half / max(0.5, (1 + a[0] * b[0] + a[1] * b[1]))
        dx, dy = (a[0] + b[0]) * reach, (a[1] + b[1]) * reach
        sides.append(((x + dx, y + dy), (x - dx, y - dy)))
    return sides


def neon_letters(wall, strokes, u, v, unit, color, reach=0.07, radius=0.013):
    """Tubes, with their glow on the board behind them."""
    curves = [smooth(stroke) for stroke in strokes]
    for spread, share, layer in ((13, 0.03, 0.058), (10, 0.06, 0.052), (7.5, 0.1, 0.046), (5.5, 0.16, 0.04), (3.8, 0.26, 0.034)):
        flat_letters(wall, curves, u, v, unit, tuple(channel * share for channel in color), reach - layer, spread * radius / unit)
    for curve in curves:
        pipe(wall, [(u + x * unit, -reach, v + y * unit) for x, y in curve], radius, color, sides=5)


def smooth(points, steps=3):
    """A curve through all the points."""
    if len(points) < 4:
        return points
    padded = [points[0], *points, points[-1]]
    curve = []
    for p, a, b, q in zip(padded, padded[1:], padded[2:], padded[3:]):
        for i in range(steps):
            t = i / steps
            curve.append(tuple(
                0.5 * (2 * a[k] + (b[k] - p[k]) * t + (2 * p[k] - 5 * a[k] + 4 * b[k] - q[k]) * t**2 + (3 * a[k] - p[k] - 3 * b[k] + q[k]) * t**3)
                for k in range(2)
            ))
    return [*curve, points[-1]]


def circle_line(radius, u, v, sides=16):
    return [(u + radius * cos(2 * pi * i / sides), v + radius * sin(2 * pi * i / sides)) for i in range(sides + 1)]
