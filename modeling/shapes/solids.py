"""Basic volumes. Undersides are left open unless asked for, because nobody sees them."""
from math import cos, pi, sin

from mathutils import Vector

from shapes.outlines import anticlockwise, edges


def prism(model, ring, bottom, top, color, lid=True, underside=False):
    ring = anticlockwise(ring)
    for a, b in edges(ring):
        model.face([(*a, bottom), (*b, bottom), (*b, top), (*a, top)], color)
    if lid:
        model.face([(*p, top) for p in ring], color)
    if underside:
        model.face([(*p, bottom) for p in reversed(ring)], color)


def box(model, low, high, color, underside=False):
    ring = [(low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1])]
    prism(model, ring, low[2], high[2], color, underside=underside)


def loft(model, rings, color, start_cap=False, end_cap=False):
    """Skins 3D rings with the same number of points, anticlockwise when seen from the last one."""
    for lower, upper in zip(rings, rings[1:]):
        for (a, b), (c, d) in zip(edges(lower), edges(upper)):
            model.face([a, b, d, c], color)
    if start_cap:
        model.face(list(reversed(rings[0])), color)
    if end_cap:
        model.face(rings[-1], color)


def lathe(model, profile, sides, color, start=0):
    """Turns (radius, height) points around z. A radius of 0 closes the shape in a point."""
    angles = [start + 2 * pi * i / sides for i in range(sides)]
    for (r0, z0), (r1, z1) in zip(profile, profile[1:]):
        for a, b in edges(angles):
            low = [(r0 * cos(a), r0 * sin(a), z0), (r0 * cos(b), r0 * sin(b), z0)]
            high = [(r1 * cos(b), r1 * sin(b), z1), (r1 * cos(a), r1 * sin(a), z1)]
            model.face((low if r0 else low[:1]) + (high if r1 else high[:1]), color)


def ellipsoid(model, middle, radii, color, rings=6, sides=10):
    def point(row, column):
        polar, turn = pi * row / rings, 2 * pi * column / sides
        unit = (sin(polar) * cos(turn), sin(polar) * sin(turn), -cos(polar))
        return tuple(m + r * u for m, r, u in zip(middle, radii, unit))

    for row in range(rings):
        for column in range(sides):
            corners = [(row, column), (row, column + 1), (row + 1, column + 1), (row + 1, column)]
            if row == 0:
                corners.pop(1)
            elif row == rings - 1:
                corners.pop(2)
            model.face([point(*corner) for corner in corners], color)


def beam(model, start, end, thickness, color, sides=4, end_thickness=None, caps=True):
    """A bar between two points, used for cables, rails and posts."""
    start, end = Vector(start), Vector(end)
    turn = (end - start).to_track_quat("Z", "Y")

    def ring(middle, size):
        corners = (2 * pi * (i + 0.5) / sides for i in range(sides))
        return [tuple(middle + turn @ Vector((cos(a) * size / 2, sin(a) * size / 2, 0))) for a in corners]

    rings = [ring(start, thickness), ring(end, thickness if end_thickness is None else end_thickness)]
    loft(model, rings, color, start_cap=caps, end_cap=caps)
