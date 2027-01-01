"""Casa do Barón, the pazo of the Counts of Maceda, now the Parador: the house with its loggia over the entrance court, the crenellated tower and the upper terrace."""
from math import cos, pi, sin

from shapes.facades import coat_of_arms, column, guard_rail, ledge
from shapes.masonry import cornice
from shapes.model import Model
from shapes.outlines import edges, rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, IRON, OPENING, PLASTER, WHITE, WOOD, srgb
from shapes.ranges import spread, tiled_range, window_grid
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import ashlar, chimney, turned_balustrade
from shapes.tiled_roofs import TILES, pitched_roof
from shapes.walls import along, panel, wall_frames
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, plan_of, solid

# u runs along the front from west to east as seen from the entrance court, v into the house.
world = plan_of((-143.4, -358.1), (-126.1, -359.8))

HOUSE = [(0, 0), (17.4, 0), (17.4, 36.9), (-4.6, 36.9), (-4.6, 11.7), (0, 11.7)]
TOWER = [(-8.6, 4.6), (0, 4.6), (0, 11.7), (-8.6, 11.7)]
LINK = [(-18.8, 5.9), (-12.2, 4.6), (-8.6, 4.6), (-8.6, 11.7), (-17.3, 11.7)]
WEST_WING = [(-25.3, -22.8), (-18, -24.4), (-12.2, 4.6), (-18.8, 5.9)]
SOUTH_WING = [(-20.3, -24.8), (-7.9, -28.7), (-3.6, -19.7), (-17, -15.7)]
TERRACE = [(-12.2, 4.6), (-16.3, -15.9), (-3.6, -19.7), (-2.4, -17.6), (10.2, -20.1), (11.2, -15.1), (0, -12.9), (1, 0), (0, 4.6)]
GARAGE = [(10.2, -20.1), (14.9, -21), (15.4, -15.8), (11.2, -15.1)]
GATE_START, GATE_END = (17.4, -0.2), (15.5, -15.7)
GATE_LENGTH = 15.6
GATE_WALL = 0.9
GATE_MIDDLE, GATE_HALF = 8.3, 1.75
COURT = [(1, 0), (0, -12.9), (11.2, -15.1), (15.4, -15.8), (17.4, 0)]
CAFE = (17.4, 22.2, 3, 31)
CAFE_STEPS = (13, 17)
SERVICE = [(-15.3, 27.5), (-4.6, 25.8), (-4.6, 36.9), (-12.6, 36.2)]


def gate_stretch(start, end, depth):
    """Part of the gate wall, in metres from the house."""
    (u0, v0), (u1, v1) = GATE_START, GATE_END
    du, dv = (u1 - u0) / GATE_LENGTH, (v1 - v0) / GATE_LENGTH
    corners = ((start, 0), (end, 0), (end, depth), (start, depth))
    return [(u0 + du * a + dv * b, v0 + dv * a - du * b) for a, b in corners]


SITE = Site(
    x=-124,
    z=-351,
    references=["9282201NG2998S"],
    collision=[
        solid(world, ring)
        for ring in (
            HOUSE, TOWER, LINK, WEST_WING, SOUTH_WING, TERRACE, GARAGE, SERVICE,
            gate_stretch(0, GATE_MIDDLE - GATE_HALF, GATE_WALL),
            gate_stretch(GATE_MIDDLE + GATE_HALF, GATE_LENGTH, GATE_WALL),
        )
    ],
)
GROUND = Ground("parador", SITE)

# Heights are metres above the sea.
FOOT = 3
COURT_LEVEL = 7.35
TERRACE_LEVEL = 14.55
BAND = 14.9
UPPER_FLOOR = 15.3
EAVES = 18.8
WING_EAVES = 23.5
CAFE_LEVEL = 7.1
CAFE_DROP, CAFE_TREADS, CAFE_TREAD = 1.2, 7, 0.36
LOGGIA = (4.1, 13)
LOGGIA_DEPTH = 1.9
GLASS = srgb("9aa7ad")
NIGHT = srgb("3a444c")
RENDER = srgb("b7a98f")
CEDAR = srgb("3f5a3a")
HEDGE = srgb("4d7038")
CANOPY = srgb("7f9c86")


def walkways():
    """The entrance court, the way through the gate, and the café along the garden front."""
    walkway = Walkway(SITE, world, -GROUND.foot)
    walkway.floor(*[(u, v, COURT_LEVEL) for u, v in COURT])
    walkway.floor(*[(u, v, COURT_LEVEL) for u, v in gate_stretch(GATE_MIDDLE - GATE_HALF, GATE_MIDDLE + GATE_HALF, 1.4)])
    left, right, near, far = CAFE
    first, last = CAFE_STEPS
    reach, bottom = CAFE_TREADS * CAFE_TREAD, CAFE_LEVEL - CAFE_DROP
    walkway.floor(*[(u, v, CAFE_LEVEL) for u, v in ((left, near), (right, near), (right, far), (left, far))])
    walkway.floor((right, first, CAFE_LEVEL), (right + reach, first, bottom), (right + reach, last, bottom), (right, last, CAFE_LEVEL))
    walkway.rail((right, near, CAFE_LEVEL), (right, first, CAFE_LEVEL), (right + reach, first, bottom))
    walkway.rail((right + reach, last, bottom), (right, last, CAFE_LEVEL), (right, far, CAFE_LEVEL), (left, far, CAFE_LEVEL))


walkways()


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*world(0, 0)), SITE.local(*world(10, 0)), -GROUND.foot)
    house(plan)
    front(plan)
    garden_front(plan)
    tower(plan)
    wings(plan)
    terrace(plan)
    gate(along(plan, GATE_END, GATE_START)[0])
    cafe(plan)
    cedar(plan.at(-8.5, -4, TERRACE_LEVEL))
    return {"parador": model}


def house(plan):
    """Two tall storeys under a tiled band, and a lower one set back above it."""
    prism(plan, HOUSE, FOOT, BAND, GRANITE, lid=False)
    prism(plan, SERVICE, FOOT, 14, GRANITE)
    band(plan, (17.4, 0), (17.4, 36.9))
    band(plan, (17.4, 36.9), (-4.6, 36.9))
    band(plan, (0, 0), (LOGGIA[0] - 0.3, 0))
    band(plan, (LOGGIA[1] + 0.3, 0), (17.4, 0))
    main = [(0.2, 0.5), (16.9, 0.5), (16.9, 13.5), (0.2, 13.5)]
    pitched_roof(plan, main, EAVES, 0.42, overhang=0.6, row=1.5, wall=GRANITE)
    for start, end in edges(main)[1:]:
        wall, length = along(plan, start, end)
        wall.face([(0, 0, BAND), (length, 0, BAND), (length, 0, EAVES), (0, 0, EAVES)], GRANITE)
    tiled_range(plan, [(7.5, 10), (17.3, 10), (17.3, 36.5), (7.5, 36.5)], BAND, EAVES - 0.05, overhang=0.6)
    tiled_range(plan, [(-4.2, 25.5), (10, 25.5), (10, 36.4), (-4.2, 36.4)], BAND, EAVES - 0.1, overhang=0.6)
    tiled_range(plan, [(-4.2, 11.7), (2, 11.7), (2, 26), (-4.2, 26)], 11, EAVES - 0.4, 0.3)
    chimney(plan, 9.5, 4.6, 19, 22.2, 1.1, 0.8)
    wall, length = along(plan, (17.4, 36.9), (-4.6, 36.9))
    window_grid(wall, spread(length, 6), (8.2, 11.6), 1.1, 1.9, glass=GLASS)
    window_grid(wall.at(0, 0.45), spread(length, 6), (16,), 1.1, 1.7, glass=GLASS)


def band(plan, start, end):
    """The cornice between the storeys, with its own strip of tiles."""
    wall, length = along(plan, start, end)
    box(wall, (0, -0.35, BAND - 0.45), (length, 0, BAND - 0.12), GRANITE_LIGHT, underside=True)
    edge, back = -0.75, 0.6
    wall.face([(0, edge, BAND), (length, edge, BAND), (length, back, UPPER_FLOOR + 0.25), (0, back, UPPER_FLOOR + 0.25)], TILES)
    wall.face([(0, edge, BAND - 0.12), (length, edge, BAND - 0.12), (length, edge, BAND), (0, edge, BAND)], TILES)
    wall.face([(0, 0, BAND - 0.12), (length, 0, BAND - 0.12), (length, edge, BAND - 0.12), (0, edge, BAND - 0.12)], GRANITE_LIGHT)
    for u, turn in ((0, 1), (length, -1)):
        side = [(u, back, BAND - 0.12), (u, edge, BAND - 0.12), (u, edge, BAND), (u, back, UPPER_FLOOR + 0.25)]
        wall.face(side[::turn], TILES)


def front(plan):
    """The side on the entrance court, with the open loggia on top."""
    wall, length = along(plan, (0, 0), (17.4, 0))
    ashlar(wall, 0, length, COURT_LEVEL + 0.4, BAND - 0.5, course=0.75, block=1.7)
    window_grid(wall, (1.8, 4.5, 11.4, 15), (COURT_LEVEL + 3.7,), 1.3, 2.75, (4, 6), glass=GLASS, border=0.08)
    window_grid(wall, (1.9, 11.5), (COURT_LEVEL + 0.95,), 2.4, 1.9, (6, 4), glass=GLASS, border=0.24)
    for u in (1.9, 11.5):
        box(wall, (u - 1.5, -0.55, COURT_LEVEL + 0.42), (u + 1.5, 0, COURT_LEVEL + 0.6), GRANITE_LIGHT, underside=True)
        for x in (-1.3, 1.3):
            box(wall, (u + x - 0.15, -0.5, FOOT), (u + x + 0.15, 0, COURT_LEVEL + 0.42), GRANITE_LIGHT)
    door = 6.9
    panel(wall, rectangle(2.3, 3.1, door, COURT_LEVEL), GRANITE_LIGHT, 0.05)
    panel(wall, rectangle(1.8, 2.85, door, COURT_LEVEL), OPENING, 0.065)
    roof = [(door - 2, -1.7, COURT_LEVEL + 3.2), (door + 2, -1.7, COURT_LEVEL + 3.2), (door + 2, 0, COURT_LEVEL + 3.5), (door - 2, 0, COURT_LEVEL + 3.5)]
    wall.face(roof, CANOPY)
    wall.face(list(reversed(roof)), CANOPY)
    for x in (-1.9, 1.9):
        beam(wall, (door + x, -1.65, COURT_LEVEL + 3.22), (door + x * 0.6, 0, COURT_LEVEL + 4.3), 0.04, IRON, sides=3, caps=False)
        box(wall, (door + x * 0.75 - 0.13, -0.45, COURT_LEVEL + 2.1), (door + x * 0.75 + 0.13, -0.15, COURT_LEVEL + 2.6), IRON, underside=True)
    coat_of_arms(wall, door, COURT_LEVEL + 5.2, 1.5)
    panel(wall, rectangle(0.16, 0.95, 9.1, COURT_LEVEL + 5), OPENING, 0.02)
    loggia(plan.at(0, 0.5))
    dormer(plan.at(8.6, 2.6))


def loggia(face):
    """Six columns before a white back wall."""
    left, right = LOGGIA
    lintel = EAVES - 0.75
    for start, end, low, high in ((0.2, left, BAND, EAVES), (right, 16.9, BAND, EAVES), (left, right, lintel, EAVES)):
        face.face([(start, 0, low), (end, 0, low), (end, 0, high), (start, 0, high)], GRANITE)
    back = LOGGIA_DEPTH
    face.face([(left, back, UPPER_FLOOR), (right, back, UPPER_FLOOR), (right, back, lintel), (left, back, lintel)], PLASTER)
    face.face([(left, 0, UPPER_FLOOR), (left, back, UPPER_FLOOR), (left, back, lintel), (left, 0, lintel)], PLASTER)
    face.face([(right, back, UPPER_FLOOR), (right, 0, UPPER_FLOOR), (right, 0, lintel), (right, back, lintel)], PLASTER)
    face.face([(left, back, lintel), (right, back, lintel), (right, 0, lintel), (left, 0, lintel)], GRANITE_LIGHT)
    box(face, (left - 0.3, -1.3, UPPER_FLOOR - 0.35), (right + 0.3, back, UPPER_FLOOR), GRANITE_LIGHT, underside=True)
    count = 6
    stops = [left + 0.35 + (right - left - 0.7) * i / (count - 1) for i in range(count)]
    for u in stops:
        column(face, u, 0.05, UPPER_FLOOR, lintel - UPPER_FLOOR, 0.17, sides=8)
    for a, b in zip(stops, stops[1:]):
        guard_rail(face, a + 0.2, b - 0.2, -0.05, UPPER_FLOOR, 0.6, 0.24)
    deep = face.at(0, back)
    middles = [(a + b) / 2 for a, b in zip(stops, stops[1:])]
    window_grid(deep, middles[1:4], (UPPER_FLOOR + 1.1,), 0.75, 0.85, (2, 2), glass=NIGHT)
    window_grid(deep, (middles[0], middles[4]), (UPPER_FLOOR,), 1.15, 2.2, (2, 4), glass=NIGHT)
    window_grid(face, (2, 14.9), (UPPER_FLOOR + 0.8,), 1.6, 1.85, (4, 3), glass=GLASS)


def dormer(at):
    """A small room on the roof under a pediment. The frame stands on the middle of its front."""
    half, low, top = 2, 19.2, 21
    box(at, (-half, 0, low), (half, 3.6, top), GRANITE)
    pitched_roof(at, [(-half, 0), (half, 0), (half, 4.6), (-half, 4.6)], top, 0.38, overhang=0.3, gables=(0,), row=1.2, wall=GRANITE)
    box(at, (-half - 0.2, -0.22, top - 0.18), (half + 0.2, 0, top), GRANITE_LIGHT, underside=True)
    for side in (-1, 1):
        ends = [(side * (half + 0.25), top + 0.02), (0, top + 0.42 * half + 0.06), (0, top + 0.42 * half + 0.24), (side * (half + 0.25), top + 0.2)]
        panel(at, ends if side < 0 else ends[::-1], GRANITE_LIGHT, 0.2)
    window_grid(at, (-0.95, 0.95), (low + 0.75,), 1.25, 0.85, (3, 2), glass=NIGHT, border=0.08)


def garden_front(plan):
    wall, length = along(plan, (17.4, 0), (17.4, 36.9))
    ashlar(wall, 0, length, CAFE_LEVEL + 0.5, BAND - 0.5, course=0.8, block=2.2)
    window_grid(wall, (3.3, 7.6, 11.6, 27.5, 31, 34.5), (COURT_LEVEL + 3.6,), 1.3, 2.8, (4, 6), glass=GLASS, border=0.08)
    panel(wall, rectangle(0.16, 0.95, 15.4, COURT_LEVEL + 5), OPENING, 0.02)
    window_grid(wall, (18.6, 22.4), (COURT_LEVEL + 3.6,), 1.3, 2.9, (4, 6), glass=GLASS, border=0.08)
    box(wall, (17.2, -1, COURT_LEVEL + 3.35), (23.8, 0, COURT_LEVEL + 3.55), GRANITE_LIGHT, underside=True)
    guard_rail(wall, 17.3, 23.7, -0.95, COURT_LEVEL + 3.55, 1, 0.24)
    for u, turn in ((17.3, -90), (23.7, 90)):
        guard_rail(wall.at(u, 0 if turn < 0 else -0.95, 0, turn), 0, 0.95, 0, COURT_LEVEL + 3.55, 1, 0.24)
    for u in (5.4, 20.5):
        panel(wall, rectangle(1.9, 2.75, u, CAFE_LEVEL), GRANITE_LIGHT, 0.05)
        panel(wall, rectangle(1.5, 2.55, u, CAFE_LEVEL), WOOD, 0.065)
    window_grid(wall, (10, 15, 26), (CAFE_LEVEL + 0.8,), 2, 1.8, (5, 4), glass=GLASS, border=0.2)
    upper = wall.at(0, 0.5)
    window_grid(upper, (2.6, 5.9, 8.9), (UPPER_FLOOR + 0.75,), 1.35, 1.75, (4, 3), glass=GLASS)
    window_grid(wall.at(0, 0.1), (13, 17, 21, 25, 29, 33.5), (UPPER_FLOOR + 0.75,), 1.35, 1.75, (4, 3), glass=GLASS)
    for u in (7, 23):
        dormer(wall.at(u, 2.6))


def tower(plan):
    top = 26.6
    prism(plan, TOWER, FOOT, top, GRANITE)
    cornice(plan, TOWER, 23.6, 0.3, 0.28)
    cornice(plan, TOWER, 25.5, 0.25, 0.25)
    for wall, length in wall_frames(plan, TOWER):
        panel(wall, rectangle(0.6, 0.7, length * 0.6, 24.4), OPENING, 0.02)
        for i in range(5):
            u = 0.3 + (length - 0.6) * i / 5
            merlon(wall.at(u, 0.3, top))


def merlon(at):
    half = 0.26
    box(at, (-half, -half, 0), (half, half, 0.6), GRANITE_LIGHT)
    corners = [(-half, -half), (half, -half), (half, half), (-half, half)]
    for a, b in edges(corners):
        at.face([(*a, 0.6), (*b, 0.6), (0, 0, 1.05)], GRANITE_LIGHT)


def wings(plan):
    """The hotel rooms around the upper terrace."""
    tiled_range(plan, WEST_WING, FOOT, WING_EAVES, 0.38, RENDER)
    tiled_range(plan, SOUTH_WING, FOOT, WING_EAVES - 0.05, 0.38, RENDER)
    tiled_range(plan, LINK, FOOT, WING_EAVES + 0.05, 0.38, RENDER)
    floors = (TERRACE_LEVEL + 0.9, TERRACE_LEVEL + 4.1, TERRACE_LEVEL + 7)
    court = along(plan, (-16.3, -15.9), (-12.2, 4.6))
    window_grid(court[0], spread(court[1], 6), floors, 1.6, 1.35, (4, 3), glass=GLASS)
    ledge(court[0], 0, court[1], TERRACE_LEVEL + 3.2, 0.2, 0.1)
    link = along(plan, (-12.2, 4.6), (-8.6, 4.6))
    window_grid(link[0], (1, 2.8), floors[1:], 0.9, 1.35, (2, 3), glass=GLASS)
    panel(link[0], rectangle(3, 2.7, 1.8, TERRACE_LEVEL), OPENING, 0.03)
    for u in (0.35, 3.25):
        column(link[0], u, -0.25, TERRACE_LEVEL, 2.8, 0.15, sides=7)
    south = along(plan, SOUTH_WING[2], SOUTH_WING[3])
    window_grid(south[0], spread(south[1], 4), floors, 1.6, 1.35, (4, 3), glass=GLASS)
    east = along(plan, SOUTH_WING[1], SOUTH_WING[2])
    window_grid(east[0], spread(east[1], 3), floors[1:], 1.1, 1.35, (3, 3), glass=GLASS)
    street = along(plan, WEST_WING[3], WEST_WING[0])
    window_grid(street[0], spread(street[1], 9), (17, 20.6), 1.1, 1.5, (3, 3), glass=GLASS)
    back = along(plan, LINK[3], LINK[4])
    window_grid(back[0], spread(back[1], 3), (15.5, 18.6, 21.4), 1.1, 1.35, (3, 3), glass=GLASS)


def terrace(plan):
    """The garden terrace of the hotel, held up over the entrance court."""
    prism(plan, list(reversed(TERRACE)), FOOT, TERRACE_LEVEL, GRANITE)
    prism(plan, GARAGE, FOOT, 11.2, GRANITE)
    parapet = [(1, 0), (0, -12.9), (11.2, -15.1), (10.2, -20.1)]
    for start, end in zip(parapet, parapet[1:]):
        wall, length = along(plan, end, start)
        ledge(wall, 0, length, TERRACE_LEVEL - 0.3, 0.3, 0.2)
        ashlar(wall, 0, length, COURT_LEVEL + 0.3, TERRACE_LEVEL - 0.4, course=0.75, block=1.7)
        turned_balustrade(plan, end, start, TERRACE_LEVEL, 1, 0.6)
        lathe(plan.at(*start), [(0.32, TERRACE_LEVEL), (0.32, TERRACE_LEVEL + 1.1), (0, TERRACE_LEVEL + 1.4)], 6, GRANITE_LIGHT)
    wall, length = along(plan, (0, -12.9), (1, 0))
    window_grid(wall, (3, 8), (COURT_LEVEL + 1.2, COURT_LEVEL + 4.3), 1, 1, (3, 3), glass=NIGHT)
    wall, length = along(plan, (11.2, -15.1), (0, -12.9))
    window_grid(wall, (2.4, 6, 9.2), (COURT_LEVEL + 1.3, COURT_LEVEL + 4.4), 1.7, 1, (5, 3), glass=NIGHT)
    street, length = along(plan, GARAGE[1], GARAGE[2])
    panel(street, rectangle(3.6, 2.5, length / 2, COURT_LEVEL - 0.2), WOOD, 0.03)
    turned_balustrade(plan, GARAGE[1], GARAGE[2], 11.2, 1, 0.6)


def gate(wall):
    """The street wall of the court. Seen from the street it starts at the garage and ends at the house."""
    middle = GATE_LENGTH - GATE_MIDDLE
    left, right = middle - 4.2, middle + 4.2
    top, crown, low = COURT_LEVEL + 3.9, COURT_LEVEL + 5.2, COURT_LEVEL + 3
    box(wall, (0, 0, FOOT), (left, GATE_WALL, low), GRANITE)
    box(wall, (right, 0, FOOT), (GATE_LENGTH, GATE_WALL, low), GRANITE)
    box(wall, (left, -0.1, FOOT), (middle - GATE_HALF, GATE_WALL + 0.1, crown), GRANITE)
    box(wall, (middle + GATE_HALF, -0.1, FOOT), (right, GATE_WALL + 0.1, crown), GRANITE)
    box(wall, (middle - GATE_HALF, -0.1, top), (middle + GATE_HALF, GATE_WALL + 0.1, crown), GRANITE, underside=True)
    box(wall, (left - 0.25, -0.4, crown), (right + 0.25, GATE_WALL + 0.4, crown + 0.35), GRANITE_LIGHT, underside=True)
    for u in (left + 0.55, middle - GATE_HALF - 0.75, middle + GATE_HALF + 0.75, right - 0.55):
        box(wall, (u - 0.45, -0.32, FOOT), (u + 0.45, -0.1, COURT_LEVEL + 0.5), GRANITE_LIGHT)
        box(wall, (u - 0.35, -0.24, COURT_LEVEL + 0.5), (u + 0.35, -0.1, crown), GRANITE_LIGHT)
        base = crown + 0.35
        lathe(wall.at(u, GATE_WALL / 2), [(0.4, base), (0.28, base + 0.35), (0.42, base + 0.5), (0.2, base + 0.75), (0.32, base + 1.05), (0.2, base + 1.3), (0, base + 1.35)], 8, GRANITE_LIGHT)
    for side in (-1, 1):
        u = middle + side * (GATE_HALF + 0.2)
        panel(wall, rectangle(0.28, top - COURT_LEVEL, u, COURT_LEVEL), GRANITE_LIGHT, 0.13)
        lamp = middle + side * 3.1
        beam(wall, (lamp, -0.1, COURT_LEVEL + 4.2), (lamp, -0.65, COURT_LEVEL + 4.1), 0.05, IRON, sides=4)
        lathe(wall.at(lamp, -0.65, COURT_LEVEL + 3.4), [(0, 0), (0.12, 0.05), (0.2, 0.5), (0.06, 0.7), (0, 0.8)], 6, IRON)
    panel(wall, [(right - 2.5, COURT_LEVEL + 2.2), (right - 1, COURT_LEVEL + 2.2), (right - 1.1, COURT_LEVEL + 2.7), (right - 0.95, COURT_LEVEL + 3.2), (right - 2.55, COURT_LEVEL + 3.2), (right - 2.4, COURT_LEVEL + 2.7)], srgb("33383a"), 0.42)
    for start, end in ((0, left), (right, GATE_LENGTH)):
        box(wall, (start, -0.12, low), (end, GATE_WALL, low + 0.15), GRANITE_LIGHT, underside=True)
        turned_balustrade(wall, (start, 0.4), (end, 0.4), low + 0.15, 0.95, 0.5)


def cafe(plan):
    """Tables under white parasols on a stone platform above the garden."""
    left, right, near, far = CAFE
    first, last = CAFE_STEPS
    box(plan, (left, near, FOOT), (right, far, CAFE_LEVEL), GRANITE_LIGHT)
    rise = CAFE_DROP / CAFE_TREADS
    for i in range(CAFE_TREADS):
        front = right + CAFE_TREAD * i
        box(plan, (front, first, FOOT), (front + CAFE_TREAD, last, CAFE_LEVEL - rise * (i + 1)), GRANITE if i % 2 else GRANITE_LIGHT)
    for start, end in ((near, first), (last, far)):
        box(plan, (right - 0.3, start, CAFE_LEVEL), (right, end, CAFE_LEVEL + 0.45), GRANITE_LIGHT)
        box(plan, (right + 0.05, start + 0.3, FOOT), (right + 0.75, end - 0.3, CAFE_LEVEL + 1), HEDGE)
    for v in (6, 10.5, 20, 25, 29):
        parasol(plan.at(left + 2.9, v, CAFE_LEVEL))


def parasol(at):
    beam(at, (0, 0, 0), (0, 0, 2.6), 0.07, WOOD, sides=4, caps=False)
    lathe(at, [(1.6, 2.15), (0, 2.85)], 8, WHITE)
    lathe(at, [(0, 2.8), (1.6, 2.13)], 8, srgb("cfcabd"))
    lathe(at, [(0.45, 0.7), (0.45, 0.74), (0, 0.74)], 8, GRANITE_LIGHT)
    lathe(at, [(0, 0.7), (0.45, 0.7)], 8, GRANITE_DARK)


def cedar(at):
    """The old cedar whose layered branches rise above the gate."""
    beam(at, (0, 0, -1), (0.3, 0, 10), 0.7, WOOD, sides=6, end_thickness=0.2)
    layers = ((3.2, 3.4, 0.2), (4.6, 4.3, 1.4), (6, 3.7, 2.7), (7.4, 3, 4.1), (8.8, 2.1, 5.2), (10, 1.2, 0.6))
    for height, reach, start in layers:
        points = 9
        rim = [(reach * (1 if i % 2 else 0.55), i) for i in range(points * 2)]
        middle = at.at(0.03 * height, 0, height, start * 57)
        ring = [(r * cos(pi * i / points), r * sin(pi * i / points), -0.35 if i % 2 else 0) for r, i in rim]
        for a, b in edges(ring):
            middle.face([a, b, (0, 0, 0.9)], CEDAR)
            middle.face([b, a, (0, 0, -0.35)], CEDAR)
