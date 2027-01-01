"""Centro Deportivo Municipal de Campolongo, the city's swimming pools: a white box that hangs over the entrance, a wall of ribbed steel, and sports courts on the roof."""
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import anticlockwise, circle, edges, rectangle
from shapes.palette import IRON, WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.walls import along, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, plan_of, solid

# Along the front on the walk by the church, from its south corner (u), and into the building (v).
SOUTH, NORTH = (36.4, 422.5), (48.7, 380.6)
world = plan_of(SOUTH, NORTH)
LENGTH = 43.67
BOX, BOX_DEPTH = 15, 40
STEEL_WALL, STEEL_REACH = (10.6, 25), 0.9
DECK_DEPTH = 51
WEST = [(11.3, DECK_DEPTH), (LENGTH, DECK_DEPTH), (LENGTH, 72), (11.3, 72)]
SOUTH_WEST = [(-1.6, 47.3), (11.3, 43), (11.3, 72), (-2.4, 72)]
PLANT = [(0, BOX_DEPTH), (BOX, BOX_DEPTH), (BOX, 47), (0, 47)]
# Under the box: the wall that slants in from the corner, and the doors at the end of it.
PORCH = [(0.3, 0), (6.2, 3.6), (STEEL_WALL[0], 3.6), (STEEL_WALL[0], 0)]
UNDER_BOX = [(0.3, 0), (6.2, 3.6), (STEEL_WALL[0], 3.6), (BOX, 3.6), (BOX, BOX_DEPTH), (0.3, BOX_DEPTH)]

SITE = Site(
    x=8,
    z=392,
    references=["9375003NG2997N"],
    collision=[
        solid(world, UNDER_BOX),
        solid(world, [(STEEL_WALL[0], -STEEL_REACH), (STEEL_WALL[1], -STEEL_REACH), (STEEL_WALL[1], 4), (STEEL_WALL[0], 4)]),
        solid(world, [(BOX, 0), (LENGTH, 0), (LENGTH, DECK_DEPTH), (BOX, DECK_DEPTH)]),
        solid(world, WEST),
        solid(world, SOUTH_WEST),
        solid(world, PLANT),
    ],
)
GROUND = Ground("piscinas-campolongo", SITE)

# Heights are metres above the sea. The ground falls from the north side to the park in the south.
FOOT = 8.5
FLOOR = 12.1
SOFFIT, TOP = FLOOR + 3.3, FLOOR + 9.8
STEEL_TOP, DECK = FLOOR + 4.9, FLOOR + 4.5
APRON = 7

PANEL, PANEL_JOINT, CREAM = srgb("e6e7e6"), srgb("8d9294"), srgb("d6d1c2")
STEEL, STEEL_DARK, GALVANISED = srgb("8ba0aa"), srgb("6d818b"), srgb("aab4b8")
GREY = srgb("767d80")
GLASS, DARK, CEILING = srgb("3f4e55"), srgb("20262a"), srgb("2b2624")
COURT, LINE = srgb("b9c0bf"), srgb("f3f4f2")
PAVING = srgb("8f9190")
LIME, GOLD = srgb("7fd13b"), srgb("f0e06a")
SOLAR = srgb("23272f")


def drawn(u, v):
    return GROUND.at(*world(u, v)) + GROUND.foot


def apron():
    """The paving that leads from the walk to the doors."""
    left, right = 0.3, STEEL_WALL[0]
    far = [(u, -APRON, drawn(u, -APRON) + 0.05) for u in (left, right)]
    return [*far, (right, 0, FLOOR), (left, 0, FLOOR)]


def walkways():
    walkway = Walkway(SITE, world, -GROUND.foot)
    walkway.floor(*[(*corner, FLOOR) for corner in anticlockwise(PORCH)])
    walkway.floor(*apron())


walkways()


def build():
    model = Model()
    plan = model.at(0, 0, -GROUND.foot)
    front, _ = along(plan, SITE.local(*SOUTH), SITE.local(*NORTH))
    white_box(front)
    porch(front)
    steel_wall(front)
    pool_windows(front)
    south_side(front.at(0, BOX_DEPTH, 0, -90))
    north_side(front.at(LENGTH, 0, 0, 90))
    roof_courts(front)
    solar_panels(front)
    halls(front)
    return {"piscinas-campolongo": model}


def cladding(wall, left, right, low, high, columns, rows, color=PANEL):
    """Big flat panels with thin open joints."""
    panel(wall, [(left, low), (right, low), (right, high), (left, high)], color, 0.02)
    for i in range(columns + 1):
        panel(wall, rectangle(0.03, high - low, left + (right - left) * i / columns, low), PANEL_JOINT, 0.03)
    for i in range(1, rows):
        panel(wall, rectangle(right - left, 0.03, (left + right) / 2, low + (high - low) * i / rows), PANEL_JOINT, 0.03)


def white_box(front):
    box(front, (0, 0, SOFFIT), (BOX, BOX_DEPTH, TOP), PANEL)
    prism(front, UNDER_BOX, FOOT, SOFFIT, CREAM, lid=False)
    cladding(front, 0, BOX, SOFFIT, TOP, 9, 4)
    for wall, length in ((front.at(BOX, 0, 0, 90), BOX_DEPTH), (front.at(BOX, BOX_DEPTH, 0, 180), BOX)):
        cladding(wall, 0, length, DECK, TOP, round(length / 1.67), 3)
    name = front.at(0, 0)
    lettering(name, "CAMPOLONGO", 5.55, SOFFIT + 2.35, 0.72, IRON, 0.06)
    lettering(name, "CENTRO DEPORTIVO MUNICIPAL", 5.55, SOFFIT + 1.88, 0.3, IRON, 0.06)
    shield = [(u * 0.75, v) for u, v in circle(0.38, 12, 0, 0)]
    panel(name, [(1.95 + u, SOFFIT + 2.75 + v) for u, v in shield], IRON, 0.06)
    for i in range(3):
        panel(name, rectangle(0.36, 0.04, 1.95, SOFFIT + 2.6 + i * 0.14), PANEL, 0.07)
    for left, right, v in ((0, BOX, -0.05), (0, BOX, BOX_DEPTH - 0.2)):
        box(front, (left, v, TOP), (right, v + 0.25, TOP + 0.12), PANEL_JOINT)


def porch(front):
    front.face([(*corner, FLOOR) for corner in anticlockwise(PORCH)], PAVING)
    front.face(apron(), PAVING)
    for near, far in ((3, 0), (1, 2)):
        a, b = apron()[near], apron()[far]
        front.face([(a[0], a[1], FOOT), (b[0], b[1], FOOT), b, a], PAVING)
    front.face([(*corner, SOFFIT + 0.01) for corner in reversed(anticlockwise([(0, 0), (BOX, 0), (BOX, 3.7), (0, 3.7)]))], CEILING)
    slanted, length = along(front, PORCH[0], PORCH[1])
    cladding(slanted, 0, length, FLOOR, SOFFIT, 4, 3, CREAM)
    for i in range(16):
        u, v, size = 1 + i * 0.58, 0.45 + (i * 7 % 5) * 0.42, 0.45 + (i * 3 % 4) * 0.13
        if v < (u - 0.3) * 0.6:
            front.face([(u + size, v, SOFFIT - 0.02), (u, v, SOFFIT - 0.02), (u, v + 0.08, SOFFIT - 0.02), (u + size, v + 0.08, SOFFIT - 0.02)], WHITE)
    doors = front.at(0, 3.6)
    left, right = PORCH[1][0], STEEL_WALL[0]
    panel(doors, rectangle(right - left, SOFFIT - FLOOR, (left + right) / 2, FLOOR), GLASS, 0.02)
    panel(doors, rectangle(right - left, 0.75, (left + right) / 2, SOFFIT - 0.75), GALVANISED, 0.04)
    for i in range(6):
        panel(doors, rectangle(0.07, SOFFIT - FLOOR, left + (right - left) * i / 5, FLOOR), GALVANISED, 0.05)
    panel(doors, rectangle((right - left) * 0.4, 0.5, left + (right - left) * 0.2, FLOOR + 0.1), GREY, 0.045)


def ribbed(wall, left, right, low, high, step=0.34):
    """Folded steel sheet with upright ribs."""
    panel(wall, [(left, low), (right, low), (right, high), (left, high)], STEEL, 0)
    for i in range(round((right - left) / step)):
        panel(wall, rectangle(0.08, high - low, left + (i + 0.5) * step, low), STEEL_DARK, 0.02)


def steel_wall(front):
    left, right = STEEL_WALL
    box(front, (left, -STEEL_REACH + 0.02, FOOT), (right, 3.7, STEEL_TOP), STEEL)
    ribbed(front.at(0, -STEEL_REACH), left, right, FOOT + 1, STEEL_TOP)
    ribbed(front.at(left, 3.6, 0, -90), 0, 3.6 + STEEL_REACH, FLOOR - 1, STEEL_TOP, 0.22)
    box(front, (left - 0.05, -STEEL_REACH - 0.06, STEEL_TOP), (right + 0.05, 0.3, STEEL_TOP + 0.1), STEEL_DARK, underside=True)
    board = front.at(left, 0.15, 0, -90)
    box(board, (-0.1, -0.16, FLOOR + 1.9), (0.85, -0.03, FLOOR + 3.1), DARK, underside=True)
    lettering(board, "BE", 0.38, FLOOR + 2.62, 0.3, GOLD, 0.18)
    lettering(board, "ONE", 0.38, FLOOR + 2.2, 0.3, LIME, 0.18)


def finned_windows(wall, left, right, low, high, spacing, slant=0.8):
    """A dark strip of glass behind upright steel fins, cut at a slant at its left end."""
    panel(wall, [(left + slant, low), (right, low), (right, high), (left, high)] if slant >= 0 else [(left, low), (right + slant, low), (right, high), (left, high)], GLASS, 0.04)
    for i in range(1, int((right - left) / spacing)):
        u = left + i * spacing
        if left + abs(slant) < u < right - abs(slant) * (slant < 0):
            box(wall, (u - 0.16, -0.26, low), (u + 0.16, 0, high), STEEL)


def pool_windows(front):
    """North of the steel, a low white storey with the pool hall behind its windows."""
    box(front, (BOX, 0, FOOT), (LENGTH, DECK_DEPTH, DECK), PANEL)
    left = STEEL_WALL[1]
    cladding(front, left, LENGTH, DECK - 1.6, DECK + 0.5, 9, 1)
    finned_windows(front, left + 0.4, LENGTH - 0.8, DECK - 3.4, DECK - 1.6, 1.25)
    box(front, (left, -2.4, FOOT + 1), (LENGTH, -2.05, drawn(34, -2.2) + 0.75), srgb("97948b"))


def south_side(wall):
    """Towards the park: glass behind tall fins, between the white band and the plinth."""
    length = BOX_DEPTH
    wall.face([(0, 0, FOOT), (length, 0, FOOT), (length, 0, SOFFIT), (0, 0, SOFFIT)], PANEL)
    cladding(wall, 0, length, FOOT, TOP, 24, 7)
    low, high = FLOOR - 0.6, TOP - 1.9
    corner = length - 6
    recess = [(6, low), (corner, low), (corner, SOFFIT), (length - 2, high), (6, high)]
    panel(wall, recess, GLASS, 0.05)
    for i in range(1, 29):
        u = 6 + i * 1.2
        foot = low if u <= corner else SOFFIT + (u - corner) * (high - SOFFIT) / 4
        if foot < high - 0.3:
            box(wall, (u - 0.07, -0.2, foot), (u + 0.07, 0, high), STEEL, underside=True)
    panel(wall, rectangle(corner - 6, SOFFIT - low - 0.6, (corner + 6) / 2, low), STEEL_DARK, 0.06)


def north_side(wall):
    cladding(wall, 0, DECK_DEPTH, FOOT, DECK + 0.5, 30, 3)
    finned_windows(wall, 6, 44, DECK - 1.7, DECK - 0.5, 1.25)


def roof_courts(front):
    """Two courts behind a high fence, on the roof of the pool hall."""
    left, right, near, far = BOX + 0.3, LENGTH - 0.3, 0.3, DECK_DEPTH - 0.3
    front.face([(left, near, DECK + 0.02), (right, near, DECK + 0.02), (right, far, DECK + 0.02), (left, far, DECK + 0.02)], COURT)
    for u0, v0, u1, v1 in ((BOX, 0, LENGTH, 0.25), (LENGTH - 0.25, 0, LENGTH, DECK_DEPTH), (BOX, DECK_DEPTH - 0.25, LENGTH, DECK_DEPTH)):
        box(front, (u0, v0, DECK), (u1, v1, DECK + 0.5), PANEL)
    for start in (3.5, 27.5):
        ring = [(left + 3, start), (right - 3, start), (right - 3, start + 20), (left + 3, start + 20)]
        for (a, b), (c, d) in [*edges(ring), ((left + 3, start + 10), (right - 3, start + 10))]:
            if a == c:
                flat = [(a - 0.05, min(b, d)), (a + 0.05, min(b, d)), (a + 0.05, max(b, d)), (a - 0.05, max(b, d))]
            else:
                flat = [(min(a, c), b - 0.05), (max(a, c), b - 0.05), (max(a, c), b + 0.05), (min(a, c), b + 0.05)]
            front.face([(u, v, DECK + 0.04) for u, v in flat], LINE)
    fence = [(BOX + 2, 0.6), (LENGTH - 0.6, 0.6), (LENGTH - 0.6, DECK_DEPTH - 0.6), (BOX + 2, DECK_DEPTH - 0.6)]
    for start, end in zip(fence, fence[1:]):
        wall, length = along(front, start, end)
        posts = round(length / 5)
        for i in range(posts + 1):
            beam(wall, (length * i / posts, 0, DECK), (length * i / posts, 0, DECK + 4.3), 0.12, GALVANISED)
        for lift in (1.1, 2.2, 4.3):
            beam(wall, (0, 0, DECK + lift), (length, 0, DECK + lift), 0.05 if lift < 4 else 0.09, GALVANISED, sides=3, caps=False)


def solar_panels(front):
    """Six rows along the box, as in the aerial photograph."""
    for row in range(6):
        u = 1.6 + row * 2.1
        front.face([(u, 3, TOP + 0.2), (u + 1.5, 3, TOP + 0.65), (u + 1.5, BOX_DEPTH - 3, TOP + 0.65), (u, BOX_DEPTH - 3, TOP + 0.2)], SOLAR)
        front.face([(u + 1.5, 3, TOP), (u + 1.5, BOX_DEPTH - 3, TOP), (u + 1.5, BOX_DEPTH - 3, TOP + 0.65), (u + 1.5, 3, TOP + 0.65)], GREY)


def halls(front):
    """The older halls at the west end and the yard for machines, known only from above."""
    for ring, top in ((WEST, DECK + 0.6), (SOUTH_WEST, DECK - 1.2)):
        prism(front, ring, FOOT, top, PANEL, lid=False)
        front.face([(*corner, top - 0.2) for corner in anticlockwise(ring)], srgb("a9aeb0"))
        for start, end in edges(anticlockwise(ring)):
            wall, length = along(front, start, end)
            for i in range(1, round(length / 1.7)):
                panel(wall, rectangle(0.03, top - FOOT, length * i / round(length / 1.7), FOOT), PANEL_JOINT, 0.02)
            panel(wall, rectangle(length - 2, 1.1, length / 2, top - 1.9), GLASS, 0.03)
    prism(front, PLANT, FOOT, FLOOR + 2, GREY)
    for i in range(3):
        box(front, (2 + i * 4, BOX_DEPTH + 2, FLOOR + 2), (4.4 + i * 4, BOX_DEPTH + 5, FLOOR + 3.4), GALVANISED)
