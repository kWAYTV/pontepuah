"""The rooster of Barcelos with a graduate's cap, as the school wears it, drawn again with flat shapes."""
from math import cos, pi, sin

from shapes.outlines import circle
from shapes.palette import WHITE, srgb
from shapes.walls import panel

BLACK, RED, YELLOW = srgb("1c1b1d"), srgb("c9292e"), srgb("e8b62c")
GREEN, CAP = srgb("3f9a4b"), srgb("26262a")


def rooster(wall, height):
    """Stands on the origin of a wall and looks to the right."""

    def shape(points, color, reach):
        panel(wall, [(u * height, v * height) for u, v in points], color, reach)

    def fan(middle, radius, start, end, color, reach, sides=10):
        """A slice of a circle, in degrees."""
        arc = [(middle[0] + radius * cos(pi * (start + (end - start) * i / sides) / 180), middle[1] + radius * sin(pi * (start + (end - start) * i / sides) / 180)) for i in range(sides + 1)]
        shape([middle, *arc], color, reach)

    shape([(-0.13, 0), (0.17, 0), (0.06, 0.1), (-0.02, 0.1)], GREEN, 0.01)
    shape([(-0.03, 0.08), (0.07, 0.08), (0.06, 0.24), (-0.02, 0.24)], YELLOW, 0.012)
    for radius, color, reach in ((0.3, BLACK, 0.014), (0.24, WHITE, 0.016), (0.215, BLACK, 0.018)):
        fan((-0.14, 0.44), radius, 75, 285, color, reach, 16)
    for angle in range(95, 275, 30):
        a = pi * angle / 180
        shape(circle(0.03, 8, -0.14 + 0.14 * cos(a), 0.44 + 0.14 * sin(a)), (RED, YELLOW, GREEN)[angle // 30 % 3], 0.02)
    shape([(-0.2, 0.42), (-0.05, 0.2), (0.1, 0.22), (0.19, 0.42), (0.17, 0.72), (0.05, 0.74), (0.0, 0.52)], BLACK, 0.022)
    heart(shape, (0.04, 0.38), 0.075)
    shape(circle(0.1, 14, 0.12, 0.75), RED, 0.024)
    shape([(0.2, 0.71), (0.33, 0.74), (0.2, 0.79)], YELLOW, 0.026)
    shape([(0.16, 0.58), (0.23, 0.62), (0.21, 0.7), (0.15, 0.68)], RED, 0.026)
    shape(circle(0.02, 8, 0.14, 0.78), WHITE, 0.028)
    shape([(0.03, 0.83), (0.2, 0.84), (0.2, 0.9), (0.03, 0.89)], CAP, 0.03)
    shape([(-0.06, 0.9), (0.12, 0.86), (0.3, 0.92), (0.11, 0.97)], CAP, 0.032)


def heart(shape, middle, size):
    u, v = middle
    shape([(u, v - size), (u + size, v + 0.2 * size), (u + 0.8 * size, v + 0.8 * size), (u + 0.35 * size, v + 0.9 * size), (u, v + 0.5 * size)], RED, 0.024)
    shape([(u, v - size), (u, v + 0.5 * size), (u - 0.35 * size, v + 0.9 * size), (u - 0.8 * size, v + 0.8 * size), (u - size, v + 0.2 * size)], RED, 0.024)
