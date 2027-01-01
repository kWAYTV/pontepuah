"""Paints the light of neon tubes and lamps on a room, because the game's sun doesn't reach inside."""
from dataclasses import dataclass

from mathutils import Vector

from shapes.model import Model

FINEST = 0.42
SOFTNESS = 0.3


@dataclass
class Lamp:
    """A tube through some points. `reach` is where its light has faded to half."""

    points: list
    color: tuple
    strength: float
    reach: float

    def on(self, point, normal):
        towards = min((_closest(a, b, point) - point for a, b in zip(self.points, self.points[1:])), key=lambda way: way.length_squared)
        distance = towards.length
        facing = normal.dot(towards) / distance if distance > 1e-6 else 1
        return self.strength * max(0, facing + SOFTNESS) / (1 + SOFTNESS) / (1 + (distance / self.reach) ** 2)


class Lights:
    """The lamps of a room, given in the same frame as its model."""

    def __init__(self, model, ambient):
        self.model, self.ambient, self.lamps = model, ambient, []

    def tube(self, points, color, strength=1.0, reach=0.9):
        self.lamps.append(Lamp([self.model.frame @ Vector(point) for point in points], color, strength, reach))

    def bulb(self, point, color, strength=1.0, reach=1.0):
        self.tube([point, point], color, strength, reach)

    def paint(self, room):
        """The faces of a room with the light in their colours."""
        painted = Model()
        for points, color in room.faces:
            for triangle in _split(points):
                normal = (triangle[1] - triangle[0]).cross(triangle[2] - triangle[0])
                if normal.length < 1e-9:
                    continue
                normal.normalize()
                painted.faces.append((triangle, [self._light(point, normal, color) for point in triangle]))
        return painted

    def _light(self, point, normal, color):
        light = list(self.ambient)
        for lamp in self.lamps:
            amount = lamp.on(point, normal)
            for i in range(3):
                light[i] += lamp.color[i] * amount
        return tuple(min(1, max(0, channel * lit)) for channel, lit in zip(color, light))


def _closest(a, b, point):
    along = b - a
    if along.length_squared < 1e-9:
        return a
    return a + along * min(1, max(0, (point - a).dot(along) / along.length_squared))


def _split(points):
    """Triangles small enough for the light to fade across them."""
    pending = [[points[0], b, c] for b, c in zip(points[1:], points[2:])]
    while pending:
        triangle = pending.pop()
        lengths = [(triangle[(i + 1) % 3] - triangle[i]).length for i in range(3)]
        longest = max(range(3), key=lambda i: lengths[i])
        if lengths[longest] <= FINEST or min(lengths) < 0.04:
            yield triangle
            continue
        a, b, c = triangle[longest], triangle[(longest + 1) % 3], triangle[(longest + 2) % 3]
        middle = (a + b) / 2
        pending += [[a, middle, c], [middle, b, c]]
