"""The pilgrims' scallop, carved on several of the city's monuments."""
from math import cos, pi, sin


def scallop(wall, radius, color, ribs=8):
    """A half shell on a wall, with its hinge at the origin of the frame."""
    rim = [(radius * cos(pi * i / ribs), radius * sin(pi * i / ribs)) for i in range(ribs + 1)]
    for i, (a, b) in enumerate(zip(rim, rim[1:])):
        depths = (0.2, 0.06) if i % 2 else (0.06, 0.2)
        wall.face([(0, -0.06, -radius * 0.3), (a[0], -depths[0], a[1]), (b[0], -depths[1], b[1])], color)
