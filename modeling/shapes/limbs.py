"""Rounded bars that follow a path, for tubes, limbs and folds of cloth."""
from math import cos, pi, sin

from mathutils import Matrix, Vector

from shapes.solids import loft


def limb(model, path, color, sides=8, caps=True, up=(0, 0, 1), square=1.0):
    """`path` is a list of (point, half width, half depth). `square` below 1 makes the section boxier."""
    points = [Vector(point) for point, *_ in path]
    rings, across = [], None
    for i, (_, wide, deep) in enumerate(path):
        steps = [(b - a).normalized() for a, b in zip(points[max(i - 1, 0) : i + 1], points[i : i + 2])] if i else []
        along = sum(steps, Vector()) if steps else points[1] - points[0]
        if i == len(points) - 1:
            along = points[-1] - points[-2]
        along.normalize()
        across = Vector(up).cross(along) if across is None else across - along * across.dot(along)
        if across.length < 0.05:
            across = along.orthogonal()
        across.normalize()
        frame = Matrix((across, along.cross(across), along)).transposed()
        ring = []
        for k in range(sides):
            angle = 2 * pi * (k + 0.5) / sides
            u, v = cos(angle), sin(angle)
            ring.append(points[i] + frame @ Vector((_boxy(u, square) * wide, _boxy(v, square) * deep, 0)))
        rings.append([tuple(p) for p in ring])
    loft(model, rings, color, start_cap=caps, end_cap=caps)


def _boxy(value, square):
    return abs(value) ** square * (1 if value > 0 else -1)


def pipe(model, points, radius, color, sides=6):
    """A bent tube of even thickness."""
    limb(model, [(p, radius, radius) for p in points], color, sides=sides)


def torus(model, middle, radius, thickness, color, axis="z", sides=20, tube=6, squash=1.0):
    """A ring around an axis."""
    turn = {"z": lambda p: p, "y": lambda p: (p[0], p[2], p[1]), "x": lambda p: (p[2], p[0], p[1])}[axis]
    rings = []
    for i in range(sides + 1):
        a = 2 * pi * i / sides
        ring = []
        for k in range(tube):
            b = 2 * pi * k / tube
            r = radius + thickness * cos(b)
            x, y, z = turn((r * cos(a), r * sin(a), thickness * squash * sin(b)))
            ring.append((middle[0] + x, middle[1] + y, middle[2] + z))
        rings.append(ring if axis != "y" else ring[::-1])
    loft(model, [r[::-1] for r in rings], color)
