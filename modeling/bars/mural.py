"""A painting on a front, made by the scripts in modeling/murals."""
from pathlib import Path

from mathutils import Vector

PICTURES = Path(__file__).resolve().parents[1] / "murals"


class Mural:
    """The picture covers a rectangle of the wall, whose lower left corner is the origin of `wall`."""

    def __init__(self, wall, picture, width, height):
        self.wall, self.picture, self.width, self.height = wall, PICTURES / picture, width, height
        self.faces = []

    def patch(self, left, right, bottom, top, reach, top_reach=None, wall=None, shift=(0, 0)):
        """A piece of the painting that stands out from the wall by `reach`.

        It can go on another wall, and `shift` is then how far its part of the picture is from the picture's corner.
        """
        corners = [(left, bottom, reach), (right, bottom, reach), (right, top, reach if top_reach is None else top_reach)]
        corners.append((left, top, corners[2][2]))
        points = [(wall or self.wall).frame @ Vector((u, -out, v)) for u, v, out in corners]
        self.faces.append((points, [((u + shift[0]) / self.width, (v + shift[1]) / self.height) for u, v, _ in corners]))
