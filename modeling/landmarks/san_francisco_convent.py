"""The convent of San Francisco around its cloister, and the wings that were the tax office, joined to the church."""
from math import cos, pi, sin

from shapes.facades import balcony, coat_of_arms, column, guard_rail, sash_window
from shapes.masonry import finial
from shapes.outlines import arc, rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, OPENING, WHITE, srgb
from shapes.roofs import courtyard_roof
from shapes.solids import box, prism
from shapes.stonework import ashlar
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, opening, panel, wall_frames

FOOT = -8
EAVES = 12.4
PITCH = 0.32
SILL = -0.95
GLASS = srgb("6d7b83")
BLIND = srgb("d3d0c4")
DOOR = srgb("27303c")

# Wings that run into each other under the same eaves, as (u, v) rings.
WEST_WING = [(-4.2, -42.1), (-3.8, -0.6), (-14.1, -0.6), (-14.1, -41.9)]
LONG_WING = [(-28.6, -42), (-29.7, 50.4), (-40.1, 50.2), (-37.6, -41.6)]
INNER_WINGS = [
    [(-13, -41.8), (-13, -31), (-33, -31), (-33, -41.7)],
    [(-13, -25), (-13, -13), (-33, -13), (-33, -25)],
    [(-6.6, -2.4), (-6.6, 7.9), (-33, 7.9), (-33, -2.4)],
    [(-21.4, -24), (-21.4, 5), (-36, 5), (-36, -24)],
    [(-9.4, 36.7), (-9.4, 46.6), (-34, 46.6), (-34, 36.7)],
]
CLOISTER = [(-28, 8), (-0.6, 8), (-0.6, 35.8), (-28, 35.8)]

# Distances along the front from the middle of its door.
TOP_WINDOWS = [-17.7, -13, -9.9, -7.5, -5, -2.45, 0, 2.45, 4.8, 7.1, 9.5, 11.8, 16.2]
FLOOR_WINDOWS = [-17.7, -13, -9.9, -7.5, 7.1, 9.5, 11.8, 16.2]
LOW_WINDOWS = [-17.7, -15.3, -13, -9.9, -7.5, -5, 4.9, 9.2, 11.5, 16.2]


def convent(church):
    for ring in (WEST_WING, LONG_WING, *INNER_WINGS):
        prism(church, ring, FOOT, EAVES, GRANITE, lid=False)
        pitched_roof(church, ring, EAVES, PITCH, overhang=0.75, row=3.4)
    west, length = along(church, *WEST_WING[:2])
    front(west.at(21.9, 0, SILL), 21.9, length - 21.9)
    north, length = along(church, WEST_WING[3], WEST_WING[0])
    end_wall(north, length)
    long, length = along(church, LONG_WING[2], LONG_WING[3])
    rows(long, length, (-3.4, 0.8, 4.6, 8.4))
    end, length = along(church, LONG_WING[1], LONG_WING[2])
    rows(end, length, (0.8, 4.6, 8.4))
    end, length = along(church, LONG_WING[3], WEST_WING[3])
    rows(end, length, (0.8, 4.6, 8.4))
    cloister(church)
    sacristy(church)


def front(wall, left, right):
    """The west front of the wing that was the tax office, seen from above its middle door."""
    ashlar(wall, -left, right, 0.9, EAVES - SILL - 0.5, course=0.75, block=2.8)
    box(wall, (-left, -0.35, EAVES - SILL - 0.45), (right, 0, EAVES - SILL - 0.2), GRANITE_LIGHT, underside=True)
    for start, end in ((-left, -4.3), (4.3, right)):
        box(wall, (start, -1.1, FOOT), (end, 0, 0.1), GRANITE_DARK)
    for i, u in enumerate(TOP_WINDOWS):
        sash(wall, 1, 1.9, u, 10.35, (2, 4), BLIND if i % 4 == 1 else GLASS)
        guard_rail(wall, u - 0.5, u + 0.5, -0.08, 10.35, 0.55, 0.25)
    for i, u in enumerate(FLOOR_WINDOWS):
        sash(wall, 1.1, 2.15, u, 6.65, (2, 5), GLASS)
        balcony(wall, u - 0.95, u + 0.95, 6.6, 0.55, slab=0.2)
    for i, u in enumerate(LOW_WINDOWS):
        sash(wall, 1, 1.85, u, 2.6, (2, 4), BLIND if i % 3 == 0 else GLASS)
    for row in range(2):
        block(wall, rectangle(2.2, 0.32, 7.1, 1.9 - row * 0.42), GRANITE_LIGHT, 0.05)
        panel(wall, rectangle(1.9, 0.16, 7.1, 1.98 - row * 0.42), GRANITE_DARK, 0.06)
    portal(wall)
    crown(wall.at(0, 0, EAVES - SILL))


def sash(wall, width, height, u, v, panes, glass):
    sash_window(wall, rectangle(width, height, u, v), panes, WHITE, glass, 0.05, 0.17)


def portal(wall):
    """Paired columns that carry a long balcony over a round-arched door."""
    deep, half = 1.15, 4.05
    door = [(-1.3, 0), (1.3, 0), *arc(1.3, 10, 0, pi, 0, 3.1)]
    block(wall, [(-2, 0), (2, 0), *arc(2, 12, 0, pi, 0, 3.1)], GRANITE, 0.5)
    block(wall, [(-1.75, 0), (1.75, 0), *arc(1.75, 12, 0, pi, 0, 3.1)], GRANITE_LIGHT, 0.6)
    panel(wall, door, OPENING, 0.61)
    panel(wall, [(-1.1, 0), (1.1, 0), *arc(1.1, 10, 0, pi, 0, 2.6)], DOOR, 0.62)
    panel(wall, rectangle(0.05, 3.6, 0, 0), OPENING, 0.63)
    box(wall, (-2.1, -0.75, 2.85), (-1.3, 0, 3.1), GRANITE_LIGHT, underside=True)
    box(wall, (1.3, -0.75, 2.85), (2.1, 0, 3.1), GRANITE_LIGHT, underside=True)
    for side in (-1, 1):
        low, high = sorted((side * 2.05, side * half))
        box(wall, (low, -0.45, 0), (high, 0, 5.3), GRANITE)
        box(wall, (low - 0.05, -deep - 0.1, -1.2), (high + 0.05, 0, 0.25), GRANITE_LIGHT)
        for u in (2.45, 3.55):
            column(wall, side * u, -0.75, 0.25, 5.05, 0.34, GRANITE, 8)
    box(wall, (-half, -deep, 5.3), (half, 0, 5.75), GRANITE, underside=True)
    box(wall, (-half - 0.1, -deep - 0.1, 5.75), (half + 0.1, 0, 6), GRANITE_DARK, underside=True)
    box(wall, (-half, -deep, 6), (half, 0, 6.3), GRANITE)
    balcony(wall, -half - 0.35, half + 0.35, 6.55, 1.55, slab=0.25)
    for u in (-2.45, 0, 2.45):
        sash(wall, 1.15, 2.25, u, 6.6, (2, 5), GLASS)
        box(wall, (u - 0.95, -0.35, 9.15), (u + 0.95, 0, 9.4), GRANITE_DARK, underside=True)
        block(wall, [(u - 0.8, 9.4), (u + 0.8, 9.4), (u + 0.35, 9.68), (u, 9.85), (u - 0.35, 9.68)], GRANITE_LIGHT, 0.24)
    for i in range(6):
        steps(wall, 4.1 + 0.32 * i, deep + 0.45 + 0.34 * i, -0.17 * i)


def steps(wall, half, depth, top):
    """One step of the flight around the door, with its corners cut."""
    cut = min(1.1, depth * 0.5)
    ring = [(-half, 0), (-half, -depth + cut), (-half + cut, -depth), (half - cut, -depth), (half, -depth + cut), (half, 0)]
    prism(wall, ring, -2, top, GRANITE_LIGHT)


def crown(wall):
    """The royal arms between urns, over the middle of the eaves."""
    box(wall, (-4, -0.85, -0.25), (4, 0.6, 0.15), GRANITE_LIGHT, underside=True)
    box(wall, (-4, -0.6, 0.15), (4, 0.5, 0.75), GRANITE)
    arms = [(-1.9, 0.75), (1.9, 0.75), (1.2, 1), (0.7, 1.3), (0.6, 2.1), (-0.6, 2.1), (-0.7, 1.3), (-1.2, 1)]
    block(wall.at(0, 0.1), arms, GRANITE_LIGHT, 0.45)
    wall.face([(u, 0.1, v) for u, v in reversed(arms)], GRANITE_LIGHT)
    coat_of_arms(wall.at(0, -0.35), 0, 1.6, 1.6)
    for side in (-1, 1):
        finial(wall, side * 3.65, -0.1, 0.75, 1.1)


def end_wall(wall, length):
    ashlar(wall, 0, length, 0.5, EAVES - 0.6, course=0.75, block=2.8)
    for z in (1.9, 5.8, 9.4):
        for u in (length * 0.28, length * 0.72):
            sash(wall, 1, 1.85, u, z, (2, 4), GLASS)


def rows(wall, length, sills, spacing=3.6):
    count = max(1, int(length / spacing))
    for i in range(count):
        for sill in sills:
            u = (i + 0.5) * length / count
            panel(wall, rectangle(1.3, 2.05, u, sill - 0.15), GRANITE_LIGHT, 0.03)
            panel(wall, rectangle(0.98, 1.75, u, sill), GLASS, 0.045)


def cloister(church):
    prism(church, CLOISTER, FOOT, 5.8, GRANITE, lid=False)
    courtyard_roof(church, CLOISTER, 5.8, 1.5, 4.7)


def sacristy(church):
    """Low rooms behind the apses, the last with an oval window over the street."""
    ring = [(-13.9, 46.4), (-4.9, 46.4), (-4.9, 55.7), (-13.9, 55.6)]
    prism(church, ring, FOOT, 4.8, GRANITE, lid=False)
    pitched_roof(church, ring, 4.8, 0.4, overhang=0.5, row=2)
    street, length = along(church, ring[2], ring[3])
    oval = [(length / 2 + 0.6 * cos(i * pi / 6), 2.6 + 0.85 * sin(i * pi / 6)) for i in range(12)]
    opening(street, oval, GRANITE_LIGHT, OPENING, border=0.3)
    ring = [(-29.6, 46.4), (-13.8, 46.4), (-13.8, 50.6), (-29.6, 50.4)]
    prism(church, ring, FOOT, 4.4, GRANITE, lid=False)
    pitched_roof(church, ring, 4.4, 0.35, overhang=0.4, row=2)
    rows(church.at(-13.9, 50.6, 0, 180), 15.6, (-2, 1.4))
