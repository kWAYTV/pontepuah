"""Tiled roofs over walls that already exist."""
from shapes.outlines import anticlockwise, center, edges, grow
from shapes.palette import GRANITE, GRANITE_LIGHT, TERRACOTTA


def gable_roof(model, length, width, eaves, ridge, overhang=0.4, color=TERRACOTTA, gable=GRANITE):
    """Runs along x from the origin, centred on y, with stone gables at both ends."""
    half = width / 2 + overhang
    drop = overhang * (ridge - eaves) / (width / 2)
    low = eaves - drop
    for side in (-1, 1):
        slope = [(0, side * half, low), (length, side * half, low), (length, 0, ridge), (0, 0, ridge)]
        model.face(slope if side < 0 else slope[::-1], color)
        edge = [(0, side * half, low - 0.25), (length, side * half, low - 0.25), (length, side * half, low), (0, side * half, low)]
        model.face(edge if side < 0 else edge[::-1], GRANITE_LIGHT)
        soffit = [(0, side * width / 2, eaves - 0.25), (length, side * width / 2, eaves - 0.25), (length, side * half, low - 0.25), (0, side * half, low - 0.25)]
        model.face(soffit if side < 0 else soffit[::-1], GRANITE_LIGHT)
    for x, turned in ((0, True), (length, False)):
        triangle = [(x, -half, low - 0.25), (x, half, low - 0.25), (x, half, low), (x, 0, ridge), (x, -half, low)]
        model.face(triangle[::-1] if turned else triangle, gable)


def lean_to_roof(model, length, low, high, depth, overhang=0.35, color=TERRACOTTA):
    """A single slope along x: `high` at y = 0, falling to `low` at y = -depth."""
    fall = (high - low) / depth * overhang
    y = -depth - overhang
    model.face([(0, y, low - fall), (length, y, low - fall), (length, 0, high), (0, 0, high)], color)
    model.face([(0, y, low - fall - 0.2), (length, y, low - fall - 0.2), (length, y, low - fall), (0, y, low - fall)], GRANITE_LIGHT)
    for x, turned in ((0, True), (length, False)):
        triangle = [(x, y, low - fall - 0.2), (x, 0, low - 0.2), (x, 0, high), (x, y, low - fall)]
        model.face(triangle[::-1] if turned else triangle, GRANITE)


def tent_roof(model, ring, eaves, height, overhang=0.35, color=TERRACOTTA, apex=None):
    """All sides rise to one point, over any convex ring."""
    ring = grow(anticlockwise(ring), overhang)
    top = (*(apex or center(ring)), eaves + height)
    for a, b in edges(ring):
        model.face([(*a, eaves), (*b, eaves), top], color)


def hip_roof(model, ring, eaves, height, inset, overhang=0.4, color=TERRACOTTA):
    """Slopes on every side up to a flat top, for large or uneven plans."""
    ring = anticlockwise(ring)
    outer, inner = grow(ring, overhang), grow(ring, -inset)
    for (a, b), (c, d) in zip(edges(outer), edges(inner)):
        model.face([(*a, eaves), (*b, eaves), (*d, eaves + height), (*c, eaves + height)], color)
    model.face([(*p, eaves + height) for p in inner], color)


def courtyard_roof(model, ring, eaves, height, depth, overhang=0.4, color=TERRACOTTA, wall=GRANITE):
    """Four wings of a cloister: tiles up to a ridge and down again, and the walls of the open court."""
    ring = anticlockwise(ring)
    outer, ridge, inner = grow(ring, overhang), grow(ring, -depth / 2), grow(ring, -depth)
    for upper, lower, top, bottom in ((ridge, outer, eaves + height, eaves), (inner, ridge, eaves, eaves + height)):
        for (a, b), (c, d) in zip(edges(lower), edges(upper)):
            model.face([(*a, bottom), (*b, bottom), (*d, top), (*c, top)], color)
    for a, b in edges(inner):
        model.face([(*b, 0), (*a, 0), (*a, eaves), (*b, eaves)], wall)
    model.face([(*p, 0.02) for p in inner], GRANITE_LIGHT)
