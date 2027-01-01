"""Pontevedra Labyrinth, by Robert Morris: granite walls that follow the labyrinth carved in the rock at Mogor."""
from math import cos, pi, sin

from mathutils import Vector

from monuments.bronze import MOSS, STONE_GREY, STONE_PALE
from monuments.spot import Spot
from shapes.model import Model
from shapes.outlines import edges
from shapes.patina import aged

SPOT = Spot(42.438345, -8.634262, 90, 0, 2.0)
HEIGHT, THICK = 2.0, 0.24
CORRIDOR = 1.2
OUTSIDE = 7.4


def build():
    stone = Model()
    for arm in (0, pi):
        wall(stone, [spiral(arm, 0.18 * pi + i * (4.95 * pi) / 62) for i in range(63)])
    ring = [0.13 + i * (2 * pi - 0.32) / 56 for i in range(57)]
    wall(stone, [Vector((OUTSIDE * cos(a), OUTSIDE * sin(a), 0)) for a in ring])
    return {"labirinto": aged(stone, 1.2, 0.72, MOSS, 0.25, 0.12)}


def spiral(arm, turn):
    """Both arms leave the centre as an S and keep one corridor between them."""
    r = CORRIDOR * turn / pi
    return Vector((r * cos(turn + arm), r * sin(turn + arm), 0))


def wall(stone, path):
    body, coping = [], []
    for i, p in enumerate(path):
        along = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = Vector((along.y, -along.x, 0)) * THICK / 2
        body.append([p - side + Vector((0, 0, -0.5)), p + side + Vector((0, 0, -0.5)), p + side + Vector((0, 0, HEIGHT - 0.07)), p - side + Vector((0, 0, HEIGHT - 0.07))])
        wide = side * 1.25
        coping.append([p + wide + Vector((0, 0, HEIGHT - 0.07)), p + wide + Vector((0, 0, HEIGHT)), p - wide + Vector((0, 0, HEIGHT)), p - wide + Vector((0, 0, HEIGHT - 0.07))])
    for a, b in zip(body, body[1:]):
        stone.face([a[1], b[1], b[2], a[2]], STONE_GREY)
        stone.face([b[0], a[0], a[3], b[3]], STONE_GREY)
    for a, b in zip(coping, coping[1:]):
        for (p, q), (r, s) in zip(edges(a)[:3], edges(b)[:3]):
            stone.face([p, r, s, q], STONE_PALE)
    for end, facing in ((0, -1), (-1, 1)):
        for ring, color in ((body[end], STONE_GREY), ([coping[end][3], coping[end][0], coping[end][1], coping[end][2]], STONE_PALE)):
            stone.face(ring if facing < 0 else ring[::-1], color)
