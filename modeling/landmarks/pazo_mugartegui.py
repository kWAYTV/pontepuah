"""Pazo de Mugartegui: an arcade on Praza da Pedreira under a tall carved centrepiece with a sundial."""
from math import cos, hypot, pi, sin

from shapes.facades import DARK_FRAME, DARK_GLASS, balcony, coat_of_arms, segmental_arch, window
from shapes.masonry import iron_cross
from shapes.model import Model
from shapes.outlines import circle, rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, IRON, WHITE, srgb
from shapes.solids import beam, box, ellipsoid, lathe, loft, prism
from shapes.stonework import arcade, ashlar, chimney, scroll
from shapes.tiled_roofs import pitched_roof
from shapes.walls import FOUNDATION, along, block, opening, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, pillars, plan_of, solid

PLAN = [(63.1, -299.5), (83.3, -296.4), (85.5, -312.6), (65.3, -315.6)]
PORCH = 3
STONE = srgb("b8aa8f")
SHUTTER = srgb("e9e9e6")
SLAT = srgb("c4c6c6")
DOOR = srgb("23221f")
FLOOR, EAVES = 3.75, 7.7
BAY, CENTER = 2.72, 3.1
ARCADE = 0.7
RELIEF = srgb("cbbd97")
PAVING = srgb("948b7c")

world = plan_of(PLAN[0], PLAN[1])
WIDTH = hypot(PLAN[1][0] - PLAN[0][0], PLAN[1][1] - PLAN[0][1])
DEPTH = 16.3


def solids():
    """The house behind the arcade, the corners and the piers."""
    middle = WIDTH / 2
    reach = CENTER / 2 + 3 * BAY
    columns = [(middle + side * (CENTER / 2 + BAY * i), ARCADE / 2) for side in (-1, 1) for i in range(4)]
    corners = [[(a, 0), (b, 0), (b, ARCADE), (a, ARCADE)] for a, b in ((0, middle - reach), (middle + reach, WIDTH))]
    ends = [[(a, 0), (a + 0.5, 0), (a + 0.5, PORCH), (a, PORCH)] for a in (0, WIDTH - 0.5)]
    return [solid(world, ring) for ring in ([(0, PORCH), (WIDTH, PORCH), (WIDTH, DEPTH), (0, DEPTH)], *corners, *ends)] + pillars(world, columns, 0.4, 0.4)


SITE = Site(x=74, z=-306, references=["9481415NG2998S"], collision=solids())
GROUND = Ground("pazo-mugartegui", SITE)


def pavement():
    """Under the arches the paving climbs with the square."""
    low, high = (max(GROUND.at(*world(u, v)) for v in (0, PORCH)) + 0.06 for u in (0, WIDTH))
    return [(0, 0, low), (WIDTH, 0, high), (WIDTH, PORCH, high), (0, PORCH, low)]


Walkway(SITE, world, 0).floor(*pavement())


def build():
    house = Model()
    front, width = along(house, SITE.local(*PLAN[0]), SITE.local(*PLAN[1]))
    depth = DEPTH
    front.face(pavement(), PAVING)
    front.face([(0, 0, FOUNDATION), (width, 0, FOUNDATION), *pavement()[1::-1]], PAVING)
    prism(front, [(0, 0), (width, 0), (width, depth), (0, depth)], FLOOR, EAVES, STONE, lid=False)
    front.face([(0, depth, FLOOR), (width, depth, FLOOR), (width, 0, FLOOR), (0, 0, FLOOR)], GRANITE_DARK)
    prism(front, [(0, PORCH), (width, PORCH), (width, depth), (0, depth)], FOUNDATION, FLOOR, STONE, lid=False)
    for left in (0, width - 0.5):
        prism(front, [(left, 0), (left + 0.5, 0), (left + 0.5, PORCH), (left, PORCH)], FOUNDATION, FLOOR, STONE, lid=False)
    middle = width / 2
    portico(front, middle)
    upper_floor(front, width, middle)
    pitched_roof(front, [(0, 0), (width, 0), (width, depth), (0, depth)], EAVES + 0.1, 0.48, overhang=0.35)
    centerpiece(front.at(middle))
    back(front, width, depth)
    for u, y in ((middle - 3.5, 2.6), (middle + 4.4, 2.2)):
        lathe(front.at(u, y, EAVES), [(0.13, 0), (0.13, 2.6), (0, 2.6)], 8, srgb("5a3a32"))
    chimney(front, width - 4.5, 10, EAVES, 12.4, 1.2, 0.8, GRANITE)
    iron_cross(front, middle + 3, depth / 2, 11.4, 1.3)
    urn(front.at(width - 0.35, 0.3, EAVES + 0.1))
    return {"pazo-mugartegui": house}


def portico(front, middle):
    half = CENTER / 2
    for start in (middle - half - 3 * BAY, middle + half):
        arcade(front, [start + BAY * i for i in range(4)], FOUNDATION, FLOOR, ARCADE, 3.2, pier=0.68, color=STONE, columns=True)
        for i in range(3):
            block(front, rectangle(0.3, 0.45, start + BAY * (i + 0.5), 3.1), GRANITE_LIGHT, 0.12)
    arcade(front, [middle - half + 0.1, middle + half - 0.1], FOUNDATION, FLOOR, ARCADE, 3.2, pier=0.9, color=STONE)
    left, right = middle - half - 3 * BAY, middle + half + 3 * BAY
    for a, b in ((0, left), (right, 2 * middle)):
        box(front, (a, 0, FOUNDATION), (b, 0.7, FLOOR), STONE)
    back = front.at(0, PORCH)
    for i, u in enumerate((middle - half - 2.5 * BAY, middle - half - 1.5 * BAY, middle - half - 0.5 * BAY, middle + half + 0.5 * BAY, middle + half + 1.5 * BAY, middle + half + 2.5 * BAY)):
        if i % 2:
            opening(back, rectangle(1.2, 2.5, u, -0.3), GRANITE_LIGHT, DOOR, border=0.15, reach=0.06)
        else:
            window(back, 1.2, 1.6, u, 1, panes=(4, 4), glass=DARK_GLASS, frame=DARK_FRAME, border=0.14, reach=0.05, sill=False)
    opening(back, rectangle(1.9, 2.8, middle, -0.3), GRANITE_LIGHT, DOOR, border=0.18, reach=0.06)


def upper_floor(front, width, middle):
    ashlar(front, 0, width, FLOOR + 0.2, EAVES - 0.35)
    block(front, rectangle(width, 0.16, middle, FLOOR), GRANITE_LIGHT, 0.12)
    block(front, rectangle(width + 0.3, 0.2, middle, EAVES - 0.38), GRANITE_LIGHT, 0.16)
    block(front, rectangle(width + 0.5, 0.22, middle, EAVES - 0.18), GRANITE_LIGHT, 0.32)
    for side in (-1, 1):
        for i in range(3):
            shuttered_window(front, middle + side * (CENTER / 2 + BAY * (i + 0.5)))
        block(front, rectangle(0.5, EAVES - 0.4 - FLOOR, middle + side * (width / 2 - 0.25), FLOOR), GRANITE_LIGHT, 0.1)


def shuttered_window(wall, u, v=FLOOR + 0.25):
    """Louvred white shutters under a shallow arch, with lugs on the surround."""
    width, height = 1.2, 2.65
    outline = segmental_arch(width, height, 0.22, u, v)
    opening(wall, outline, GRANITE_LIGHT, SHUTTER, border=0.2, reach=0.09)
    for side in (-1, 1):
        block(wall, rectangle(0.16, 0.55, u + side * 0.88, v + height - 0.75), GRANITE_LIGHT, 0.09)
        for i in range(11):
            panel(wall, rectangle(0.46, 0.055, u + side * 0.29, v + 0.12 + i * 0.205), SLAT, 0.05)
    panel(wall, rectangle(0.03, height - 0.05, u, v), srgb("8a8a88"), 0.052)


def centerpiece(at):
    """The door bay between giant pilasters, crowned by the shield, the sundial and a sun."""
    for side in (-1, 1):
        u = side * CENTER / 2
        box(at, (u - 0.42, -0.38, FOUNDATION), (u + 0.42, 0, 0.35), GRANITE)
        box(at, (u - 0.34, -0.3, 0.35), (u + 0.34, 0, EAVES - 0.7), STONE)
        box(at, (u - 0.42, -0.4, EAVES - 0.85), (u + 0.42, 0, EAVES - 0.6), GRANITE_LIGHT, underside=True)
        box(at, (u - 0.36, -0.34, EAVES - 0.6), (u + 0.36, 0, EAVES - 0.1), STONE)
        box(at, (u - 0.62, -0.62, EAVES - 0.1), (u + 0.62, 0, EAVES + 0.2), GRANITE_LIGHT, underside=True)
    shuttered_window(at, 0)
    balcony(at, -1.15, 1.15, FLOOR + 0.16, depth=0.75, slab=0.18)
    for u in (-0.95, -0.35, 0.3, 0.95):
        lathe(at.at(u, -0.75, FLOOR + 1.05), [(0.07, 0), (0.12, 0.2), (0, 0.2)], 6, srgb("a4583c"))
        ellipsoid(at, (u, -0.75, FLOOR + 1.35), (0.18, 0.15, 0.13), srgb("c73d76"), rings=4, sides=6)
    slab(at, [(-1.12, EAVES - 0.75), (1.12, EAVES - 0.75), (1.12, 11.05), (-1.12, 11.05)], 0.42, 0.6, STONE)
    for side in (-1, 1):
        swell = [(side * u, v) for u, v in ((1.12, EAVES + 0.2), (2.05, EAVES + 0.2), (1.95, EAVES + 0.42), (1.6, EAVES + 0.78), (1.12, EAVES + 1.05))]
        slab(at, swell if side > 0 else swell[::-1], 0.35, 0.4, GRANITE_DARK)
        slope = [(side * u, v) for u, v in ((1.12, EAVES + 1.05), (1.75, EAVES + 1.05), (1.35, EAVES + 1.4), (1.2, EAVES + 2))]
        slab(at, slope if side > 0 else slope[::-1], 0.1, 0.4, STONE)
        scroll(at.at(0, -0.12), side * 1.62, EAVES + 1.35, 0.62)
        slab(at, circle(0.31, 10, side * 1.62, EAVES + 1.35), 0.2, 0.2, GRANITE_LIGHT)
        block(at, rectangle(0.26, 2.9, side * 0.98, EAVES + 0.2), GRANITE_LIGHT, 0.54)
        box(at, (side * 1.05 - 0.42, -0.72, 10.8), (side * 1.05 + 0.42, 0.6, 11.07), GRANITE_LIGHT, underside=True)
        box(at, (side * 1.05 - 0.34, -0.55, 11.07), (side * 1.05 + 0.34, 0.5, 11.2), GRANITE)
        lathe(at.at(side * 1.12, 0, 11.2), [(0.2, 0), (0.12, 0.2), (0.26, 0.42), (0.26, 0.6), (0.12, 0.8), (0, 0.84)], 8, GRANITE_LIGHT)
    crown = [(-0.85, 11.05), (0.85, 11.05), *[(0.85 * cos(pi * i / 8), 11.5 + 0.8 * sin(pi * i / 8)) for i in range(9)]]
    slab(at, crown, 0.5, 0.5, GRANITE)
    panel(at, rectangle(0.95, 0.95, 0, 10.95), GRANITE_DARK, 0.52)
    beam(at, (0, -0.52, 11.75), (0.1, -0.8, 11.35), 0.04, IRON)
    coat_of_arms(at.at(0, -0.42), 0, 9.4, 2.35, RELIEF, STONE)
    sun(at.at(0, -0.2, 12.75))


def slab(at, outline, reach, back, color):
    """A flat shape with thickness, standing free of the wall."""
    front = [(u, -reach, v) for u, v in outline]
    rear = [(u, back, v) for u, v in outline]
    loft(at, [rear, front], color, start_cap=True, end_cap=True)


def sun(at):
    """The face of the sun with its rays."""
    for i in range(12):
        a = pi * (i * 26 - 53) / 180
        tip = (0.72 * cos(a), 0.74 * sin(a))
        side = (0.09 * -sin(a), 0.09 * cos(a))
        ray = [(0.18 * cos(a) - side[0], 0.18 * sin(a) - side[1]), tip, (0.18 * cos(a) + side[0], 0.18 * sin(a) + side[1])]
        at.face([(u, -0.1, v) for u, v in ray], GRANITE_LIGHT)
        at.face([(u, 0.0, v) for u, v in reversed(ray)], GRANITE_LIGHT)
    ellipsoid(at, (0, -0.08, 0), (0.27, 0.16, 0.3), GRANITE_LIGHT, rings=6, sides=10)
    box(at, (-0.18, -0.15, -0.5), (0.18, 0.25, -0.15), GRANITE_LIGHT)


def urn(at):
    lathe(at, [(0.24, 0), (0.24, 0.6), (0.12, 0.75), (0.3, 1.1), (0.26, 1.35), (0.08, 1.45), (0.12, 1.6), (0, 1.8)], 8, GRANITE_LIGHT)


def back(front, width, depth):
    """The rear wall, plain windows in stone frames."""
    rear = front.at(width, depth, 0, 180)
    ashlar(rear, 0, width, 0, EAVES - 0.3)
    for i in range(5):
        u = 2.4 + i * (width - 4.8) / 4
        window(rear, 1.1, 1.8, u, 4.6, panes=(2, 3), frame=WHITE, glass=DARK_GLASS, border=0.16, reach=0.06)
        window(rear, 1, 1.3, u, 1.1, panes=(2, 2), frame=WHITE, glass=DARK_GLASS, border=0.16, reach=0.06)
