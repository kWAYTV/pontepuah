"""Ruínas de San Domingos: five gothic apses open to the sky, the tall one in the middle, and scraps of the nave."""
from math import atan2, degrees

from shapes.masonry import buttress
from shapes.model import Model
from shapes.outlines import pointed_arch, rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT
from shapes.solids import box, lathe, prism
from shapes.walls import along, pierced_wall
from sites.site import Site

SITE = Site(x=-216, z=-27)

# Plan in metres from the south-east corner: x towards the north, y towards the vanished nave.
LENGTH = 37.3
ARCH_WALL = 7.6
THICKNESS = 0.9
MAIN = {"middle": 18.6, "half": 5.2, "depth": 10, "top": 17.5, "sill": 3.2, "lancet": 12.6, "arch": 15}
SMALL = {"half": 2.9, "depth": 6.4, "top": 9.2, "sill": 2.8, "lancet": 5.2, "arch": 7.8}
SMALL_MIDDLES = (3.6, 9.9, 27.3, 33.6)
# Broken courses left on top of the arch wall: start, end, foot, top.
RUBBLE = [
    (1.2, 4.6, 9.6, 10.6), (4.6, 8, 9.6, 11.4), (8, 12, 9.6, 13.2), (12, 13, 9.6, 15.1), (24.2, 28, 9.6, 13.6),
    (28, 31.5, 9.6, 11.8), (31.5, 35, 9.6, 10.2), (13, 14.6, 17.9, 18.4), (14.6, 16.9, 17.9, 19.4), (16.9, 18.3, 17.9, 18.7),
    (20.6, 23, 17.9, 18.6),
]


def apse_ring(middle, half, depth):
    """Five sides that close the apse, from its north shoulder round the east to the south one."""
    base = ARCH_WALL
    tip = base - depth
    shoulder = base - depth * 0.42
    bend = base - depth * 0.82
    return [
        (middle - half, base),
        (middle - half, shoulder),
        (middle - half * 0.72, bend),
        (middle - half * 0.27, tip),
        (middle + half * 0.27, tip),
        (middle + half * 0.72, bend),
        (middle + half, shoulder),
        (middle + half, base),
    ]


def build():
    ruins = Model()
    frame, _ = along(ruins, SITE.local(-209.3, -10.1), SITE.local(-219.2, -46.1))
    apse(frame, MAIN["middle"], MAIN)
    for middle in SMALL_MIDDLES:
        apse(frame, middle, SMALL)
    arch_wall(frame)
    nave_remains(frame)
    return {"san-domingos": ruins}


def apse(frame, middle, size):
    ring = apse_ring(middle, size["half"], size["depth"])
    for a, b in zip(ring, ring[1:]):
        wall, length = along(frame, a, b)
        if length > 1.5 and a[1] != ARCH_WALL and b[1] != ARCH_WALL:
            lancet = pointed_arch(length * 0.42, size["lancet"], length / 2, size["sill"], sides=3)
            pierced_wall(wall, length, -1.5, size["top"], 0.7, lancet, GRANITE)
            box(wall, (length / 2 - 0.07, 0.25, size["sill"]), (length / 2 + 0.07, 0.42, size["sill"] + size["lancet"] * 0.8), GRANITE_LIGHT)
        else:
            box(wall, (0, 0, -1.5), (length, 0.7, size["top"]), GRANITE)
        box(wall, (-0.15, -0.3, size["top"] - 0.1), (length + 0.15, 0.85, size["top"] + 0.4), GRANITE_LIGHT, underside=True)
    for x, y in ring[1:-1]:
        outward = degrees(atan2(y - (ARCH_WALL - size["depth"] * 0.4), x - middle))
        buttress(frame.at(x, y, 0, outward + 90), 0, 0.8, size["half"] * 0.24, size["top"] - 1)


def arch_wall(frame):
    """The transept wall, where each apse opens through a pointed arch."""
    openings = sorted([(m, SMALL) for m in SMALL_MIDDLES] + [(MAIN["middle"], MAIN)], key=lambda item: item[0])
    stops = [0, 6.75, 13, 24.2, 30.45, LENGTH]
    for (middle, size), start, end in zip(openings, stops, stops[1:]):
        top = 17.9 if size is MAIN else 9.6
        arch = pointed_arch(size["half"] * 1.62, size["arch"], middle - start, -1.5, sides=5)
        pierced_wall(frame.at(start, ARCH_WALL), end - start, -1.5, top, THICKNESS, arch, GRANITE)
    for start, end, foot, top in RUBBLE:
        box(frame, (start, ARCH_WALL, foot), (end, ARCH_WALL + THICKNESS, top), GRANITE)
    for u in stops[1:-1]:
        lathe(frame.at(u, ARCH_WALL + THICKNESS + 0.1), [(0.75, -1.5), (0.75, 0.6), (0.5, 0.8), (0.5, 6.2), (0.75, 6.7), (0, 6.8)], 8, GRANITE_LIGHT)


def nave_remains(frame):
    """Broken side walls, tombs and loose stones where the nave stood."""
    y = ARCH_WALL + THICKNESS
    for x, heights in ((0, (8.6, 7, 5.2, 3)), (LENGTH - 0.9, (8.8, 6.4, 3.4, 1.6))):
        for i, height in enumerate(heights):
            box(frame, (x, y + 1.7 * i, -1.5), (x + 0.9, y + 1.7 * (i + 1), height), GRANITE)
    for x, turn in ((5, 8), (13.5, -5), (24.5, 4), (31, -10)):
        tomb = frame.at(x, y + 3.4, 0, turn)
        box(tomb, (-1.1, -0.45, -0.5), (1.1, 0.45, 0.75), GRANITE_DARK)
        prism(tomb, rectangle(2.4, 1.1, 0, -0.55), 0.75, 0.95, GRANITE_LIGHT, underside=True)


def _wall_line(start, end):
    """A wall piece as a ring in world metres, from the plan's axes."""
    origin, far = (-209.3, -10.1), (-219.2, -46.1)
    ux, uz = (far[0] - origin[0]) / LENGTH, (far[1] - origin[1]) / LENGTH
    corners = [(start[0], start[1]), (end[0], start[1]), (end[0], end[1]), (start[0], end[1])]
    return [[round(origin[0] + x * ux + y * uz, 1), round(origin[1] + x * uz - y * ux, 1)] for x, y in corners]


def _collision():
    pieces = []
    for middle, size in [(MAIN["middle"], MAIN), *((m, SMALL) for m in SMALL_MIDDLES)]:
        ring = apse_ring(middle, size["half"], size["depth"])
        low = min(y for _, y in ring)
        pieces.append(((middle - size["half"], low), (middle + size["half"], ARCH_WALL + THICKNESS)))
    pieces += [((0, ARCH_WALL), (0.9, ARCH_WALL + 7.7)), ((LENGTH - 0.9, ARCH_WALL), (LENGTH, ARCH_WALL + 7.7))]
    return [_wall_line(*piece) for piece in pieces]


SITE.collision = _collision()
