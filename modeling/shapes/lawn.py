"""Grass that lies on the drawn ground."""
from math import ceil, floor

from shapes.outlines import anticlockwise, edges, signed_area
from shapes.palette import GRASS


def lawn(model, ground, ring, color=GRASS, lift=0.07):
    """Covers a convex ring of game coordinates, following the triangles of the ground."""
    step, site = ground.step, ground.site
    xs, zs = [p[0] for p in ring], [p[1] for p in ring]
    for column in range(floor((min(xs) - ground.x) / step), ceil((max(xs) - ground.x) / step)):
        for row in range(floor((min(zs) - ground.z) / step), ceil((max(zs) - ground.z) / step)):
            west, north = ground.x + column * step, ground.z + row * step
            corners = [(west, north), (west, north + step), (west + step, north + step), (west + step, north)]
            for triangle in ((0, 1, 3), (3, 1, 2)):
                piece = _clip([corners[i] for i in triangle], ring)
                if len(piece) > 2 and abs(signed_area(piece)) > 0.01:
                    points = [(x - site.x, site.z - z, ground.at(x, z) + lift) for x, z in piece]
                    model.face(points if signed_area(points) > 0 else points[::-1], color)


def _clip(piece, ring):
    for a, b in edges(anticlockwise(ring)):
        side = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])
        kept = []
        for p, q in edges(piece) if piece else []:
            u, v = side(p), side(q)
            if u >= 0:
                kept.append(p)
            if (u > 0) != (v > 0) and u != v:
                t = u / (u - v)
                kept.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
        piece = kept
    return piece
