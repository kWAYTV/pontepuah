"""Comisaría Provincial of the Policía Nacional: a narrow front of veined marble and sliding windows on Rúa Joaquín Costa, and the gate of its yard behind."""
from random import Random

from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import circle, edges, rectangle
from shapes.palette import GLASS, IRON, OPENING, WHITE, srgb
from shapes.solids import beam, box
from shapes.walls import along, panel
from sites.corridor import corridor
from sites.ground import Ground
from sites.site import Site

# The plot, clockwise as seen from above, from the left end of the front as seen from the street.
PLOT = [(324.77, 249.31), (327.26, 242.96), (330.52, 233.79), (333.33, 224.14), (334.75, 220.62), (340.15, 208.3), (353.57, 213.22), (350.88, 220.78), (338.02, 254.81)]
RIDGE = [(345, 216), (333.6, 246.2)]
PATIOS = [(341.2, 220.8), (335.6, 235.9)]
# The wall and gate at the mouth of the yard, seen from the street behind.
YARD_WALL = [(361.2, 191.8), (355.6, 191.7), (350.2, 191.5)]

SITE = Site(x=339.5, z=232, references=["9777006NG2997N"], collision=[PLOT, *corridor(YARD_WALL, 0.2)])
GROUND = Ground("comisaria-nacional", SITE)

LENGTH = 14.35
STREET = GROUND.at(331.4, 252)
FIRST, FLOORS, FLOOR = 3.55, 6, 2.98
EAVES = FIRST + FLOORS * FLOOR
DEEP = 0.8
MARBLE = [srgb("ebe7de"), srgb("e3ded3"), srgb("f0ede6")]
VEIN = srgb("c9b79d")
JOINT = srgb("c2bbae")
RIB = srgb("9a9286")
TILE, TILE_JOINT = srgb("d5d5d0"), srgb("bfc0bc")
BLIND = srgb("b9c0c0")
BRONZE, DARK = srgb("54463a"), srgb("25282a")
CREAM = srgb("cfc6b0")
ROOF, ROOF_COURSE = srgb("a9604d"), srgb("97523f")
NAVY = srgb("1b2749")
RED, YELLOW = srgb("b02a24"), srgb("e0ad2c")
CONCRETE = srgb("a5a39c")
OXBLOOD = srgb("7e2b28")


def build():
    model = Model()
    corners = [SITE.local(*corner) for corner in PLOT]
    front(along(model, corners[0], corners[-1], STREET)[0])
    sides = list(zip(corners, corners[1:]))
    for i, (end, start) in enumerate(sides):
        side(*along(model, start, end, STREET), i)
    roof(model, corners)
    yard_gate(model)
    return {"comisaria-nacional": model}


def front(wall):
    chance = Random(5)
    ground_floor(wall.at(0, DEEP))
    wall.face([(0, DEEP, FIRST - 0.3), (LENGTH, DEEP, FIRST - 0.3), (LENGTH, 0, FIRST - 0.3), (0, 0, FIRST - 0.3)], RIB)
    wall.face([(0, 0, FIRST - 0.3), (LENGTH, 0, FIRST - 0.3), (LENGTH, 0, FIRST), (0, 0, FIRST)], RIB)
    wall.face([(0, 0, FIRST), (LENGTH, 0, FIRST), (LENGTH, 0, EAVES + 0.5), (0, 0, EAVES + 0.5)], MARBLE[0])
    bays = 6
    width = LENGTH / bays
    for floor in range(FLOORS):
        foot = FIRST + floor * FLOOR
        for bay in range(bays):
            slabs(wall, bay * width, width, foot, 1.3, chance)
            sliding_window(wall, (bay + 0.5) * width, foot + 1.32, width - 0.35, 1.4, chance)
    for bay in range(bays + 1):
        u = min(max(bay * width, 0.06), LENGTH - 0.06)
        box(wall, (u - 0.06, -0.12, FIRST), (u + 0.06, 0, EAVES + 0.5), RIB, underside=True)
    box(wall, (-0.05, -0.2, EAVES + 0.5), (LENGTH + 0.05, 0.3, EAVES + 0.66), MARBLE[1], underside=True)
    for side, u in ((-1, 0), (1, LENGTH)):
        end = [(u, 0, -1.5), (u, DEEP, -1.5), (u, DEEP, FIRST), (u, 0, FIRST)]
        wall.face(end if side < 0 else end[::-1], RIB)
    sign(wall, 5.75)
    flag(wall, 6.9)


def slabs(wall, left, width, foot, height, chance):
    """Marble panels under a window, with their brown veins."""
    for column in range(3):
        start = left + width * column / 3
        panel(wall, [(start + 0.02, foot + 0.03), (start + width / 3, foot + 0.03), (start + width / 3, foot + height), (start + 0.02, foot + height)], chance.choice(MARBLE), 0.02)
    for _ in range(3):
        v = foot + 0.15 + chance.random() * (height - 0.4)
        drift = (chance.random() - 0.5) * 0.3
        middle = left + width * (0.3 + 0.4 * chance.random())
        for (a, va), (b, vb) in (((left + 0.1, v), (middle, v + drift)), ((middle, v + drift), (left + width - 0.1, v + drift * 0.3))):
            panel(wall, [(a, va), (b, vb), (b, vb + 0.03), (a, va + 0.02)], VEIN, 0.035)
    panel(wall, [(left, foot + height * 0.52), (left + width, foot + height * 0.52), (left + width, foot + height * 0.52 + 0.02), (left, foot + height * 0.52 + 0.02)], JOINT, 0.03)


def sliding_window(wall, u, v, width, height, chance):
    panel(wall, rectangle(width, height, u, v), WHITE, 0.03)
    for side in (-1, 1):
        middle = u + side * width / 4
        glass = rectangle(width / 2 - 0.13, height - 0.16, middle, v + 0.08)
        panel(wall, glass, GLASS, 0.05)
        drop = chance.choice((0.45, 0.8, 1))
        panel(wall, rectangle(width / 2 - 0.13, (height - 0.16) * drop, middle, v + 0.08 + (height - 0.16) * (1 - drop)), BLIND, 0.06)


def ground_floor(wall):
    """White tiles, an open passage with a glass door, and bronze windows."""
    wall.face([(0, 0, -1.5), (LENGTH, 0, -1.5), (LENGTH, 0, FIRST), (0, 0, FIRST)], TILE)
    for i in range(1, 8):
        panel(wall, rectangle(LENGTH, 0.015, LENGTH / 2, i * 0.4), TILE_JOINT, 0.01)
    for i in range(1, 29):
        panel(wall, rectangle(0.015, FIRST, i * 0.5, 0), TILE_JOINT, 0.01)
    panel(wall, rectangle(1, FIRST, 0.5, 0), MARBLE[1], 0.03)
    panel(wall, rectangle(3.6, 2.75, 2.8, 0), RIB, 0.02)
    panel(wall, rectangle(2.5, 2.65, 2.3, 0), DARK, 0.04)
    panel(wall, rectangle(2.3, 0.9, 2.3, 1.7), OPENING, 0.05)
    panel(wall, rectangle(0.95, 2.6, 4.1, 0), WHITE, 0.05)
    for u in (3.89, 4.31):
        panel(wall, rectangle(0.34, 2.4, u, 0.1), GLASS, 0.07)
    for u, width, panes in ((5.7, 1.6, 1), (9.3, 3.1, 2), (12.7, 2.4, 2)):
        panel(wall, rectangle(width, 1.15, u, 1.45), BRONZE, 0.05)
        for i in range(panes):
            part = (width - 0.1) / panes
            panel(wall, rectangle(part - 0.1, 0.95, u - width / 2 + 0.05 + part * (i + 0.5), 1.55), DARK, 0.07)
    panel(wall, rectangle(0.42, 0.32, 7, 2.15), YELLOW, 0.04)
    panel(wall, rectangle(0.3, 0.32, 7.45, 2.15), WHITE, 0.04)


def sign(wall, u):
    """The blue box with the star of the corps under a strip with the colours of the flag."""
    low, high = FIRST + 0.35, FIRST + 1.45
    box(wall, (u - 0.5, -0.42, low), (u + 0.5, 0, high), NAVY, underside=True)
    for v, height, color in ((high, 0.07, RED), (high + 0.07, 0.12, YELLOW), (high + 0.19, 0.07, RED)):
        box(wall, (u - 0.55, -0.47, v), (u + 0.55, 0, v + height), color, underside=True)
    face = wall.at(0, -0.42)
    panel(face, circle(0.2, 8, u, low + 0.72), srgb("c9ccd2"), 0.01)
    panel(face, circle(0.12, 8, u, low + 0.72), RED, 0.02)
    lettering(face, "POLICIA", u, low + 0.18, 0.16, WHITE, 0.01)


def flag(wall, u):
    foot = FIRST + FLOOR + 0.5
    tip = (u, -1.5, foot + 2.4)
    beam(wall, (u, 0, foot), tip, 0.06, WHITE)
    for i, color in enumerate((RED, YELLOW, RED)):
        a, b = (0, 0.3, 0.75)[i], (0.3, 0.75, 1.05)[i]
        # It hangs in folds from the pole, seen from both sides.
        cloth = [(u + 0.02, -1.45 + a * 0.55, foot + 2.3 - a * 0.9), (u + 0.02, -1.45 + b * 0.55, foot + 2.3 - b * 0.9), (u + 0.22, -1.4 + b * 0.5, foot + 0.9 - b * 0.9), (u + 0.22, -1.4 + a * 0.5, foot + 0.9 - a * 0.9)]
        wall.face(cloth, color)
        wall.face(cloth[::-1], color)


def side(wall, length, index):
    """Plain render with a window on every floor; the lower ones are hidden by the houses next door."""
    wall.face([(0, 0, -1.5), (length, 0, -1.5), (length, 0, EAVES), (0, 0, EAVES)], CREAM)
    yard, neighbour = index in (2, 3, 4, 5, 6), index in (0, 1, 7)
    count = max(1, round(length / 3.2))
    if length < 3.5 and index != 4:
        return
    chance = Random(index)
    for floor in range(FLOORS + 1):
        v = floor * FLOOR + (1.1 if floor == 0 else 1.5)
        if neighbour and floor < 5 or not yard and floor < 4:
            continue
        for i in range(count):
            sliding_window(wall, length * (i + 0.5) / count, v, 1.5, 1.25, chance)


def roof(model, corners):
    """Red tiles in four gentle slopes, cut by two light wells."""
    at = model.at(0, 0, STREET)
    (ax, ay), (bx, by) = (SITE.local(*point) for point in RIDGE)
    span = (bx - ax) ** 2 + (by - ay) ** 2

    def nearest(x, y):
        along_ridge = min(1, max(0, ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / span))
        return ax + (bx - ax) * along_ridge, ay + (by - ay) * along_ridge

    for end, start in edges(corners):
        low = [(*start, EAVES), (*end, EAVES)]
        high = [(*nearest(*end), EAVES + 1.5), (*nearest(*start), EAVES + 1.5)]
        at.face([*low, high[0]] if high[0] == high[1] else [*low, *high], ROOF)
        for k in range(1, 8):
            strip = []
            for t in (k / 8, k / 8 + 0.02):
                row = [tuple(a + (b - a) * t for a, b in zip(low[i], high[1 - i])) for i in (0, 1)]
                strip.append([(x, y, z + 0.02) for x, y, z in row])
            at.face([strip[0][0], strip[0][1], strip[1][1], strip[1][0]], ROOF_COURSE)
    for patio in PATIOS:
        x, y = SITE.local(*patio)
        well = at.at(x, y, 0, 68)
        box(well, (-2.2, -1.5, EAVES), (2.2, 1.5, EAVES + 1.75), CREAM)
        well.face([(-2, -1.3, EAVES + 1.76), (2, -1.3, EAVES + 1.76), (2, 1.3, EAVES + 1.76), (-2, 1.3, EAVES + 1.76)], OPENING)


def yard_gate(model):
    """A concrete wall with the notice board, and two red leaves of corrugated iron; the way in beside them stays open."""
    a, b, c = (SITE.local(*point) for point in YARD_WALL)
    foot = GROUND.at(355, 191.6)
    wall, length = along(model, a, b, foot)
    box(wall, (0, -0.1, -1), (length, 0.1, 2.5), CONCRETE)
    box(wall, (length - 0.25, -0.25, -1), (length + 0.25, 0.25, 3.4), CONCRETE)
    board = rectangle(1.3, 1.9, length - 1.2, 0.55)
    panel(wall, board, srgb("2b56a5"), 0.12)
    panel(wall, circle(0.17, 8, length - 1.2, 2.1), WHITE, 0.13)
    for i in range(6):
        panel(wall, rectangle(1, 0.05, length - 1.2, 0.75 + i * 0.2), WHITE, 0.13)
    gate, length = along(model, b, c, foot)
    for facing in (1, -1):
        leaf = gate if facing > 0 else along(model, c, b, foot)[0]
        leaf.face([(0.25, -0.03, 0.06), (length, -0.03, 0.06), (length, -0.03, 3.1), (0.25, -0.03, 3.1)], OXBLOOD)
        for i in range(1, 22):
            panel(leaf, rectangle(0.07, 3, 0.25 + i * (length - 0.25) / 22, 0.08), srgb("93403a"), 0.05)
    box(gate, (length - 0.08, -0.08, -0.5), (length + 0.08, 0.08, 3.2), IRON)
    box(gate, (length / 2 - 0.05, -0.07, -0.3), (length / 2 + 0.05, 0.07, 3.2), IRON)
