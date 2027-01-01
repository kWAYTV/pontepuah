"""An abstract piece: a ribbon of rusty steel that twists upwards from a granite slab."""
from math import cos, pi, sin

from mathutils import Vector

from monuments.bronze import RUST, STONE_PALE
from shapes.model import Model
from shapes.outlines import edges
from shapes.patina import aged
from shapes.solids import box

TURNS = 34


def build():
    piece = Model()
    box(piece, (-0.8, -0.8, -0.2), (0.8, 0.8, 0.25), STONE_PALE)
    rings = [section(i / TURNS) for i in range(TURNS + 1)]
    for a, b in zip(rings, rings[1:]):
        for (p, q), (r, s) in zip(edges(a), edges(b)):
            piece.face([p, q, s, r], RUST)
    piece.face(rings[-1], RUST)
    return {"modern-sculpture": aged(piece, 0.5, 0.65, mottle=0.25)}


def section(t):
    """A flat bar whose width turns as it climbs a leaning loop."""
    middle = Vector((0.55 * sin(t * 1.6 * pi), 0.62 * sin(t * 2.4 * pi) * (1 - 0.3 * t), 0.22 + 2.9 * t))
    turn = t * 1.7 * pi
    wide = Vector((cos(turn), sin(turn), 0)) * (0.34 - 0.16 * t)
    thin = Vector((-sin(turn), cos(turn), 0)) * 0.05
    return [middle - wide - thin, middle + wide - thin, middle + wide + thin, middle - wide + thin]
