"""Wheels and where they sit."""
from math import cos, pi, sin

from shapes.outlines import edges
from shapes.palette import srgb

TYRE = srgb("17181a")
RIM = srgb("b2b7ba")
RIM_EDGE = srgb("d0d4d6")
BEHIND = srgb("141517")
HUB = srgb("6a6f73")


def wheel(model, radius, width, sides=20, rim=0.66, spokes=5, color=RIM, spread=0.62):
    """Centred on its own origin with the axle along y, and the same on both sides."""
    half = width / 2
    flank = [(rim * radius, half * 0.82), (0.9 * radius, half), (radius, half * 0.72)]
    angles = [2 * pi * i / sides for i in range(sides)]
    _turn(model, [*[(r, -y) for r, y in flank], *reversed(flank)], angles, TYRE)
    for side in (-1, 1):
        _rim(model, rim * radius, half * 0.82, angles, side, spokes, color, spread)


def _turn(model, profile, angles, color):
    for a, b in edges(angles):
        for (r0, y0), (r1, y1) in zip(profile, profile[1:]):
            model.face([_at(r0, a, y0), _at(r0, b, y0), _at(r1, b, y1), _at(r1, a, y1)], color)


def _at(radius, angle, y):
    return radius * sin(angle), y, radius * cos(angle)


def _rim(model, radius, y, angles, side, spokes, color, spread):
    lip, floor = radius * 0.9, y * 0.45

    def face(points, tint):
        model.face(points if side > 0 else points[::-1], tint)

    for a, b in edges(angles):
        face([_at(lip, a, side * y * 0.97), _at(radius, a, side * y), _at(radius, b, side * y), _at(lip, b, side * y * 0.97)], RIM_EDGE)
        face([(0, side * floor, 0), _at(lip, a, side * y * 0.97), _at(lip, b, side * y * 0.97)], BEHIND)
    for i in range(spokes):
        middle = 2 * pi * i / spokes
        wide, narrow = spread * pi / spokes * 0.55, spread * pi / spokes * 1.1
        front = [_at(lip * 1.01, middle - wide, side * y * 0.96), _at(lip * 1.01, middle + wide, side * y * 0.96),
                 _at(radius * 0.2, middle + narrow, side * y * 0.8), _at(radius * 0.2, middle - narrow, side * y * 0.8)]
        back = [(px, side * floor * 0.9, pz) for px, _, pz in front]
        face(front, color)
        face([front[1], back[1], back[2], front[2]], HUB)
        face([back[0], front[0], front[3], back[3]], HUB)
    ring = [2 * pi * i / 10 for i in range(10)]
    for a, b in edges(ring):
        face([(0, side * y * 0.9, 0), _at(radius * 0.21, a, side * y * 0.82), _at(radius * 0.21, b, side * y * 0.82)], color)


def wheel_positions(axles, radius, y):
    """In the game's axes: x forward, y up, z to the right."""
    return [[x, radius, side * y] for x in axles for side in (-1, 1)]
