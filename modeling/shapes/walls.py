"""Walls and what is set into them, drawn on a frame where x runs along the wall and -y points outside."""
from math import cos, degrees, hypot, radians, sin

from shapes.outlines import anticlockwise, edges, grow, heading
from shapes.palette import OPENING
from shapes.solids import prism

FOUNDATION = -1.5
STAINED_HEIGHT = 2.5


def walls(model, ring, top, color, bottom=FOUNDATION, lid=True):
    """A building volume with an extra row of points near the ground, where stone gets darker."""
    if bottom < STAINED_HEIGHT < top - 1:
        prism(model, ring, bottom, STAINED_HEIGHT, color, lid=False)
        bottom = STAINED_HEIGHT
    prism(model, ring, bottom, top, color, lid=lid)


def along(model, start, end, z=0):
    """The frame of the wall from start to end of an anticlockwise ring, and its length."""
    frame = model.at(start[0], start[1], z, degrees(heading(start, end)))
    return frame, hypot(end[0] - start[0], end[1] - start[1])


def wall_frames(model, ring, z=0):
    return [along(model, a, b, z) for a, b in edges(anticlockwise(ring))]


def panel(wall, outline, color, reach=0.05):
    """A flat shape just in front of the wall."""
    wall.face([(u, -reach, v) for u, v in outline], color)


def block(wall, outline, color, reach):
    """A flat shape that sticks out of the wall."""
    panel(wall, outline, color, reach)
    for a, b in edges(outline):
        wall.face([(a[0], -reach, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], -reach, b[1])], color)


def opening(wall, outline, frame_color, fill=OPENING, border=0.25, reach=0.18):
    """A window or door with a raised stone surround."""
    panel(wall, outline, fill, 0.04)
    for (a, b), (c, d) in zip(edges(outline), edges(grow(outline, border))):
        wall.face([(c[0], -reach, c[1]), (d[0], -reach, d[1]), (b[0], -reach, b[1]), (a[0], -reach, a[1])], frame_color)
        wall.face([(a[0], -reach, a[1]), (b[0], -reach, b[1]), (b[0], -0.04, b[1]), (a[0], -0.04, a[1])], frame_color)
        wall.face([(c[0], -reach, c[1]), (c[0], 0, c[1]), (d[0], 0, d[1]), (d[0], -reach, d[1])], frame_color)


def around(model, middle, radius, angle, z=0):
    """The frame of a wall that touches a round tower at `angle` degrees, with x = 0 at the point of contact."""
    x = middle[0] + radius * cos(radians(angle))
    y = middle[1] + radius * sin(radians(angle))
    return model.at(x, y, z, angle + 90)


def pierced_wall(wall, length, bottom, top, thickness, outline, color):
    """A free-standing wall seen from both sides, with an opening symmetrical about its highest point."""
    peak = max(range(len(outline)), key=lambda i: outline[i][1])
    middle, sill = outline[peak][0], outline[0][1]
    under = [(middle, bottom), (middle, sill)] if sill > bottom else []
    left = [(0, bottom), *under, outline[0], *reversed(outline[peak:]), (middle, top), (0, top)]
    right = [(length, bottom), (length, top), (middle, top), *reversed(outline[1 : peak + 1]), *reversed(under)]
    for side in (left, right):
        wall.face([(u, 0, v) for u, v in side], color)
        wall.face([(u, thickness, v) for u, v in reversed(side)], color)
    for a, b in edges(outline):
        if min(a[1], b[1]) > bottom or a[1] != b[1]:
            wall.face([(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], thickness, b[1]), (a[0], thickness, a[1])], color)
    wall.face([(0, 0, top), (length, 0, top), (length, thickness, top), (0, thickness, top)], color)
    for u, turned in ((0, True), (length, False)):
        end = [(u, 0, bottom), (u, thickness, bottom), (u, thickness, top), (u, 0, top)]
        wall.face(end[::-1] if turned else end, color)
