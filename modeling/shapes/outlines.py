"""Flat outlines as lists of (u, v) points, anticlockwise."""
from math import atan2, cos, hypot, pi, sin


def rectangle(width, height, u=0, v=0):
    """Centred on u, standing on v."""
    return [(u - width / 2, v), (u + width / 2, v), (u + width / 2, v + height), (u - width / 2, v + height)]


def circle(radius, sides, u=0, v=0, start=0):
    return [(u + radius * cos(start + 2 * pi * i / sides), v + radius * sin(start + 2 * pi * i / sides)) for i in range(sides)]


def arc(radius, sides, start, end, u=0, v=0):
    angles = [start + (end - start) * i / sides for i in range(sides + 1)]
    return [(u + radius * cos(angle), v + radius * sin(angle)) for angle in angles]


def round_arch(width, height, u=0, v=0, sides=8):
    """A door shape: straight sides under a half circle. `height` is the full height."""
    radius = width / 2
    return [(u - radius, v), (u + radius, v), *arc(radius, sides, 0, pi, u, v + height - radius)]


def pointed_arch(width, height, u=0, v=0, sides=4):
    """A gothic lancet whose sides are arcs as wide as the opening."""
    half = width / 2
    spring = v + height - width * 3**0.5 / 2
    right = arc(width, sides, 0, pi / 3, u - half, spring)
    left = arc(width, sides, 2 * pi / 3, pi, u + half, spring)
    return [(u - half, v), (u + half, v), *right, *left[1:]]


def signed_area(ring):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in edges(ring)) / 2


def anticlockwise(ring):
    return list(ring) if signed_area(ring) > 0 else list(reversed(ring))


def edges(ring):
    return list(zip(ring, [*ring[1:], ring[0]]))


def center(ring):
    return sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)


def grow(ring, distance):
    """Moves every side of an anticlockwise ring outwards."""
    grown = []
    for before, point, after in zip([ring[-1], *ring[:-1]], ring, [*ring[1:], ring[0]]):
        first, second = _outward(before, point), _outward(point, after)
        bisector = (first[0] + second[0], first[1] + second[1])
        reach = distance / max(0.35, (bisector[0] * first[0] + bisector[1] * first[1]))
        grown.append((point[0] + bisector[0] * reach, point[1] + bisector[1] * reach))
    return grown


def _outward(a, b):
    length = hypot(b[0] - a[0], b[1] - a[1]) or 1
    return (b[1] - a[1]) / length, (a[0] - b[0]) / length


def heading(a, b):
    return atan2(b[1] - a[1], b[0] - a[0])
