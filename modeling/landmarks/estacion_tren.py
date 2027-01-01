"""The train station: two arcades under a terrace, hipped ends, and a gabled hall with a half-round window and a clock."""
from math import cos, pi, sin

from landmarks.estacion_tren_surroundings import CANOPIES, CENTRE, NEAR_CANOPY, PLATFORM, SHEDS, platforms, sheds, shopping_centre
from shapes.facades import ledge, quoins, sash_window
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import arc, circle, rectangle, round_arch
from shapes.palette import GRANITE_LIGHT, IRON, WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, opening, panel
from sites.site import Site
from sites.walkway import Walkway, plan_of, solid

NORTH, SOUTH = (697.3, 994.9), (689.2, 1066.4)
LENGTH, DEPTH = 72, 13.3
HALL = (30.7, 41.5)
ENDS = ((0, 6), (66.3, LENGTH))
ARCADES = ((6, 30.7), (41.5, 66.3))
SETBACK = 3.2
FOOT, TERRACE, EAVES, END_EAVES, HALL_EAVES, PEAK = -3, 4.9, 8.1, 8.7, 8.8, 11.5
STONE = srgb("b5a68a")
PLASTER = srgb("e6d6ae")
GLASS = srgb("36494b")
SHUTTER = srgb("e4ddca")
RAIL = srgb("2d2a27")

world = plan_of(NORTH, SOUTH)
MAIN = [(0, 0), (LENGTH, 0), (LENGTH, DEPTH), (0, DEPTH)]
SITE = Site(x=688, z=1033, references=["0169001NG3906N"], collision=[solid(world, ring) for ring in (MAIN, CENTRE, *CANOPIES, *SHEDS)])
LEVEL = 0.05
Walkway(SITE, world, LEVEL).floor(*((u, v, PLATFORM) for u, v in NEAR_CANOPY))


def build():
    model = Model()
    front, _ = along(model, SITE.local(*NORTH), SITE.local(*SOUTH), LEVEL)
    masses(front)
    for start, end in ARCADES:
        arcade(front.at(start), end - start)
    for start, end in ENDS:
        end_block(front.at(start), end - start)
    hall(front.at(sum(HALL) / 2, -0.3))
    flank(front.at(LENGTH, 0, 0, 90))
    platform_side(front.at(LENGTH, DEPTH, 0, 180))
    shopping_centre(front)
    platforms(front)
    sheds(front)
    return {"estacion-tren": model}


def masses(front):
    for start, end in ARCADES:
        box(front, (start, 0, FOOT), (end, SETBACK, TERRACE), STONE)
    prism(front, [(1, SETBACK), (LENGTH - 1, SETBACK), (LENGTH - 1, DEPTH), (1, DEPTH)], FOOT, EAVES, PLASTER, lid=False)
    pitched_roof(front, [(1, SETBACK), (LENGTH - 1, SETBACK), (LENGTH - 1, DEPTH), (1, DEPTH)], EAVES, 0.36, overhang=0.5, row=1.4)
    for start, end in ENDS:
        ring = [(start, 0), (end, 0), (end, DEPTH), (start, DEPTH)]
        prism(front, ring, FOOT, END_EAVES, PLASTER, lid=False)
        pitched_roof(front, ring, END_EAVES, 0.36, overhang=0.6, row=1.2)
    for u in (62, 13):
        box(front, (u - 0.5, 7, 9), (u + 0.5, 8, 11.6), STONE)


def arcade(wall, length):
    """Eight arches with cut-stone rings, and a terrace with dark railings in front of the upper windows."""
    bays = 8
    pitch = length / bays
    for i in range(bays):
        u = pitch * (i + 0.5)
        opening(wall, round_arch(2.25, 3.55, u, 0.1, 10), GRANITE_LIGHT, GLASS, border=0.42, reach=0.08)
        for x in (-0.55, 0.55):
            panel(wall, rectangle(0.06, 3.1, u + x, 0.1), IRON, 0.06)
        panel(wall, rectangle(2.2, 0.08, u, 2.45), IRON, 0.065)
        upper = wall.at(0, SETBACK)
        sash_window(upper, rectangle(1.25, 1.75, u, TERRACE + 0.75), (2, 1), WHITE, SHUTTER if i % 3 else GLASS, border=0.22, stone=STONE)
    for z in (0.9, 1.7, 2.5):
        for i in range(bays + 1):
            panel(wall, rectangle(pitch - 3.05, 0.05, min(max(pitch * i, 0.1), length - 0.1), z), srgb("8f8169"), 0.02)
    ledge(wall, 0, length, TERRACE - 0.3, 0.35, 0.4)
    box(wall, (0, -0.35, TERRACE + 0.05), (length, -0.27, TERRACE + 0.18), RAIL)
    box(wall, (0, -0.37, TERRACE + 1.3), (length, -0.25, TERRACE + 1.4), RAIL, underside=True)
    for inside in (False, True):
        board = [(0, -0.31, TERRACE + 0.3), (length, -0.31, TERRACE + 0.3), (length, -0.31, TERRACE + 1.1), (0, -0.31, TERRACE + 1.1)]
        wall.face(board[::-1] if inside else board, RAIL)
    for i in range(13):
        u = length * i / 12
        box(wall, (u - 0.06, -0.37, TERRACE), (u + 0.06, -0.25, TERRACE + 1.35), RAIL)


def end_block(wall, length):
    panel(wall, rectangle(length, TERRACE - FOOT, length / 2, FOOT), STONE, 0.02)
    ledge(wall, 0, length, TERRACE - 0.15, 0.3, 0.25)
    ledge(wall, 0, length, END_EAVES - 0.35, 0.3, 0.2, STONE)
    for u, towards in ((0, 1), (length, -1)):
        quoins(wall, u, TERRACE + 0.15, END_EAVES - 0.35, STONE, towards, course=0.5, long=1.15, short=0.9, reach=0.05)
    sash_window(wall, rectangle(1.2, 1.5, length / 2, 6.3), (2, 1), WHITE, SHUTTER, border=0.25, stone=STONE)
    opening(wall, rectangle(1.6, 2.5, length / 2, 0.1), GRANITE_LIGHT, GLASS, border=0.25, reach=0.1)
    box(wall, (length / 2 - 1.3, -0.5, 2.9), (length / 2 + 1.3, 0, 3.1), GRANITE_LIGHT, underside=True)


def hall(wall):
    half = (HALL[1] - HALL[0]) / 2
    depth = DEPTH + 0.3
    gable = [(-half, FOOT), (half, FOOT), (half, HALL_EAVES), (0, PEAK), (-half, HALL_EAVES)]
    wall.face([(u, 0, v) for u, v in gable], PLASTER)
    wall.face([(u, depth, v) for u, v in reversed(gable)], PLASTER)
    for side in (-1, 1):
        edge = [(side * half, 0, FOOT), (side * half, depth, FOOT), (side * half, depth, HALL_EAVES), (side * half, 0, HALL_EAVES)]
        wall.face(edge if side > 0 else edge[::-1], PLASTER)
    ridge = wall.at(0, 0.05, 0, 90)
    pitched_roof(ridge, [(0, -half), (depth + 0.1, -half), (depth + 0.1, half), (0, half)], HALL_EAVES + 0.12, (PEAK - HALL_EAVES) / half, overhang=0.5, gables=(1, 3), row=1.2, wall=STONE)
    panel(wall, rectangle(half * 2, TERRACE - FOOT, 0, FOOT), STONE, 0.02)
    for side in (-1, 1):
        rake = [(side * (half + 0.45), HALL_EAVES - 0.25), (0, PEAK - 0.05), (0, PEAK - 0.5), (side * (half + 0.45), HALL_EAVES - 0.7)]
        block(wall, rake[::-1] if side > 0 else rake, STONE, 0.42)
        quoins(wall, side * half, TERRACE + 0.2, HALL_EAVES - 0.4, STONE, -side, course=0.5, long=1.4, short=1.15, reach=0.08)
        box(wall, (side * (half - 0.6) - 0.7, -0.2, HALL_EAVES - 0.6), (side * (half - 0.6) + 0.7, 0, HALL_EAVES - 0.35), GRANITE_LIGHT, underside=True)
    lunette(wall)
    clock(wall)
    ledge(wall, -half, half, TERRACE - 0.15, 0.3, 0.3)
    block(wall, rectangle(8, 0.65, 0, 3.75), srgb("cfc2a5"), 0.12)
    lettering(wall.at(0, -0.12), "VIALIA ESTACION DE PONTEVEDRA", 0, 3.9, 0.34, IRON)
    for u in (-2.9, 0, 2.9):
        opening(wall, rectangle(1.9, 2.7, u, 0.1), GRANITE_LIGHT, GLASS, border=0.3, reach=0.12)
        for x in (-0.45, 0, 0.45):
            panel(wall, rectangle(0.06, 2.7, u + x, 0.1), IRON, 0.06)


def lunette(wall):
    """The half-round window of the hall, in a broad ring of stone."""
    low, radius = TERRACE + 0.2, 3.1
    block(wall, arc(radius + 0.5, 20, 0, pi, 0, low), STONE, 0.1)
    face = wall.at(0, -0.1)
    panel(face, arc(radius, 20, 0, pi, 0, low), GLASS, 0.02)
    for u in (-1, 1):
        panel(face, rectangle(0.1, (radius**2 - 1) ** 0.5, u, low), IRON, 0.035)
    for angle in (pi / 4, 3 * pi / 4):
        beam(face, (1.3 * cos(angle), -0.03, low + 1.3 * sin(angle)), (radius * cos(angle), -0.03, low + radius * sin(angle)), 0.07, IRON, sides=3, caps=False)


def clock(wall):
    middle = 9.75
    block(wall, circle(0.68, 20, 0, middle), STONE, 0.14)
    panel(wall, circle(0.56, 20, 0, middle), WHITE, 0.16)
    for hour in range(12):
        angle = hour * pi / 6
        panel(wall, circle(0.035, 4, 0.47 * sin(angle), middle + 0.47 * cos(angle)), IRON, 0.17)
    for angle, length in ((pi / 2.2, 0.28), (pi / 3, 0.42)):
        x, y = sin(angle), cos(angle)
        panel(wall, [(-0.025 * y, middle + 0.025 * x), (0.025 * y, middle - 0.025 * x), (length * x + 0.025 * y, middle + length * y - 0.025 * x), (length * x - 0.025 * y, middle + length * y + 0.025 * x)], IRON, 0.18)


def flank(wall):
    panel(wall, rectangle(DEPTH, TERRACE - FOOT, DEPTH / 2, FOOT), STONE, 0.02)
    ledge(wall, 0, DEPTH, TERRACE - 0.15, 0.3, 0.25)
    for u in (2.6, 6.6, 10.6):
        sash_window(wall, rectangle(1.2, 1.5, u, 6.3), (2, 1), WHITE, SHUTTER, border=0.25, stone=STONE)
        sash_window(wall, rectangle(1.2, 1.8, u, 1.2), (2, 1), WHITE, GLASS, border=0.25)


def platform_side(wall):
    panel(wall, rectangle(LENGTH, TERRACE - FOOT, LENGTH / 2, FOOT), STONE, 0.02)
    for i in range(20):
        u = LENGTH * (i + 0.5) / 20
        sash_window(wall, rectangle(1.4, 2.6, u, 0.3), (2, 2), IRON, GLASS, border=0.2)
        sash_window(wall, rectangle(1.2, 1.5, u, 5.7), (2, 1), WHITE, SHUTTER, border=0.2, stone=STONE)
