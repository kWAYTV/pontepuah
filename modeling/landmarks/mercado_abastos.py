"""Mercado de Abastos: two arcaded wings under long roofs, with a gabled hall between the river and the old town."""
from math import cos, pi, sin

from shapes.facades import DARK_GLASS, ledge
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import arc, edges, rectangle, round_arch
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, OPENING, srgb
from shapes.solids import box, prism
from shapes.stonework import arcade, ashlar, turned_balustrade
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, opening, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, pillars, plan_of, solid

PLAN = [(31.4, -352.3), (51.3, -346.9), (51.1, -345.7), (64.3, -342.1), (64.7, -343.4), (84.8, -337.9), (95.3, -376.5), (75.1, -382), (75.4, -383.2), (62.4, -386.7), (62, -385.5), (41.9, -390.9)]
# From the south-west corner: u along the south front, v towards the river. Heights above the pavement.
WIDTH, DEPTH = 55.3, 40
HALL = (20.7, 34.3)
PROJECTION = 1.25
PORCH = 4
FLOOR, EAVES, PEAK = 4.5, 7.7, 11.3
SLOPE = 0.4
FOOT = -1.6
TEAL = srgb("3f8f93")
TEAL_DARK = srgb("2f6f74")
RENDER = srgb("cfc6ad")
SHADE = srgb("5f5a50")
ROOF_GLASS = srgb("a9bcc2")
PAVING = srgb("9a9182")
PORCH_BAYS = 5
PORCH_FLOOR = 0.03
HALL_ARCH, HALL_PIER = 3.2, 0.55

world = plan_of(PLAN[0], PLAN[5])


def porch_stops(left, right):
    return [left + (right - left) * i / PORCH_BAYS for i in range(PORCH_BAYS + 1)]


def hall_stops():
    """The piers of the hall's three arches, from its middle."""
    bay = HALL_ARCH + HALL_PIER
    return [(i - 1.5) * bay for i in range(4)]


def solids():
    """The shops behind the arches, and the columns."""
    left, right = HALL
    shops = [(0, PORCH), (WIDTH, PORCH), (WIDTH, DEPTH), (right, DEPTH), (right, DEPTH + PROJECTION), (left, DEPTH + PROJECTION), (left, DEPTH), (0, DEPTH)]
    walls = [[(u - 0.35, 0.5 - PROJECTION), (u + 0.35, 0.5 - PROJECTION), (u + 0.35, PORCH), (u - 0.35, PORCH)] for u in HALL]
    middle, half = (left + right) / 2, (right - left) / 2
    ends = [[(a, -PROJECTION), (b, -PROJECTION), (b, 0.8 - PROJECTION), (a, 0.8 - PROJECTION)] for a, b in ((left, middle + hall_stops()[0]), (middle + hall_stops()[-1], left + 2 * half))]
    columns = [(u, 0.3) for start, end in ((0, left), (right, WIDTH)) for u in porch_stops(start, end)]
    return [solid(world, ring) for ring in (shops, *walls, *ends)] + pillars(world, columns, 0.4, 0.4) + pillars(world, [(middle + u, 0.4 - PROJECTION) for u in hall_stops()], 0.35, 0.4)


SITE = Site(x=63, z=-364, references=["9482401NG2998S"], collision=solids())
GROUND = Ground("mercado-abastos", SITE)


def build():
    market = Model()
    south, _ = along(market, SITE.local(*PLAN[0]), SITE.local(*PLAN[5]), street_level())
    river = south.at(WIDTH, DEPTH, 0, 180)
    core(south)
    for left, right in ((0, HALL[0]), (HALL[1], WIDTH)):
        porch(south, left, right)
        river_wing(river, WIDTH - right, WIDTH - left)
    for u, turn in ((0, -90), (WIDTH, 90)):
        side(south.at(u, DEPTH if turn < 0 else 0, 0, turn), turn < 0)
    middle = sum(HALL) / 2
    hall_front(south.at(middle, -PROJECTION), True)
    hall_front(river.at(WIDTH - middle, -PROJECTION), False)
    roofs(south)
    return {"mercado-abastos": market}


def street_level():
    """The pavement in front of the arches."""
    return max(GROUND.at(x, z) for x, z in PLAN[:6]) + 0.05


def walkways():
    """The pavement under the arches; only its east end stands clear of the ground."""
    walkway = Walkway(SITE, world, street_level())
    walkway.floor(*[(u, v, PORCH_FLOOR) for u, v in ((-0.2, -PROJECTION), (WIDTH + 0.2, -PROJECTION), (WIDTH + 0.2, PORCH), (-0.2, PORCH))])
    walkway.rail((WIDTH + 0.2, 1.2, PORCH_FLOOR), (WIDTH + 0.2, PORCH, PORCH_FLOOR))


walkways()


def core(south):
    """Everything behind the porch and the balcony."""
    left, right = HALL
    prism(south, [(0, PORCH), (WIDTH, PORCH), (WIDTH, DEPTH), (0, DEPTH)], FOOT, EAVES, GRANITE, lid=False)
    box(south, (-0.2, -PROJECTION, FOOT), (WIDTH + 0.2, PORCH, PORCH_FLOOR), PAVING)
    shop = south.at(0, PORCH)
    for start in (0, right):
        for i in range(5):
            u = start + (i + 0.5) * left / 5
            panel(shop, rectangle(2.8, 2.9, u, 0), OPENING, 0.03)
            panel(shop, rectangle(2.6, 0.7, u, 2.1), TEAL_DARK, 0.045)
            for x in (-0.65, 0.65):
                panel(shop, rectangle(1.15, 1.9, u + x, 0.1), DARK_GLASS, 0.045)
    for u in HALL:
        prism(south, [(u - 0.35, -PROJECTION + 0.5), (u + 0.35, -PROJECTION + 0.5), (u + 0.35, PORCH + 0.1), (u - 0.35, PORCH + 0.1)], FOOT, EAVES + 0.4, GRANITE, lid=False)


def porch(south, left, right):
    """Five arches on squat columns, and behind the balustrade above them a row of teal windows."""
    bays = PORCH_BAYS
    stops = porch_stops(left, right)
    arcade(south, stops, 0, FLOOR - 0.35, 0.6, 3.45, pier=0.75, color=GRANITE, columns=True)
    box(south, (left, -0.14, FLOOR - 0.35), (right, 0.75, FLOOR), GRANITE_LIGHT, underside=True)
    south.face([(left, 0.6, FLOOR - 0.4), (left, PORCH, FLOOR - 0.4), (right, PORCH, FLOOR - 0.4), (right, 0.6, FLOOR - 0.4)], RENDER)
    south.face([(left, 0.7, FLOOR - 0.05), (right, 0.7, FLOOR - 0.05), (right, PORCH, FLOOR - 0.05), (left, PORCH, FLOOR - 0.05)], PAVING)
    turned_balustrade(south, (left + 0.2, 0.2), (right - 0.2, 0.2), FLOOR, 0.95, 0.5)
    south.face([(left, 0, EAVES - 0.12), (left, 1.9, EAVES - 0.12), (right, 1.9, EAVES - 0.12), (right, 0, EAVES - 0.12)], GRANITE_LIGHT)
    box(south, (left, 0.02, EAVES - 0.12), (right, 0.3, EAVES + 0.1), GRANITE_LIGHT)
    back = south.at(0, 1.9)
    prism(south, [(left, 1.9), (right, 1.9), (right, PORCH), (left, PORCH)], FLOOR - 0.05, EAVES, GRANITE, lid=False)
    for i in range(bays):
        teal_window(back, (stops[i] + stops[i + 1]) / 2, FLOOR + 0.9, 2.9, 1.7, 3)
    for u in stops[1:-1]:
        box(south, (u - 0.16, 0.04, FLOOR + 0.95), (u + 0.16, 0.36, EAVES - 0.1), GRANITE_LIGHT)


def teal_window(wall, u, v, width, height, leaves):
    outline = rectangle(width, height, u, v)
    panel(wall, outline, DARK_GLASS, 0.02)
    for i in range(leaves + 1):
        panel(wall, rectangle(0.11, height, u - width / 2 + 0.055 + (width - 0.11) * i / leaves, v), TEAL, 0.05)
    for z in (v, v + height - 0.11):
        panel(wall, rectangle(width, 0.11, u, z), TEAL, 0.055)
    block(wall, rectangle(width + 0.3, 0.14, u, v - 0.14), GRANITE_LIGHT, 0.12)


def fan_window(wall, u, v, width, height, border=0.26, spokes=4):
    """A round-headed opening filled with teal glazing bars."""
    outline = round_arch(width, height, u, v, sides=10)
    opening(wall, outline, GRANITE_LIGHT, DARK_GLASS, border=border, reach=0.1)
    radius, spring = width / 2, v + height - width / 2
    for (a, b), (c, d) in zip(edges(outline), edges(shrunk(width, height, u, v))):
        wall.face([(x, -0.07, z) for x, z in (a, b, d, c)], TEAL)
    panel(wall, rectangle(width, 0.1, u, spring - 0.05), TEAL, 0.07)
    if spring - v > 0.3:
        for i in range(1, spokes):
            panel(wall, rectangle(0.08, spring - v, u - radius + width * i / spokes, v), TEAL, 0.06)
    for i in range(1, spokes):
        turn = pi * i / spokes
        along_ray, across = (cos(turn), sin(turn)), (-sin(turn) * 0.04, cos(turn) * 0.04)
        ray = [(u + along_ray[0] * r + across[0] * s, spring + along_ray[1] * r + across[1] * s) for r, s in ((0, -1), (radius, -1), (radius, 1), (0, 1))]
        panel(wall, ray, TEAL, 0.065)


def shrunk(width, height, u, v, by=0.11):
    radius = width / 2 - by
    return [(u - radius, v + by), (u + radius, v + by), *arc(radius, 10, 0, pi, u, v + height - width / 2)]


def porthole(wall, u, v, radius=0.62):
    ring = [(u + radius * cos(i * pi / 6), v + radius * sin(i * pi / 6)) for i in range(12)]
    opening(wall, ring, GRANITE_LIGHT, DARK_GLASS, border=0.2, reach=0.1)
    panel(wall, rectangle(0.07, 2 * radius, u, v - radius), TEAL, 0.05)
    panel(wall, rectangle(2 * radius, 0.07, u, v), TEAL, 0.055)


def river_wing(river, left, right):
    """Fan windows with portholes between them, under a rendered band of square windows."""
    ashlar(river, left, right, 0.1, FLOOR - 0.1, course=0.5, block=1.2)
    ledge(river, left, right, FLOOR - 0.1, 0.16, 0.08)
    middle, bay = (left + right) / 2, 5.2
    band = rectangle(right - left - 2.4, 2.5, middle, FLOOR + 0.35)
    block(river, band, RENDER, 0.05)
    for i in range(4):
        fan_window(river, middle + (i - 1.5) * bay, 0.75, 2.5, 2.55)
    for i in range(3):
        porthole(river, middle + (i - 1) * bay, 2.7)
    for i in range(5):
        teal_window(river.at(0, -0.05), middle + (i - 2) * 3.5, FLOOR + 0.8, 2, 1.55, 2)


def side(wall, west):
    """The short sides, along the lanes."""
    length = DEPTH
    ashlar(wall, 0, length, 0.1, FLOOR - 0.1, course=0.5, block=1.2)
    ledge(wall, 0, length, FLOOR - 0.1, 0.16, 0.08)
    porch_at = length - PORCH if west else 0
    box(wall, (porch_at, 0, FLOOR - 0.4), (porch_at + PORCH, 0.4, FLOOR), GRANITE)
    windows = 7
    for i in range(windows):
        u = (0 if west else PORCH) + (length - PORCH) * (i + 0.5) / windows
        fan_window(wall, u, 0.75, 2.5, 2.55)
        teal_window(wall, u, FLOOR + 0.8, 2, 1.55, 2)


def hall_front(wall, to_town):
    """The gabled hall. The town side is open through three arches, the river side is glazed."""
    half = (HALL[1] - HALL[0]) / 2
    spring = PEAK - half * SLOPE
    depth = PROJECTION + 0.4
    if to_town:
        crown, clear, pier = 3.55, HALL_ARCH, HALL_PIER
        width = 3 * (clear + pier)
        ends = half - width / 2
        for left, right in ((-half, -half + ends), (half - ends, half)):
            box(wall, (left, 0, FOOT), (right, 0.8, FLOOR - 0.4), GRANITE)
        stops = hall_stops()
        arcade(wall, stops, 0, FLOOR - 0.4, 0.8, crown, pier=pier, columns=True)
        wall.face([(-half, 0.8, FLOOR - 0.45), (-half, PORCH + depth, FLOOR - 0.45), (half, PORCH + depth, FLOOR - 0.45), (half, 0.8, FLOOR - 0.45)], SHADE)
        inner = wall.at(0, PORCH + PROJECTION - 0.05)
        panel(inner, rectangle(2 * half - 0.8, FLOOR - 0.5, 0, 0), SHADE, 0.02)
        for u in stops[:-1]:
            panel(inner, round_arch(2.6, 3.1, u + (clear + pier) / 2, 0), OPENING, 0.03)
        bottom = FLOOR - 0.4
    else:
        bottom = FOOT
        for u in (-4, 4):
            fan_window(wall, u, 0.75, 2.5, 2.75)
        opening(wall, round_arch(2.9, 3.4, 0, 0, sides=10), GRANITE_LIGHT, DARK_GLASS, border=0.3, reach=0.12)
        for x in (-0.72, 0.72):
            panel(wall, rectangle(1.36, 2.3, x, 0), TEAL, 0.06)
            panel(wall, [(x + 0.32 * cos(i * pi / 4), 1.55 + 0.32 * sin(i * pi / 4)) for i in range(8)], DARK_GLASS, 0.07)
        panel(wall, rectangle(2.9, 0.12, 0, 2.3), TEAL_DARK, 0.07)
        for u in (-0.5, 0.5):
            panel(wall, rectangle(0.09, 1, u, 2.35), TEAL, 0.065)
    gable = [(-half, bottom), (half, bottom), (half, spring), (0, PEAK), (-half, spring)]
    wall.face([(u, 0, v) for u, v in gable], GRANITE)
    for u, turned in ((-half, True), (half, False)):
        flank = [(u, 0, bottom), (u, depth, bottom), (u, depth, spring), (u, 0, spring)]
        wall.face(flank[::-1] if turned else flank, GRANITE)
    ashlar(wall, -half + 0.05, half - 0.05, FLOOR + 0.1, spring, course=0.5, block=1.2)
    ledge(wall, -3.6, 3.6, FLOOR + 0.55, 0.14, 0.12)
    for i, u in enumerate((-3.3, 0, 3.3)):
        width, height = (2.4, 3.8) if i == 1 else (2.2, 1.95)
        fan_window(wall, u, FLOOR + 0.72, width, height, border=0.2)
    lettering(wall, "MERCADO MUNICIPAL", 0, FLOOR + 0.03, 0.4)


def roofs(south):
    """Long hipped roofs around two glazed courts, crossed by the higher roof of the hall."""
    flat = 1.9
    crossing = sum(HALL) / 2
    for left, right in ((0, crossing), (crossing, WIDTH)):
        ring = [(left, 0), (right, 0), (right, DEPTH), (left, DEPTH)]
        pitched_roof(south, ring, EAVES, SLOPE, overhang=0.7, height=flat, row=0.9)
        for i in range(6):
            v = 9 + i * 3.8
            skylight(south.at(10.4 if left == 0 else 44.9, v), 5.2, EAVES + flat)
    half = (HALL[1] - HALL[0]) / 2
    ring = [(HALL[0], -PROJECTION), (HALL[1], -PROJECTION), (HALL[1], DEPTH + PROJECTION), (HALL[0], DEPTH + PROJECTION)]
    pitched_roof(south, ring, PEAK - half * SLOPE, SLOPE, overhang=0.45, gables=(0, 2), row=0.9)
    for v, turn in ((-PROJECTION, 0), (DEPTH + PROJECTION, 180)):
        verge = south.at(crossing, v, 0, turn)
        for side_of in (-1, 1):
            low, high = PEAK - half * SLOPE - 0.18, PEAK
            strip = [(side_of * (half + 0.45), low - 0.2), (0, high - 0.2), (0, high + 0.05), (side_of * (half + 0.45), low + 0.05)]
            block(verge, strip if side_of < 0 else strip[::-1], GRANITE_LIGHT, 0.3)


def skylight(at, half, z):
    """A ridge of glass over the stalls."""
    for side_of in (-1, 1):
        slope = [(-half, side_of * 1.4, z), (half, side_of * 1.4, z), (half, 0, z + 0.7), (-half, 0, z + 0.7)]
        at.face(slope if side_of < 0 else slope[::-1], ROOF_GLASS)
    for u, turned in ((-half, True), (half, False)):
        end = [(u, -1.4, z), (u, 1.4, z), (u, 0, z + 0.7)]
        at.face(end[::-1] if turned else end, GRANITE_LIGHT)
