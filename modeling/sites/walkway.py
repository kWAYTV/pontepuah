"""Where people can walk on a landmark, and the edges that stop them."""
from math import hypot


def plan_of(start, end):
    """Turns metres along a front (u) and into the building behind it (v) into game coordinates.

    Seen from outside, the front runs from `start` on the left to `end` on the right.
    """
    length = hypot(end[0] - start[0], end[1] - start[1])
    dx, dz = (end[0] - start[0]) / length, (end[1] - start[1]) / length
    return lambda u, v: (start[0] + dx * u + dz * v, start[1] + dz * u - dx * v)


def solid(world, ring):
    """A ring of the plan as the game stores it."""
    return [[round(value, 2) for value in world(u, v)] for u, v in ring]


def pillars(world, middles, half_width, half_depth):
    """The feet of a row of columns."""
    return [solid(world, [(u - half_width, v - half_depth), (u + half_width, v - half_depth), (u + half_width, v + half_depth), (u - half_width, v + half_depth)]) for u, v in middles]


class Walkway:
    """Takes points of the landmark's own plan with their heights, and gives them to the game through its site.

    `world` turns a point of the plan into game coordinates; `lift` is the plan's zero above the foot of the model.
    """

    def __init__(self, site, world, lift):
        self.site, self.world, self.lift = site, world, lift

    def floor(self, *ring):
        """A flat or evenly sloping surface, as a convex ring of (u, v, height)."""
        points = [self._place(*point) for point in ring]
        self.site.floors += [[points[0], b, c] for b, c in zip(points[1:], points[2:])]

    def rail(self, *line):
        """An edge nobody can cross, as a line of (u, v, height of the floor)."""
        points = [self._place(*point) for point in line]
        self.site.rails += [[a, b] for a, b in zip(points, points[1:])]

    def _place(self, u, v, height):
        x, z = self.world(u, v)
        return [round(x, 2), round(z, 2), round(height + self.lift, 2)]
