"""The walls, floor and ceiling of a room with plain surfaces."""
from math import hypot

from venues.venue import cut, side
from shapes.outlines import edges
from shapes.walls import along, panel


def wall_frames(room, ring):
    """The walls of an anticlockwise room as seen from inside, each with its length.

    The wall between corners i and i + 1 is number i. Its x starts at corner i + 1.
    """
    return [along(room, b, a) for a, b in edges(ring)]


def plain_wall(wall, length, bottom, top, color, holes=()):
    """`holes` are (left, right, low, high) along the wall, and don't overlap."""
    u = 0
    for left, right, low, high in sorted(holes):
        _piece(wall, u, left, bottom, top, color)
        _piece(wall, left, right, bottom, low, color)
        _piece(wall, left, right, high, top, color)
        u = right
    _piece(wall, u, length, bottom, top, color)


def _piece(wall, left, right, low, high, color):
    if right - left > 0.001 and high - low > 0.001:
        panel(wall, [(left, low), (right, low), (right, high), (left, high)], color, 0)


def flat_floor(room, ring, z, color):
    room.face([(*point, z) for point in ring], color)


def flat_ceiling(room, ring, z, color):
    room.face([(*point, z) for point in reversed(ring)], color)


def tiled_floor(room, ring, z, size, colors):
    """A chequered floor in a convex room."""
    left, right = min(u for u, _ in ring), max(u for u, _ in ring)
    low, high = min(v for _, v in ring), max(v for _, v in ring)
    for i in range(int((right - left) / size) + 1):
        for k in range(int((high - low) / size) + 1):
            u, v = left + i * size, low + k * size
            tile = [(u, v), (u + size, v), (u + size, v + size), (u, v + size)]
            for a, b in edges(ring):
                tile = cut(tile, side((a, b), 0)) if tile else []
            if len(tile) > 2:
                room.face([(*point, z) for point in tile], colors[(i + k) % 2])


def beside(start, end):
    """Turns metres along a wall and out of it into the plan of the room. The room is on its right."""
    length = hypot(end[0] - start[0], end[1] - start[1])
    du, dv = (end[0] - start[0]) / length, (end[1] - start[1]) / length
    return lambda along_wall, out: (start[0] + du * along_wall + dv * out, start[1] + dv * along_wall - du * out)


def plan_box(place, left, right, near, far):
    """A rectangle beside a wall, in the plan of the room."""
    return [place(left, near), place(left, far), place(right, far), place(right, near)]
