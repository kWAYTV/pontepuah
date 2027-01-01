"""Casa das Campás: the oldest house in town, with its ogee doors, framed windows and the arms with a pelican's neck."""
from shapes.facades import guard_rail, ledge
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, OPENING, WOOD, srgb
from shapes.ranges import spread, tiled_range, window_grid
from shapes.solids import box, lathe, prism
from shapes.stonework import ashlar
from shapes.walls import along, block, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, plan_of, solid

# u runs along the front from the north corner, v into the house.
world = plan_of((-156.4, -150.6), (-158.9, -142.1))
HOUSE = [(0, 0), (9, 0), (11.1, 1.5), (10.5, 8.9), (-1.4, 9.9)]
SOUTH_ROOMS = [(9, 0), (13.2, -1.8), (15.2, 5.4), (10.7, 6.3), (11.1, 1.5)]
EAST_HOUSE = [(-2.5, 9.9), (10.3, 10.6), (10.1, 14.7), (-4.3, 15.3)]
PASSAGE = [(10.1, 10.6), (15.7, 9.2), (16.6, 11.9), (10.1, 14.5)]
REAR_WING = [(15.2, 4.5), (29.6, 1.2), (32.5, 8.4), (16.6, 11.9)]
PLATFORM = [(0.9, 0), (0.9, -1.7), (3.2, -2.5), (6, -2.6), (8.2, -2), (8.2, 0)]
STEPS, TREAD = 3, 0.3
TROUGH = (5.1, -3.2)

SITE = Site(
    x=-152.6,
    z=-141,
    references=["9280001NG2998S"],
    collision=[
        *[solid(world, ring) for ring in (HOUSE, SOUTH_ROOMS, EAST_HOUSE, PASSAGE, REAR_WING)],
        solid(world, [(TROUGH[0] - 0.55, TROUGH[1] - 0.3), (TROUGH[0] + 0.55, TROUGH[1] - 0.3), (TROUGH[0] + 0.55, TROUGH[1] + 0.3), (TROUGH[0] - 0.55, TROUGH[1] + 0.3)]),
    ],
)
GROUND = Ground("casa-das-campas", SITE)

# Heights are metres above the sea.
FOOT = 13
LEVEL = 15.85
STREET = 15.35
EAVES = LEVEL + 8.75
MORTAR = srgb("c3b69d")
GLASS = srgb("7f949c")
SHUT = srgb("2c3338")


def walkways():
    """The stone platform before the doors and its three steps."""
    walkway = Walkway(SITE, world, -GROUND.foot)
    walkway.floor(*[(u, v, LEVEL) for u, v in PLATFORM])
    start = PLATFORM[0][0]
    walkway.floor((start - STEPS * TREAD, -1.7, STREET), (start, -1.7, LEVEL), (start, 0, LEVEL), (start - STEPS * TREAD, 0, STREET))


walkways()


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*world(0, 0)), SITE.local(*world(8, 0)), -GROUND.foot)
    tiled_range(plan, HOUSE, FOOT, EAVES, 0.45, overhang=0.3, row=1)
    tiled_range(plan, SOUTH_ROOMS, FOOT, EAVES - 0.6, 0.35, overhang=0.2)
    tiled_range(plan, EAST_HOUSE, FOOT, EAVES + 0.4, 0.4)
    tiled_range(plan, PASSAGE, FOOT, EAVES - 3, 0.3, overhang=0.2)
    tiled_range(plan, REAR_WING, FOOT, 22.2, 0.35)
    front(along(plan, (0, 0), (9, 0))[0])
    alley(plan)
    backs(plan)
    platform(plan)
    return {"casa-das-campas": model}


def ogee(width, height, u, v):
    """A round-shouldered door that rises to a small point."""
    half, spring = width / 2, v + height * 0.76
    rise = v + height - spring
    side = [(1, 0), (0.95, 0.3), (0.8, 0.52), (0.55, 0.64), (0.25, 0.7), (0.1, 0.8), (0, 1)]
    right = [(u + half * x, spring + rise * z) for x, z in side]
    left = [(2 * u - x, z) for x, z in reversed(right[:-1])]
    return [(u - half, v), (u + half, v), *right, *left]


def front(wall):
    end = 8.8
    ashlar(wall, 0, end, FOOT + 1.6, EAVES - 0.95, MORTAR, 0.37, 1.05)
    door(wall, 1.98, 2.02, 2.42, WOOD)
    door(wall, 4.17, 0.94, 2.2, OPENING)
    for u, width, height, mark in ((1.98, 2.02, 2.42, 0.6), (4.17, 0.94, 2.2, 0)):
        if mark:
            panel(wall, rectangle(0.05, 0.4, u, LEVEL + height + mark), GRANITE_DARK, 0.035)
            panel(wall, rectangle(0.22, 0.05, u, LEVEL + height + mark + 0.15), GRANITE_DARK, 0.036)
    panel(wall, rectangle(1.46, 2.44, 6.08, LEVEL), srgb("231d1a"), 0.03)
    for x in (-0.36, 0, 0.36):
        panel(wall, rectangle(0.02, 2.4, 6.08 + x, LEVEL), OPENING, 0.04)
    for u, glass in ((2.94, GLASS), (6.68, SHUT)):
        block(wall, rectangle(2.12, 1.42, u, LEVEL + 3.72), srgb("b8aa8f"), 0.12)
        panel(wall, rectangle(1.84, 1.16, u, LEVEL + 3.85), srgb("a08f75"), 0.13)
        window_grid(wall.at(0, -0.12), (u + 0.02,), (LEVEL + 3.95,), 1.08, 0.94, (2, 3), glass=glass, border=0)
    window_grid(wall, (3.0,), (LEVEL + 6.5,), 1.05, 1.1, (2, 3), glass=GLASS, border=0)
    window_grid(wall, (6.6,), (LEVEL + 6.5,), 1.05, 1.1, (2, 3), glass=SHUT, border=0)
    arms(wall)
    ledge(wall, 0, end, LEVEL + 7.8, 0.2, 0.16)
    ledge(wall, 0, end, EAVES - 0.12, 0.14, 0.28)
    ledge(wall, 0, end, EAVES - 0.42, 0.08, 0.1)
    for i in range(30):
        lathe(wall.at(0.2 + i * (end - 0.4) / 29, -0.12, EAVES - 0.23), [(0, -0.09), (0.09, 0), (0, 0.09)], 5, GRANITE_LIGHT)
    for u in (1.4, 8.1):
        box(wall, (u - 0.09, -0.75, EAVES - 0.1), (u + 0.09, -0.2, EAVES + 0.08), GRANITE_DARK, underside=True)
    panel(wall, rectangle(0.42, 0.22, 3.33, LEVEL + 1.32), srgb("3a3327"), 0.04)
    panel(wall, rectangle(0.2, 0.22, 4.95, LEVEL + 1.3), srgb("b3352c"), 0.04)


def door(wall, u, width, height, fill):
    """Long stones fan out over the point of the arch."""
    for i, x in enumerate((-1.05, -0.65, -0.25, 0.25, 0.65, 1.05)):
        foot, head = u + x * width * 0.42, u + x * width * 0.72
        low = LEVEL + height * (0.98 - abs(x) * 0.12)
        panel(wall, [(foot - 0.012, low), (foot + 0.012, low), (head + 0.012, low + 0.7), (head - 0.012, low + 0.7)], MORTAR, 0.03)
    panel(wall, ogee(width + 0.1, height + 0.06, u, LEVEL), GRANITE_DARK, 0.035)
    panel(wall, ogee(width, height, u, LEVEL), fill, 0.045)
    if fill == WOOD:
        for i in range(1, 6):
            panel(wall, rectangle(0.02, height * 0.74, u - width / 2 + width * i / 6, LEVEL), OPENING, 0.055)


def arms(wall):
    """A quartered shield, and a larger one with a bird's head above it and its feet below."""
    for u, v, width, height in ((4.52, LEVEL + 3.95, 0.4, 0.55), (5.1, LEVEL + 3.95, 0.56, 0.72)):
        half = width / 2
        shield = [(u - half, v + height * 0.35), (u - half * 0.7, v + height * 0.1), (u, v), (u + half * 0.7, v + height * 0.1), (u + half, v + height * 0.35), (u + half, v + height), (u - half, v + height)]
        block(wall, shield, GRANITE_LIGHT, 0.07)
        for x in (-0.24, 0.24):
            for z in (0.4, 0.65, 0.88):
                panel(wall, [(u + x * width + 0.05 * a, v + z * height + 0.05 * b) for a, b in ((0, -1), (1, 0), (0, 1), (-1, 0))], GRANITE_DARK, 0.08)
    neck = LEVEL + 4.67
    block(wall, rectangle(0.07, 0.4, 5.16, neck), GRANITE_LIGHT, 0.06)
    block(wall, [(4.82, neck + 0.4), (5.05, neck + 0.33), (5.22, neck + 0.36), (5.22, neck + 0.46), (5.08, neck + 0.48)], GRANITE_LIGHT, 0.06)
    for x in (-0.1, 0.1):
        panel(wall, rectangle(0.035, 0.18, 5.1 + x, LEVEL + 3.79), GRANITE_LIGHT, 0.04)


def alley(plan):
    """The side on the narrow street, with the corner balcony on its heavy brackets."""
    wall, length = along(plan, (-1.4, 9.9), (0, 0))
    ashlar(wall, 0, length, FOOT + 1.6, EAVES - 0.6, MORTAR, 0.55, 1.5)
    start, end, floor = length - 3.6, length - 0.15, LEVEL + 6.05
    box(wall, (start, -0.95, floor - 0.2), (end, 0, floor), GRANITE_LIGHT, underside=True)
    for u in (start + 0.35, (start + end) / 2, end - 0.3):
        for i in range(3):
            box(wall, (u - 0.17, -0.85 + i * 0.27, floor - 0.42 - i * 0.24), (u + 0.17, 0, floor - 0.2 - i * 0.22), GRANITE, underside=True)
    guard_rail(wall, start + 0.05, end - 0.05, -0.9, floor, 1, 0.16)
    guard_rail(wall.at(start + 0.05, 0, 0, -90), 0, 0.9, 0, floor, 1, 0.16)
    guard_rail(wall.at(end - 0.05, -0.9, 0, 90), 0, 0.9, 0, floor, 1, 0.16)
    window_grid(wall, ((start + end) / 2,), (floor,), 1.1, 2.1, (2, 4), glass=GLASS)
    window_grid(wall, (2, 5), (LEVEL + 3.7, LEVEL + 6.4), 1, 1.15, (2, 3), glass=GLASS)
    for u in (2.2, 5.2, 8):
        panel(wall, rectangle(1.2, 2.3, u, LEVEL - 0.7), GRANITE_LIGHT, 0.03)
        panel(wall, rectangle(1, 2.15, u, LEVEL - 0.7), OPENING, 0.045)
    ledge(wall, 0, length, EAVES - 0.12, 0.14, 0.28)


def backs(plan):
    street, length = along(plan, EAST_HOUSE[3], EAST_HOUSE[0])
    window_grid(street, spread(length, 2), (LEVEL + 3, LEVEL + 6), 1, 1.7, (2, 4), glass=GLASS)
    panel(street, rectangle(2.2, 2.5, length / 2, 14.7), OPENING, 0.03)
    garden, length = along(plan, REAR_WING[2], REAR_WING[3])
    window_grid(garden, spread(length, 5), (19,), 1.1, 1.5, (2, 3), glass=GLASS)
    gable, length = along(plan, REAR_WING[1], REAR_WING[2])
    window_grid(gable, spread(length, 2), (19.3,), 1.1, 1.4, (2, 3), glass=GLASS)


def platform(plan):
    prism(plan, PLATFORM, FOOT, LEVEL, GRANITE_DARK)
    front_edge = PLATFORM[1:5]
    for a, b in zip(front_edge, front_edge[1:]):
        wall, length = along(plan, a, b)
        box(wall, (0, -0.06, LEVEL - 0.16), (length, 0.35, LEVEL + 0.02), GRANITE, underside=True)
    for i in range(STEPS):
        right = PLATFORM[0][0] - i * TREAD
        box(plan, (right - TREAD, -1.7, FOOT), (right, 0, LEVEL - (i + 1) * (LEVEL - STREET) / STEPS + 0.03), GRANITE_LIGHT if i % 2 else GRANITE)
    trough = plan.at(*TROUGH, 15.3)
    box(trough, (-0.22, -0.2, -0.6), (0.22, 0.2, 0.2), GRANITE_DARK)
    lathe(trough.at(0, 0, 0.2), [(0.42, 0), (0.62, 0.38), (0.5, 0.38), (0.42, 0.2), (0, 0.18)], 8, GRANITE)
