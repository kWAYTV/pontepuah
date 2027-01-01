"""A list of coloured faces that shapes are added to, seen through a movable frame."""
from math import radians

from mathutils import Matrix, Vector


class Model:
    """Axes are Blender's: x east, y north, z up. Walls are drawn along x, with -y as the outside."""

    def __init__(self, faces=None, frame=None):
        self.faces = [] if faces is None else faces
        self.frame = frame or Matrix.Identity(4)

    def at(self, x=0, y=0, z=0, turn=0):
        """The same model with its origin moved, and turned anticlockwise by `turn` degrees."""
        move = Matrix.Translation((x, y, z)) @ Matrix.Rotation(radians(turn), 4, "Z")
        return Model(self.faces, self.frame @ move)

    def face(self, points, color):
        """Points run anticlockwise when seen from the visible side."""
        self.faces.append(([self.frame @ Vector(point) for point in points], color))
