"""The 30 km/h sign found all over the city, facing +x."""
from math import cos, pi, sin

from shapes.model import Model
from shapes.palette import WHITE, srgb
from shapes.solids import beam, lathe

STEEL, RED, BLACK = srgb("9aa0a3"), srgb("c4201c"), srgb("141414")
HIGH, RADIUS = 2.45, 0.3
STROKES = [
    [(-0.15, 0.1), (-0.05, 0.1), (-0.03, 0.05), (-0.09, 0.0), (-0.03, -0.05), (-0.05, -0.1), (-0.15, -0.1)],
    [(0.05, 0.1), (0.12, 0.1), (0.15, 0.05), (0.15, -0.05), (0.12, -0.1), (0.05, -0.1), (0.02, -0.05), (0.02, 0.05), (0.05, 0.1)],
]


def build():
    sign = Model()
    lathe(sign, [(0.03, -0.1), (0.03, HIGH + 0.25), (0, HIGH + 0.26)], 8, STEEL)
    for radius, x, color in ((RADIUS, 0.05, RED), (RADIUS * 0.8, 0.053, WHITE)):
        sign.face(disc(radius, x), color)
    sign.face(disc(RADIUS, 0.035)[::-1], STEEL)
    front, back = disc(RADIUS, 0.05), disc(RADIUS, 0.035)
    for i in range(len(front)):
        n = (i + 1) % len(front)
        sign.face([back[i], back[n], front[n], front[i]], STEEL)
    for stroke in STROKES:
        for (y0, z0), (y1, z1) in zip(stroke, stroke[1:]):
            beam(sign, (0.05, y0, HIGH + z0), (0.05, y1, HIGH + z1), 0.036, BLACK)
    return {"street-sign": sign}


def disc(radius, x):
    return [(x, radius * cos(2 * pi * i / 24), HIGH + radius * sin(2 * pi * i / 24)) for i in range(24)]
