"""Pitched roofs of clay tiles over any convex plan."""
from math import ceil, hypot

from shapes.outlines import anticlockwise, edges, grow
from shapes.palette import GRANITE_LIGHT, srgb

TILES = srgb("a4644e")
TILES_SHADE = srgb("9c5e49")
TILE_ROW = 0.55


def pitched_roof(model, ring, eaves, pitch, overhang=0.6, gables=(), colors=(TILES, TILES_SHADE), lip=0.16, soffit=GRANITE_LIGHT, wall=GRANITE_LIGHT, height=None, row=TILE_ROW):
    """Every side of the plan rises with the same slope until it meets the others.

    `gables` are the sides, counted as in `edges(anticlockwise(ring))`, that end in an upright wall instead.
    `height` cuts the roof with a flat top, and `row` is the width of a row of tiles.
    """
    ring = anticlockwise(ring)
    brim = _grow_sides(ring, [0.02 if i in gables else overhang for i in range(len(ring))])
    base = eaves - overhang * pitch
    planes = [_rise(a, b, pitch, base) for a, b in edges(brim)]
    slopes = [i for i in range(len(ring)) if i not in gables]
    for i in slopes:
        face = brim
        for j in slopes:
            if j != i:
                face = _keep(face, lambda p, i=i, j=j: planes[j](p) - planes[i](p))
        if height is not None:
            face = _keep(face, lambda p, i=i: eaves + height - planes[i](p))
        if len(face) > 2:
            _tiles(model, face, planes[i], *edges(brim)[i], colors, row)
    if height is not None:
        top = brim
        for i in slopes:
            top = _keep(top, lambda p, i=i: planes[i](p) - eaves - height)
        if len(top) > 2:
            model.face([(*p, eaves + height) for p in top], colors[1])
    _brim(model, ring, brim, base, lip, soffit, colors[1], slopes)
    for i in gables:
        _gable(model, edges(ring)[i], [planes[j] for j in slopes], eaves - lip, eaves, wall)


def _brim(model, ring, brim, base, lip, soffit, edge_color, slopes):
    for i, ((a, b), (c, d)) in enumerate(zip(edges(brim), edges(ring))):
        if i in slopes:
            model.face([(*a, base - lip), (*b, base - lip), (*b, base), (*a, base)], edge_color)
            model.face([(*c, base - lip), (*d, base - lip), (*b, base - lip), (*a, base - lip)], soffit)


def _gable(model, side, planes, bottom, eaves, color):
    """The upright end wall, following the roof above it."""
    a, b = side
    steps = 24
    points = [(a[0] + (b[0] - a[0]) * i / steps, a[1] + (b[1] - a[1]) * i / steps) for i in range(steps + 1)]
    tops = [min(plane(p) for plane in planes) for p in points]
    peak = max(range(steps + 1), key=lambda i: tops[i])
    model.face([(*a, bottom), (*b, bottom), (*b, tops[-1]), (*points[peak], tops[peak]), (*a, tops[0])], color)


def _rise(a, b, pitch, base):
    """Height above a point of the plane that climbs inwards from one side."""
    length = hypot(b[0] - a[0], b[1] - a[1])
    inward = ((a[1] - b[1]) / length, (b[0] - a[0]) / length)
    return lambda p: base + pitch * ((p[0] - a[0]) * inward[0] + (p[1] - a[1]) * inward[1])


def _keep(face, inside):
    """The part of a convex outline where `inside` is not negative."""
    kept = []
    for a, b in edges(face) if face else []:
        u, v = inside(a), inside(b)
        if u >= -1e-9:
            kept.append(a)
        if (u > 1e-9 and v < -1e-9) or (u < -1e-9 and v > 1e-9):
            t = u / (u - v)
            kept.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return kept


def _tiles(model, face, plane, a, b, colors, row):
    """Strips of two tones that run down the slope, as rows of round tiles do."""
    length = hypot(b[0] - a[0], b[1] - a[1])
    along = ((b[0] - a[0]) / length, (b[1] - a[1]) / length)
    place = lambda p: (p[0] - a[0]) * along[0] + (p[1] - a[1]) * along[1]
    first, last = min(map(place, face)), max(map(place, face))
    count = max(1, ceil((last - first) / row))
    for i in range(count):
        low, high = first + (last - first) * i / count, first + (last - first) * (i + 1) / count
        strip = _keep(_keep(face, lambda p: place(p) - low), lambda p: high - place(p))
        if len(strip) > 2:
            model.face([(*p, plane(p)) for p in strip], colors[i % 2])


def _grow_sides(ring, distances):
    """Moves each side of a ring outwards by its own distance."""
    if len(set(distances)) == 1:
        return grow(ring, distances[0])
    lines = []
    for (a, b), distance in zip(edges(ring), distances):
        length = hypot(b[0] - a[0], b[1] - a[1])
        out = ((b[1] - a[1]) / length * distance, (a[0] - b[0]) / length * distance)
        lines.append(((a[0] + out[0], a[1] + out[1]), (b[0] - a[0], b[1] - a[1])))
    return [_meet(lines[i - 1], lines[i]) for i in range(len(lines))]


def _meet(first, second):
    (p, d), (q, e) = first, second
    cross = d[0] * e[1] - d[1] * e[0]
    if abs(cross) < 1e-6:
        return q
    t = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / cross
    return p[0] + d[0] * t, p[1] + d[1] * t
