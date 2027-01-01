"""A bar or shop whose door is open: where it stands, and where people can walk, stand and bump into things inside."""
from math import atan2, degrees, hypot

from shapes.model import Model
from shapes.outlines import edges
from shapes.walls import along
from sites.walkway import plan_of


class Venue:
    """Its plan runs from `start`, on the left as seen from the street: u along the front and v into the building.

    Heights are metres above the pavement at the door. `references` are the buildings it replaces; one on the ground
    floor of someone else's building has `openings` instead.
    """

    def __init__(self, shop, references, start, end, door):
        self.shop, self.references = shop, references
        self.start, self.end = start, end
        self.world = plan_of(start, end)
        self.x, self.z = (round(value, 2) for value in self.world(door, -0.5))
        self.floors, self.partitions, self.rooms, self.patrons = [], [], [], []
        self.openings, self.cellar, self.terrace = [], None, None

    def frame(self):
        """An empty model whose x runs along the front, with the street on the side of -y."""
        start, end = ((x - self.x, self.z - z) for x, z in (self.start, self.end))
        return along(Model(), start, end)[0]

    def floor(self, *ring):
        """A flat or evenly sloping surface, as a convex ring of (u, v, height)."""
        points = [self._place(u, v) + [round(height, 2)] for u, v, height in ring]
        self.floors += [[points[0], b, c] for b, c in zip(points[1:], points[2:])]

    def partition(self, a, b, bottom, top):
        """Something that stops people between two heights."""
        self.partitions.append([*self._place(*a), *self._place(*b), bottom, top])

    def obstacle(self, ring, bottom, top):
        for a, b in edges(ring):
            self.partition(a, b, bottom, top)

    def room(self, ring, floor, ceiling, light):
        """`light` is the colour it gives to the people inside."""
        self.rooms.append({"ring": [self._place(*point) for point in ring], "floor": floor, "ceiling": ceiling, "light": light})

    def opening(self, ring, top=None):
        """A convex part of the building around it, which loses its ground floor there. `top` is the height of a front taller than usual."""
        self.openings.append({"ring": [self._place(*point) for point in ring], **({"top": top} if top else {})})

    def dig(self, ring):
        """Takes the ground away over a room below the street. The ring is convex."""
        self.cellar = [self._place(*point) for point in ring]

    def clear(self, ring):
        """A terrace beside the building, where nothing may grow."""
        self.terrace = [self._place(*point) for point in ring]

    def patron(self, u, v, height, towards):
        (x, z), (to_x, to_z) = self.world(u, v), self.world(*towards)
        self.patrons.append([round(x, 2), round(z, 2), height, round(degrees(atan2(to_z - z, to_x - x)))])

    def placement(self, model_id):
        return {
            "id": model_id, "shop": self.shop, "x": self.x, "z": self.z, "references": self.references, "collision": [],
            "floors": self.floors, "partitions": self.partitions, "rooms": self.rooms, "patrons": self.patrons,
            **({"openings": self.openings} if self.openings else {}), **({"cellar": self.cellar} if self.cellar else {}),
            **({"terrace": self.terrace} if self.terrace else {}),
        }

    def _place(self, u, v):
        return [round(value, 2) for value in self.world(u, v)]


def box_plan(u, v, width, depth):
    """A rectangle around a point of the plan."""
    return [(u - width / 2, v - depth / 2), (u + width / 2, v - depth / 2), (u + width / 2, v + depth / 2), (u - width / 2, v + depth / 2)]


def side(ring, distance):
    """How far a point is to the left of a line, for cutting plans with `cut`."""
    (ax, ay), (bx, by) = ring
    length = hypot(bx - ax, by - ay)
    return lambda p: ((bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)) / length - distance


def cut(ring, inside):
    """The part of a convex plan where `inside` is not negative."""
    kept = []
    for a, b in edges(ring):
        u, v = inside(a), inside(b)
        if u >= 0:
            kept.append(a)
        if u * v < 0:
            t = u / (u - v)
            kept.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return kept
