"""A wall turned on its side, for names that climb a corner."""


class Upright:
    """What is drawn along it goes up from (u, v) of the real wall."""

    def __init__(self, wall, u, v):
        self.wall, self.u, self.v = wall, u, v

    def face(self, points, color):
        self.wall.face([(self.u - z, y, self.v + x) for x, y, z in points], color)
