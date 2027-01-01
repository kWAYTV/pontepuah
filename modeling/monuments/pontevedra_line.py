"""Pontevedra Line, by Richard Long: a path of rough white granite stones, 37 metres long, lying on the grass."""
from math import cos, pi, sin
from random import Random

from monuments.spot import Spot
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged

SPOT = Spot(42.439593, -8.634239, 80, 0, 0.35)
LONG, WIDE = 37.0, 1.35
TINTS = [srgb(code) for code in ("cfc8b8", "bdb5a4", "d9d4c8", "aaa292", "c6bca6")]


def build():
    stones, chance = Model(), Random(37)
    x = -LONG / 2
    while x < LONG / 2:
        for lane in range(3):
            y = (lane - 1) * WIDE / 3 + chance.uniform(-0.07, 0.07)
            stone(stones.at(x + chance.uniform(-0.12, 0.12), y, 0, chance.uniform(0, 360)), chance)
        x += 0.45
    return {"pontevedra-line": aged(stones, 0.5, 0.65, mottle=0.14)}


def stone(place, chance):
    color, sides = chance.choice(TINTS), chance.choice((4, 5, 5, 6))
    radius, height = chance.uniform(0.17, 0.28), chance.uniform(0.14, 0.33)
    turns = [2 * pi * k / sides + chance.uniform(-0.25, 0.25) for k in range(sides)]
    foot = [(radius * 1.05 * cos(a), radius * 0.85 * sin(a), -0.12) for a in turns]
    tilt = chance.uniform(-0.25, 0.25)
    head = [(radius * chance.uniform(0.55, 0.85) * cos(a), radius * 0.7 * sin(a), height + tilt * radius * cos(a)) for a in turns]
    for k in range(sides):
        n = (k + 1) % sides
        place.face([foot[k], foot[n], head[n], head[k]], color)
    place.face(head, tuple(min(1, c * 1.08) for c in color))
