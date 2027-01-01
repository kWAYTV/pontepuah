"""Domes, lanterns and the stone caps of baroque towers."""
from math import cos, pi, sin

from shapes.outlines import round_arch
from shapes.palette import GRANITE_LIGHT, OPENING, TERRACOTTA
from shapes.solids import lathe
from shapes.walls import around, panel


def dome(model, radius, height, sides=16, color=TERRACOTTA, steps=5):
    """Stands on z = 0 of the frame."""
    curve = [(radius * cos(pi / 2 * i / steps), height * sin(pi / 2 * i / steps)) for i in range(steps)]
    lathe(model, [*curve, (0, height)], sides, color)


def lantern(model, radius, height, color=GRANITE_LIGHT, cap=GRANITE_LIGHT):
    """An eight-sided glazed turret with its own small dome."""
    body = height * 0.62
    lathe(model, [(radius, 0), (radius, body), (radius * 1.2, body + 0.12), (radius * 1.2, body + 0.25)], 8, color, start=pi / 8)
    lathe(model, [(radius * 1.2, body + 0.25), (radius, body + 0.25)], 8, color, start=pi / 8)
    for i in range(8):
        wall = around(model, (0, 0), radius * cos(pi / 8), 45 * i, 0)
        panel(wall, round_arch(radius * 0.42, body * 0.75, 0, body * 0.12, sides=4), OPENING)
    dome(model.at(0, 0, body + 0.25), radius * 1.05, height * 0.26, 8, cap, steps=4)
    lathe(model.at(0, 0, body + 0.2 + height * 0.25), [(0.12, 0), (0.22, 0.25), (0.05, 0.5), (0, 0.9)], 6, color)
