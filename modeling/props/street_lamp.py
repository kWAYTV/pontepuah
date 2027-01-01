"""The black cast-iron lantern post of the old town."""
from math import pi

from shapes.model import Model
from shapes.palette import IRON, srgb
from shapes.solids import beam, box, lathe

LIGHT = srgb("fff0c8")
POST = [
    (0.2, 0), (0.2, 0.12), (0.15, 0.18), (0.15, 0.55), (0.18, 0.6), (0.09, 0.75), (0.07, 1.1), (0.095, 1.15),
    (0.06, 1.22), (0.045, 2.95), (0.085, 3.0), (0.05, 3.08), (0.04, 3.2), (0.13, 3.3), (0, 3.3),
]
GLASS_FOOT, GLASS_HEAD = (0.13, 3.3), (0.21, 3.72)
CAP = [(0.21, 3.7), (0.27, 3.72), (0.17, 3.86), (0.08, 3.92), (0.03, 4.0), (0.045, 4.05), (0, 4.12)]
CORNERS = 4


def build():
    iron, light = Model(), Model()
    lathe(iron, POST, 10, IRON)
    lathe(iron, CAP, CORNERS, IRON, start=pi / 4)
    lathe(light, [GLASS_FOOT, GLASS_HEAD], CORNERS, LIGHT, start=pi / 4)
    foot, head = (size * 0.5**0.5 for size in (GLASS_FOOT[0], GLASS_HEAD[0]))
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        beam(iron, (x * foot, y * foot, GLASS_FOOT[1]), (x * head, y * head, GLASS_HEAD[1]), 0.03, IRON, caps=False)
    box(iron, (-0.02, -0.28, 2.86), (0.02, 0.28, 2.9), IRON, underside=True)
    return {"street-lamp": iron, "light": light}
