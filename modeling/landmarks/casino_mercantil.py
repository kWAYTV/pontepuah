"""The former Casino Mercantil in Curros Enríquez: a granite corner house under a slate attic, with Burger King in its whole ground floor."""
from math import cos, pi, sin

from shapes.facades import glazing, ledge, segmental_arch
from shapes.lettering import lettering
from shapes.masonry import cornice, string_course
from shapes.model import Model
from shapes.outlines import anticlockwise, circle, edges, grow, rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, TERRACOTTA, WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.stonework import ashlar, scroll
from shapes.walls import along, block, panel, walls
from shapes.white_ironwork import GLASS, IRONWORK, balcony, bow_window
from sites.ground import Ground
from sites.site import Site

WEST_END, SQUARE_WEST, SQUARE_EAST, STREET_END = (-60.23, -137.94), (-55.11, -123.41), (-52.19, -121.77), (-42.46, -124.38)
LOW_START, LOW_END = (-38.1, -133.38), (-33.58, -137.17)
NORTH_WEST, NORTH_EAST = (-58.97, -141.03), (-48.47, -146.64)
TALL = [NORTH_EAST, NORTH_WEST, WEST_END, SQUARE_WEST, SQUARE_EAST, STREET_END, LOW_START, (-39.39, -134.97)]
LOW = [(-39.39, -134.97), LOW_START, LOW_END, (-40.16, -144.7), (-44.28, -141.25)]
WING = [NORTH_EAST, (-44.28, -141.25), (-35.87, -148.31), (-38.86, -151.79)]
OUTLINE = [NORTH_EAST, NORTH_WEST, WEST_END, SQUARE_WEST, SQUARE_EAST, STREET_END, LOW_START, LOW_END, (-40.16, -144.7), (-35.87, -148.31), (-38.86, -151.79)]
SITE = Site(x=-48, z=-133, references=["9380205NG2998S"], collision=[OUTLINE])
GROUND = Ground("casino-mercantil", SITE)

FOOT = -2.5
FIRST, SECOND, CORNICE = 5.3, 9.5, 13.2
ATTIC, INSET = 2.9, 1.25
ARCH = (1.8, 3.95, 0.4)
JOINT = srgb("9c907d")
FRAME = srgb("f3f2ee")
ROOM = srgb("3a322b")
SLATES = (srgb("8d99a3"), srgb("828f9a"))
SEAM = srgb("b9c2c8")
RED, BUN = srgb("c8202c"), srgb("f0a52a")


def build():
    model = Model()
    base = model.at(0, 0, GROUND.at(*SQUARE_EAST) + 0.15)
    tall, low, wing = (SITE.ring(ring) for ring in (TALL, LOW, WING))
    walls(base, tall, CORNICE, GRANITE, FOOT)
    for z, height, reach in ((FIRST - 0.45, 0.3, 0.16), (SECOND - 0.35, 0.22, 0.12)):
        string_course(base, tall, z, height, reach)
    cornice(base, tall, CORNICE - 0.35, 0.5, 0.45)
    attic(base)
    lower_house(base, low, 10.9)
    lower_house(base, wing, 7.2)
    sides(base)
    return {"casino-mercantil": model}


def sides(base):
    """Every side as seen from the street, with its number of windows."""
    def side(start, end):
        return along(base, SITE.local(*start), SITE.local(*end))

    square, length = side(SQUARE_EAST, STREET_END)
    storeys(square, length, 3)
    for i, u in enumerate(axes(length, 3)):
        (shop_door if i < 2 else shop_window)(square, u)
        round_sign(square, u, 3.28)
    corner, length = side(SQUARE_WEST, SQUARE_EAST)
    chamfer(corner, length)
    for (start, end), count in (((WEST_END, SQUARE_WEST), 5), ((STREET_END, LOW_START), 3), ((NORTH_EAST, NORTH_WEST), 4)):
        wall, length = side(start, end)
        storeys(wall, length, count)
        for i, u in enumerate(axes(length, count)):
            shop_window(wall, u)
            if i % 2 == 0:
                round_sign(wall, u, 3.28)
    wall, length = side(NORTH_WEST, WEST_END)
    chamfer(wall, length)
    wall, length = side(LOW_START, LOW_END)
    for u in axes(length, 2):
        arch(wall, u, 0.1, 1.5, 3.7)
        for floor in (4.6, 7.8):
            french_window(wall, u, floor, 2.35)
    for floor in (4.6, 7.8):
        balcony(wall, 0.35, length - 0.35, floor)


def axes(length, count):
    margin = 0.35
    return [margin + (length - 2 * margin) * (i + 0.5) / count for i in range(count)]


def storeys(wall, length, count):
    ashlar(wall, 0.05, length - 0.05, 0.75, FIRST - 0.45, JOINT, 0.52, 1.3)
    ashlar(wall, 0.05, length - 0.05, FIRST, SECOND - 0.35, JOINT, 0.62, 1.7)
    ashlar(wall, 0.05, length - 0.05, SECOND, CORNICE - 0.4, JOINT, 0.62, 1.7)
    ledge(wall, 0, length, 0, 0.62, 0.1)
    middles = axes(length, count)
    for floor, tall in ((FIRST, 2.85), (SECOND, 2.65)):
        for u in middles:
            french_window(wall, u, floor, tall)
        balcony(wall, middles[0] - 1.15, middles[-1] + 1.15, floor)
    for before, after in zip(middles, middles[1:]):
        lamp(wall, (before + after) / 2)
    for u in middles:
        dormer(wall, u)


def chamfer(wall, length):
    """The cut corner: one tall window, a small balcony and a white glazed gallery."""
    u = length / 2
    ashlar(wall, 0.05, length - 0.05, 0.75, CORNICE - 0.4, JOINT, 0.6, 1.4)
    ledge(wall, 0, length, 0, 0.62, 0.1)
    shop_window(wall, u)
    french_window(wall, u, FIRST, 2.85)
    balcony(wall, u - 0.95, u + 0.95, FIRST)
    bow_window(wall, u, SECOND, 1.25, 3.0)
    dormer(wall, u)


def french_window(wall, u, floor, tall):
    block(wall, rectangle(1.55, tall + 0.3, u, floor), GRANITE_LIGHT, 0.07)
    panel(wall, rectangle(1.15, tall, u, floor + 0.03), GLASS, 0.085)
    inner = wall.at(0, -0.045)
    glazing(inner, 1.15, tall, u, floor + 0.03, (2, 1), FRAME, bar=0.1)
    panel(inner, rectangle(1.15, 0.1, u, floor + tall * 0.76), FRAME, 0.066)
    block(wall, rectangle(1.85, 0.16, u, floor + tall + 0.3), GRANITE_LIGHT, 0.2)


def arch(wall, u, foot, width=ARCH[0], height=ARCH[1]):
    """A wide opening under a flat arch of long stones."""
    outline = segmental_arch(width, height, ARCH[2], u, foot)
    panel(wall, grow(outline, 0.28), GRANITE_LIGHT, 0.035)
    top = foot + height
    for i in range(-3, 4):
        lean = i * 0.075
        middle = u + i * width / 6.4
        block(wall, [(middle - 0.11, top - 0.02 - abs(i) * 0.05), (middle + 0.11, top - 0.02 - abs(i) * 0.05), (middle + 0.13 + lean, top + 0.5), (middle - 0.13 + lean, top + 0.5)], GRANITE_LIGHT, 0.07)
    panel(wall, outline, FRAME, 0.05)
    panel(wall, grow(outline, -0.09), ROOM, 0.06)
    return outline


def shop_window(wall, u):
    arch(wall, u, 0.68)
    width, height, _ = ARCH
    panel(wall, rectangle(width - 0.1, 0.1, u, 3.05), FRAME, 0.07)
    panel(wall, rectangle(width - 0.24, 0.5, u, 0.8), srgb("8f4a2a"), 0.064)
    for x in (-0.45, 0.45):
        panel(wall, circle(0.13, 10, u + x, 2.55), srgb("ffd590"), 0.066)


def shop_door(wall, u):
    arch(wall, u, 0.05, height=ARCH[1] + 0.63)
    for x in (-0.42, 0.42):
        panel(wall, rectangle(0.78, 2.75, u + x, 0.08), FRAME, 0.07)
        panel(wall, rectangle(0.54, 1.45, u + x, 1.15), GLASS, 0.08)
        panel(wall, rectangle(0.54, 0.7, u + x, 0.24), GLASS, 0.08)
        beam(wall, (u + x * 0.3, -0.13, 1.0), (u + x * 0.3, -0.13, 1.6), 0.03, GRANITE_DARK)
    box(wall, (u - 1.05, -0.45, -0.3), (u + 1.05, 0, 0.05), GRANITE_LIGHT)


def round_sign(wall, u, v):
    """The name between the two halves of a bun, on the white board that fills the arch."""
    width, height, rise = ARCH
    foot = 3.1
    board = segmental_arch(width - 0.18, 0.68 + height - foot - 0.09, rise - 0.04, u, foot)
    panel(wall, board, WHITE, 0.09)
    at = wall.at(u, -0.1, v + 0.52)
    for turn in (0, pi):
        half = [(0.46 * cos(turn + pi * (0.1 + 0.8 * i / 8)), 0.47 * sin(turn + pi * (0.1 + 0.8 * i / 8))) for i in range(9)]
        panel(at, half, BUN, 0.02)
    panel(at, rectangle(1.06, 0.46, 0, -0.23), WHITE, 0.025)
    lettering(at, "BURGER", 0, 0.03, 0.19, RED, 0.035)
    lettering(at, "KING", 0, -0.21, 0.19, RED, 0.035)


def lamp(wall, u):
    beam(wall, (u, 0, 3.9), (u, -0.3, 3.9), 0.05, GRANITE_DARK)
    beam(wall, (u, -0.3, 3.1), (u, -0.3, 3.95), 0.17, srgb("efe6cf"), sides=8)


def attic(base):
    """Steep slates with rolled seams on the corners, and a low tiled roof on top."""
    foot = anticlockwise(SITE.ring(TALL[:-1]))
    top = grow(foot, -INSET)
    rows = 9
    for (a, b), (c, d) in zip(edges(foot), edges(top)):
        between = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        for i in range(rows):
            low, high = i / rows, (i + 1) / rows
            z0, z1 = (CORNICE + 0.15 + ATTIC * t for t in (low, high))
            base.face([(*between(a, c, low), z0), (*between(b, d, low), z0), (*between(b, d, high), z1), (*between(a, c, high), z1)], SLATES[i % 2])
        beam(base, (*a, CORNICE + 0.15), (*c, CORNICE + 0.15 + ATTIC), 0.14, SEAM, sides=6)
        beam(base, (*c, CORNICE + 0.15 + ATTIC), (*d, CORNICE + 0.15 + ATTIC), 0.16, SEAM, sides=6)
    middle = (sum(x for x, _ in top) / len(top), sum(y for _, y in top) / len(top))
    for a, b in edges(top):
        base.face([(*a, CORNICE + 0.15 + ATTIC), (*b, CORNICE + 0.15 + ATTIC), (*middle, CORNICE + ATTIC + 1.7)], TERRACOTTA)


def dormer(wall, u):
    """An arched window between carved scrolls that stands out of the slates."""
    at = wall.at(u, 0.4, CORNICE + 0.15)
    box(at, (-0.78, 0, 0), (0.78, 1.5, 2.05), GRANITE_LIGHT)
    hood = segmental_arch(2.0, 0.62, 0.42, 0, 2.0)
    block(at.at(0, -0.12), hood, GRANITE_LIGHT, 0.06)
    at.face([(x, 1.3, z) for x, z in reversed(hood)], GRANITE)
    for (a, b) in edges(hood):
        at.face([(a[0], -0.12, a[1]), (a[0], 1.3, a[1]), (b[0], 1.3, b[1]), (b[0], -0.12, b[1])], GRANITE)
    outline = segmental_arch(0.98, 1.72, 0.3, 0, 0.18)
    panel(at, grow(outline, 0.07), FRAME, 0.02)
    panel(at, grow(outline, -0.03), GLASS, 0.03)
    panel(at, rectangle(0.07, 1.68, 0, 0.18), FRAME, 0.04)
    panel(at, rectangle(0.92, 0.07, 0, 1.25), FRAME, 0.042)
    for x in (-0.92, 0.92):
        scroll(at, x, 0.4, 0.34)
        scroll(at, x * 0.96, 1.5, 0.24)
    block(at, [(-0.16, 2.1), (0.16, 2.1), (0.22, 2.75), (0, 2.9), (-0.22, 2.75)], GRANITE_LIGHT, 0.2)


def lower_house(base, ring, top):
    walls(base, ring, top, GRANITE, FOOT)
    cornice(base, ring, top - 0.25, 0.35, 0.3)
    prism(base, grow(anticlockwise(ring), 0.1), top + 0.1, top + 0.3, TERRACOTTA)
