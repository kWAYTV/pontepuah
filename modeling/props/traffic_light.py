"""A traffic light for cars, facing +x, with the one for people on its side. Each lamp is a mesh of its own so that
the game can switch it on."""
from math import cos, pi, sin

from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import box, lathe

BODY, POST = srgb("1c2224"), srgb("5c6366")
COLORS = {"red": srgb("d8281e"), "amber": srgb("eb9a18"), "green": srgb("23b45a")}


def build():
    light = Model()
    lamps = {name: Model() for name in COLORS}
    lathe(light, [(0.13, -0.1), (0.13, 0.25), (0.06, 0.32), (0.05, 3.15), (0.03, 3.2), (0, 3.2)], 10, POST)
    head(light.at(0.16, 0, 2.25), lamps, ["red", "amber", "green"], 0.1)
    walk = light.at(0, 0.0, 2.05, 90)
    head(walk.at(0.15, 0, 0), {name: Model(lamp.faces) for name, lamp in lamps.items()}, ["red", "green"], 0.085)
    box(light, (0.03, -0.05, 1.0), (0.12, 0.05, 1.22), srgb("d9a21b"), underside=True)
    return {"traffic-light": light} | lamps


def head(light, lamps, names, radius):
    pitch = radius * 2.75
    tall = pitch * len(names)
    box(light, (-0.09, -radius * 1.35, 0), (0.08, radius * 1.35, tall), BODY, underside=True)
    for i, name in enumerate(names):
        z = tall - pitch * (i + 0.5)
        lamp = Model(lamps[name].faces, light.frame)
        lamp.face([(0.092, radius * cos(a), z + radius * sin(a)) for a in _around(12)], COLORS[name])
        visor(light, radius * 1.12, z)


def visor(light, radius, z):
    """A hood over the lamp, drawn on both sides."""
    turns = [pi * (i / 6) * 1.2 - 0.1 * pi for i in range(7)]
    for a, b in zip(turns, turns[1:]):
        near = [(0.08, radius * cos(t), z + radius * sin(t)) for t in (a, b)]
        far = [(0.24 if 0.1 < t < 3.0 else 0.16, radius * cos(t), z + radius * sin(t)) for t in (a, b)]
        light.face([near[0], far[0], far[1], near[1]], BODY)
        light.face([near[1], far[1], far[0], near[0]], BODY)


def _around(count):
    return [2 * pi * i / count for i in range(count)]
