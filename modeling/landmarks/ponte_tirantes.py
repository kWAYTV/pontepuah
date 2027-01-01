"""Ponte dos Tirantes: one leaning concrete pylon on the south bank, holding the deck with a fan of cables."""
from mathutils import Vector

from shapes.model import Model
from shapes.palette import CONCRETE, srgb
from shapes.solids import beam, box, loft
from sites.site import Site

DECK = 4.5
SITE = Site(x=651.5, z=-340, deck=DECK)

CABLE = srgb("e8ebec")
BASE_BOTTOM = -2
TOP = DECK + 58
LEAN = 11.5
BACKWARDS = Vector((-0.22, -0.975))
SIDEWAYS = Vector((0.975, -0.22))
# Along the pylon: height, half length towards the river, half length towards the bank, half width.
SECTIONS = [(BASE_BOTTOM, 6.2, 3.4, 2.3), (DECK + 2, 4.8, 3.1, 2.1), (DECK + 8, 3.2, 2.6, 1.7), (DECK + 18, 2.3, 2.1, 1.4), (TOP, 1.3, 1.3, 0.9)]
# The strip between the two carriageways, from the pylon to the north bank.
MEDIAN = [(648.7, -355), (646, -370), (635.2, -426), (631.8, -447), (629.4, -462)]
RIVER_CABLES = 17
BACK_CABLES = 12
BACK_ANCHORS = [((651, -299), (655, -282)), ((633, -301), (627, -284))]


def build():
    bridge = Model()
    pylon(bridge)
    for i in range(RIVER_CABLES):
        share = i / (RIVER_CABLES - 1)
        cable(bridge, 0.36 + 0.6 * share, median_at(share), DECK)
    for row in BACK_ANCHORS:
        anchorage(bridge, row)
        for i in range(BACK_CABLES):
            share = i / (BACK_CABLES - 1)
            start, end = (Vector(SITE.local(*point)) for point in row)
            cable(bridge, 0.4 + 0.56 * share, start.lerp(end, share), DECK + 0.6)
    return {"ponte-tirantes": bridge}


def axis(height):
    """Where the leaning pylon's axis is at a height."""
    return BACKWARDS * LEAN * (height - DECK) / (TOP - DECK)


def pylon(bridge):
    rings = []
    for height, river, bank, half in SECTIONS:
        middle = axis(height)
        corners = [(-river, half * 0.6), (-river, -half * 0.6), (-river * 0.4, -half), (bank, -half), (bank, half), (-river * 0.4, half)]
        points = [middle + BACKWARDS * along + SIDEWAYS * across for along, across in corners]
        rings.append([(*point, height) for point in points])
    loft(bridge, rings, CONCRETE, end_cap=True)


def cable(bridge, share, anchor, height):
    """`share` is how far up the pylon the cable is held."""
    top = DECK + (TOP - DECK) * share
    beam(bridge, (*axis(top), top), (*anchor, height), 0.2, CABLE, sides=3, caps=False)


def median_at(share):
    points = [Vector(SITE.local(*point)) for point in MEDIAN]
    lengths = [(b - a).length for a, b in zip(points, points[1:])]
    distance = share * sum(lengths)
    for a, b, length in zip(points, points[1:], lengths):
        if distance <= length:
            return a.lerp(b, distance / length)
        distance -= length
    return points[-1]


def anchorage(bridge, row):
    """The low concrete wall that ties the back cables to the ground."""
    start, end = (Vector(SITE.local(*point)) for point in row)
    turn = Vector((1, 0)).angle_signed(end - start)
    at = bridge.at(*start, 0, -turn * 57.29578)
    box(at, (-1, -0.9, 0), ((end - start).length + 1, 0.9, DECK + 0.8), CONCRETE)
