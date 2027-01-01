"""Ponte do Burgo: the piers, arches and parapets of the medieval bridge. The game draws the deck."""
from math import pi

from shapes.model import Model
from shapes.outlines import arc
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT
from shapes.shell import scallop
from shapes.solids import box, loft
from shapes.walls import along
from sites.site import Site

DECK = 4.9
START, END = (-18.7, -462.7), (62.1, -574.3)
SITE = Site(x=21.7, z=-518.5, deck=DECK)

ARCHES = 11
SPAN = 9.2
CROWN = DECK - 0.65
RIVERBED = -2
WALL = (2.45, 2.85)
PARAPET_TOP = DECK + 0.9
SIDES = 12


def build():
    bridge = Model()
    line, length = along(bridge, SITE.local(*START), SITE.local(*END))
    bay = length / ARCHES
    for side in (0, 180):
        flank = line.at(length / 2, 0, 0, side).at(-length / 2, -WALL[1])
        for i in range(ARCHES):
            spandrel(flank.at(i * bay), bay)
        for i in range(1, ARCHES):
            pier(flank.at(i * bay))
        parapet(flank, length)
    for i in range(ARCHES):
        vault(line.at((i + 0.5) * bay))
    return {"ponte-burgo": bridge}


def intrados(radius, middle=0):
    return arc(radius, SIDES, pi, 0, middle, CROWN - SPAN / 2)


def spandrel(flank, bay):
    """The side of one arch, with its ring of cut stones."""
    middle = bay / 2
    spring = CROWN - SPAN / 2
    curve = intrados(SPAN / 2, middle)
    face = [(0, RIVERBED), (middle - SPAN / 2, RIVERBED), *curve, (middle + SPAN / 2, RIVERBED), (bay, RIVERBED), (bay, DECK), (0, DECK)]
    flank.face([(u, 0, v) for u, v in face], GRANITE)
    outer = intrados(SPAN / 2 + 0.5, middle)
    for (a, b), (c, d) in zip(zip(curve, curve[1:]), zip(outer, outer[1:])):
        if min(a[1], b[1]) < spring:
            continue
        flank.face([(u, -0.08, v) for u, v in (a, b, d, c)], GRANITE_LIGHT)
        flank.face([(c[0], -0.08, c[1]), (d[0], -0.08, d[1]), (d[0], 0, d[1]), (c[0], 0, c[1])], GRANITE_LIGHT)


def vault(middle):
    curve = intrados(SPAN / 2)
    points = [(-SPAN / 2, RIVERBED), *curve, (SPAN / 2, RIVERBED)]
    for a, b in zip(points, points[1:]):
        middle.face([(a[0], -WALL[1], a[1]), (a[0], WALL[1], a[1]), (b[0], WALL[1], b[1]), (b[0], -WALL[1], b[1])], GRANITE_DARK)


def pier(flank):
    """A pointed cutwater with a sloping cap, and a shell carved above it."""
    half, reach, top = 1.65, 2.3, DECK - 2.1
    low = [(-half, 0, RIVERBED), (0, -reach, RIVERBED), (half, 0, RIVERBED)]
    high = [(x, y, top) for x, y, _ in low]
    loft(flank, [low, high], GRANITE_DARK)
    tip = (0, 0, top + 0.9)
    flank.face([high[0], high[1], tip], GRANITE)
    flank.face([high[1], high[2], tip], GRANITE)
    scallop(flank.at(0, 0, DECK - 0.85), 0.42, GRANITE_LIGHT)


def parapet(flank, length):
    thickness = WALL[1] - WALL[0]
    box(flank, (0, -0.15, DECK - 0.35), (length, 0, DECK - 0.05), GRANITE_LIGHT, underside=True)
    box(flank, (0, 0, DECK - 0.1), (length, thickness, PARAPET_TOP - 0.15), GRANITE, underside=True)
    box(flank, (0, -0.08, PARAPET_TOP - 0.15), (length, thickness, PARAPET_TOP), GRANITE_LIGHT)
