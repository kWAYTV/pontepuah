"""The open ramps down to the car park under the Praza de Barcelos: concrete walls, a railing and the closed gate at the bottom."""
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import WHITE, srgb
from shapes.printed import printed
from shapes.solids import beam, box
from shapes.walls import along, panel
from sites.corridor import corridor
from sites.walkway import Walkway, plan_of

CONCRETE, PALE, WORN = srgb("a7a39a"), srgb("c3beb2"), srgb("77746e")
ASPHALT, LINE = srgb("55565a"), srgb("d8d6cc")
GATE, SHADE, STEEL = srgb("5f666b"), srgb("24262a"), srgb("8f979c")
PARKING_BLUE, YELLOW = srgb("1d5fae"), srgb("d9ab2b")
WALL, PARAPET, HEADROOM = 0.3, 0.45, 2.45
# The gate is this far under the lid, and the ramp is flat in front of it.
LID, FLAT = 1.4, 3.2
# The asphalt goes on a little under the street.
APRON = 0.3


class Ramp:
    """Runs from `start` at the gate to `end` in the street, with its other side `width` to the left of someone driving out."""

    def __init__(self, ground, start, end, width, depth):
        self.ground, self.site, self.width = ground, ground.site, width
        self.world = plan_of(start, end)
        self.length = ((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2) ** 0.5
        self.bottom = self._street(0) - depth
        self.site.cellar = [[round(value, 2) for value in self.world(u, v)] for u, v in ((0, 0), (self.length, 0), (self.length, width), (0, width))]
        self._walkable()

    def _street(self, u, v=None):
        return self.ground.at(*self.world(u, self.width / 2 if v is None else v))

    def _walkable(self):
        walkway = Walkway(self.site, self.world, 0)
        mouth, width = self.length, self.width
        walkway.floor((0, 0, self.bottom), (FLAT, 0, self.bottom), (FLAT, width, self.bottom), (0, width, self.bottom))
        walkway.floor((FLAT, 0, self.bottom), (mouth, 0, self._street(mouth, 0)), (mouth, width, self._street(mouth, width)), (FLAT, width, self.bottom))
        edge = [self.world(mouth, 0), self.world(LID, 0), self.world(LID, width), self.world(mouth, width)]
        self.site.collision = [*corridor(edge, WALL / 2), [self.world(u, v) for u, v in ((-0.3, 0), (LID, 0), (LID, width), (-0.3, width))]]

    def build(self):
        model = Model()
        plan = along(model, self.site.local(*self.world(0, 0)), self.site.local(*self.world(10, 0)))[0]
        mouth = self.length
        corners = (self._street(mouth, 0), self._street(mouth, self.width))
        plan.face([(0, 0, self.bottom), (FLAT, 0, self.bottom), (FLAT, self.width, self.bottom), (0, self.width, self.bottom)], ASPHALT)
        plan.face([(FLAT, 0, self.bottom), (mouth, 0, corners[0]), (mouth, self.width, corners[1]), (FLAT, self.width, self.bottom)], ASPHALT)
        street = self.ground.lowest([self.site.local(*self.world(mouth + APRON, v)) for v in (0, self.width)])
        plan.face([(mouth, 0, corners[0]), (mouth + APRON, 0, street), (mouth + APRON, self.width, street), (mouth, self.width, corners[1])], ASPHALT)
        self._line(plan)
        self._side(plan, 0, 1)
        self._side(plan, self.width, -1)
        self._gate(plan)
        return model

    def _slope(self, u):
        share = max(0, u - FLAT) / (self.length - FLAT)
        return self.bottom + (self._street(self.length) - self.bottom) * share

    def _line(self, plan):
        """Dashes between the way in and the way out."""
        middle = self.width / 2
        for i in range(int((self.length - 2) / 2.4)):
            u = 2 + i * 2.4
            plan.face([(u, middle - 0.06, self._slope(u) + 0.03), (u + 1.3, middle - 0.06, self._slope(u + 1.3) + 0.03), (u + 1.3, middle + 0.06, self._slope(u + 1.3) + 0.03), (u, middle + 0.06, self._slope(u) + 0.03)], LINE)

    def _side(self, plan, v, inwards):
        """A wall from the ramp to a little above the street, with a railing."""
        outer, steps = v - inwards * WALL, 10

        def quad(points, color):
            plan.face(points if inwards < 0 else points[::-1], color)

        stops = [self.length * i / steps for i in range(steps + 1)]
        tops = [self.ground.at(*self.world(u, v)) + PARAPET for u in stops]
        for a, b, low_top, high_top in zip(stops, stops[1:], tops, tops[1:]):
            low, high = self._slope(a) - 0.1, self._slope(b) - 0.1
            low_seam, high_seam = max(low, low_top - 0.7), max(high, high_top - 0.7)
            quad([(a, v, low), (b, v, high), (b, v, high_seam), (a, v, low_seam)], WORN)
            quad([(a, v, low_seam), (b, v, high_seam), (b, v, high_top), (a, v, low_top)], CONCRETE)
            quad([(a, v, low_top), (b, v, high_top), (b, outer, high_top), (a, outer, low_top)], PALE)
            quad([(a, outer, low_top), (b, outer, high_top), (b, outer, high_top - 1), (a, outer, low_top - 1)], CONCRETE)
            for lift in (0.3, 0.6):
                beam(plan, (a, v - inwards * 0.15, low_top + lift), (b, v - inwards * 0.15, high_top + lift), 0.05, STEEL, caps=False)
            beam(plan, (a, v - inwards * 0.15, low_top), (a, v - inwards * 0.15, low_top + 0.62), 0.05, STEEL, caps=False)
        end, top = self.length, tops[-1]
        near, far = min(v, outer), max(v, outer)
        plan.face([(end, near, top - 1), (end, far, top - 1), (end, far, top), (end, near, top)], CONCRETE)

    def _gate(self, plan):
        """Seen from the ramp: the lintel with its sign, and two shutters in the shade."""
        street = max(self._street(0, 0), self._street(0, self.width), self._street(LID, 0), self._street(LID, self.width))
        wall = plan.at(LID, 0, 0, 90)
        head = self.bottom + HEADROOM
        box(plan, (-0.3, -WALL, head), (LID, self.width + WALL, street + PARAPET), CONCRETE, underside=True)
        for i in range(2):
            left = self.width * i / 2 + 0.25
            right = self.width * (i + 1) / 2 - 0.25
            panel(wall, [(left, self.bottom), (right, self.bottom), (right, head), (left, head)], GATE, -LID + 0.1)
            for k in range(8):
                v = self.bottom + 0.15 + k * 0.29
                panel(wall, [(left, v), (right, v), (right, v + 0.03), (left, v + 0.03)], SHADE, -LID + 0.11)
        panel(wall, [(0, self.bottom), (self.width, self.bottom), (self.width, head), (0, head)], SHADE, -LID + 0.05)
        for v in (0, self.width / 2, self.width):
            box(wall, (v - 0.25, 0.0, self.bottom), (v + 0.25, LID - 0.05, head), PALE)
        for i in range(12):
            u = self.width * (i + 0.5) / 12
            panel(wall, rectangle(self.width / 24, 0.18, u, head), YELLOW if i % 2 else SHADE, 0.02)
        middle = self.width / 2
        panel(wall, rectangle(0.95, 0.95, middle, head + 0.3), PARKING_BLUE, 0.04)
        printed(wall, "P", middle - 0.2, head + 0.46, 0.62, WHITE, 0.06)
