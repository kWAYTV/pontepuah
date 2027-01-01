"""Pyramid, by Dan Graham: a pink granite pyramid opened by triangles, like four small ones holding up a fifth."""
from mathutils import Vector

from monuments.bronze import MOSS
from monuments.spot import Spot
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import box

SPOT = Spot(42.442873, -8.633797, 60, 1.7, 2.75)
PINK, PALE = srgb("b39a86"), srgb("c2ab97")
HALF, HEIGHT = 1.45, 2.75


def build():
    stone = Model()
    for x in (-1, 1):
        for y in (-1, 1):
            small(stone.at(x * HALF / 2, y * HALF / 2, 0), PINK, False)
    small(stone.at(0, 0, HEIGHT / 2), PALE, True)
    return {"piramide": aged(stone, 0.6, 0.65, MOSS, 0.15, 0.12)}


def small(stone, color, underside):
    """Split in courses so that it does not look like a single flat triangle."""
    half, top = HALF / 2, Vector((0, 0, HEIGHT / 2))
    corners = [Vector(p) for p in ((half, -half, 0), (half, half, 0), (-half, half, 0), (-half, -half, 0))]
    courses = 4
    for k in range(4):
        a, b = corners[k], corners[(k + 1) % 4]
        for i in range(courses):
            t, u = i / courses, (i + 1) / courses
            quad = [a.lerp(top, t), b.lerp(top, t), b.lerp(top, u), a.lerp(top, u)]
            shade = 1 + 0.06 * ((i + k) % 2)
            stone.face(quad if u < 1 else quad[:3], tuple(c * shade for c in color))
    if underside:
        stone.face(corners[::-1], color)
    else:
        box(stone, (-half, -half, -0.3), (half, half, 0.0), color)
