"""Number 24 of Praza de Barcelos: flats of pale stone over a tall arcade of steel columns, with the Adeslas medical centre behind the glass."""
from shapes.facades import guard_rail
from shapes.model import Model
from shapes.outlines import circle, edges, rectangle
from shapes.palette import GLASS, IRON, OPENING, WHITE, srgb
from shapes.printed import printed
from shapes.solids import box, lathe, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, panel, walls
from sites.ground import Ground
from sites.site import Site
from sites.walkway import pillars, plan_of, solid

# Seen from the square, u runs along the front from left to right and v into the building.
world = plan_of((262.0, -53.5), (272.6, -81.3))
LENGTH = 29.75
ARCADE = 2.6
GROUND_FLOOR = [(-0.1, ARCADE), (LENGTH, ARCADE), (30.5, 29.3), (8.7, 29.9), (3.7, 15.4)]
FLATS = [(0, 0.6), (LENGTH, 0.6), (30.5, 29.3), (8.7, 29.9), (3.7, 15.4)]
ATTIC = [(0.1, 2.4), (LENGTH, 2.4), (30.4, 29.2), (8.8, 29.8), (3.8, 15.4)]
GARAGE = [(8.7, 29.9), (30.5, 29.3), (29.2, 39.4), (11.7, 39.4)]

# The two stairwells stand out between the three parts of the front, and there is a column under every edge.
STAIRS = [(6.3, 11), (19.2, 23.9)]
BAYS = [(0, 3.15), (3.15, 6.3), (11, 15.1), (15.1, 19.2), (23.9, 26.9), (26.9, LENGTH)]
COLUMNS = [0.35, 3.15, 6.3, 11, 15.1, 19.2, 23.9, 26.9, LENGTH - 0.35]
COLUMN = 0.33
COLUMN_LINE = 0.5

SITE = Site(
    x=255,
    z=-73,
    references=["9780010NG2998S"],
    collision=[solid(world, GROUND_FLOOR), solid(world, GARAGE), *pillars(world, [(u, COLUMN_LINE) for u in COLUMNS], COLUMN, COLUMN)],
)
GROUND = Ground("adeslas", SITE)
STREET = GROUND.at(*world(LENGTH / 2, 1))

SOFFIT = 6.9
STOREY = 3.05
STORIES = 3
TERRACE = SOFFIT + 0.3 + STORIES * STOREY
EAVES = TERRACE + STOREY + 0.2
ROOF = EAVES + STOREY

STONE, STONE_LIGHT, STONE_SEAM = srgb("d6c9b0"), srgb("e0d5bf"), srgb("bfb196")
STEEL, STEEL_DARK = srgb("a3a7aa"), srgb("7d8184")
DARK_GLASS, PALE_GLASS, MULLION = srgb("242b30"), srgb("39444a"), srgb("8d8a84")
CEILING = srgb("4a4c4e")
RENDER = srgb("cbbfa9")
BLUE, NAVY, SKY = srgb("0f8fd6"), srgb("20249b"), srgb("27a5d3")
ROOF_TILE, ROOF_SHADE = srgb("7d6459"), srgb("745c52")


def build():
    model = Model()
    plan = along(model, SITE.local(*world(0, 0)), SITE.local(*world(10, 0)), STREET)[0]
    volumes(plan)
    front(plan)
    backs(plan)
    shopfront(plan.at(0, ARCADE))
    for u in COLUMNS:
        profile = [(0.4, -0.5), (0.4, 0.38), (COLUMN, 0.42), (COLUMN, SOFFIT)]
        lathe(plan.at(u, COLUMN_LINE), profile, 18, STEEL)
    return {"adeslas": model}


def volumes(plan):
    walls(plan, GROUND_FLOOR, SOFFIT, RENDER, bottom=-4.5, lid=False)
    prism(plan, FLATS, SOFFIT, EAVES, STONE)
    plan.face([(u, v, SOFFIT) for u, v in ((0, ARCADE + 0.1), (LENGTH, ARCADE + 0.1), (LENGTH, 0), (0, 0))], CEILING)
    prism(plan, ATTIC, EAVES, ROOF, STONE, lid=False)
    pitched_roof(plan, ATTIC, ROOF, 0.45, overhang=0.35, colors=(ROOF_TILE, ROOF_SHADE), height=4.2)
    prism(plan, GARAGE, -4.5, 0.6, RENDER)


def front(plan):
    for low, high in ((0, 6.3), (11, 19.2), (23.9, LENGTH)):
        box(plan, (low, 0.15, SOFFIT), (high, 0.7, TERRACE), STONE, underside=True)
        box(plan, (low, 0.05, TERRACE - 0.2), (high, 0.7, TERRACE), STONE_LIGHT, underside=True)
        guard_rail(plan, low + 0.1, high - 0.1, 0.1, TERRACE, height=0.9)
        string_course(plan, low, high, 0)
    for low, high in STAIRS:
        stairwell(plan, low, high)
    for low, high in BAYS:
        for storey in range(STORIES):
            french_window(plan.at((low + high) / 2, 0.15, SOFFIT + 0.45 + storey * STOREY))
        french_window(plan.at((low + high) / 2, 0.6, TERRACE + 0.1), balcony=False)
    cornice = plan.at(0, 0.6)
    box(cornice, (0, -0.3, EAVES - 0.22), (LENGTH, 0, EAVES), STONE_LIGHT, underside=True)
    attic = plan.at(0, 2.4)
    for low, high in (*BAYS, *STAIRS):
        french_window(attic.at((low + high) / 2, 0, EAVES + 0.2), balcony=False)
    guard_rail(plan, 0.1, LENGTH - 0.1, 0.4, EAVES, height=0.9)


def string_course(plan, low, high, out):
    """The deep moulding between the arcade and the flats."""
    for reach, foot, height in ((0.12, SOFFIT, 0.16), (0.22, SOFFIT + 0.16, 0.14), (0.05, SOFFIT - 0.28, 0.28)):
        box(plan, (low, 0.15 - reach - out, foot), (high, 0.7, foot + height), STONE_LIGHT, underside=True)


def stairwell(plan, low, high):
    """A tall window between two fluted pilasters, all the way up."""
    middle, top = (low + high) / 2, EAVES + 0.5
    box(plan, (low, 0, SOFFIT), (high, 0.7, top), STONE, underside=True)
    box(plan, (low - 0.08, -0.12, top - 0.2), (high + 0.08, 0.7, top), STONE_LIGHT, underside=True)
    string_course(plan, low, high, 0.15)
    for side in (-1, 1):
        u = middle + side * 1.3
        box(plan, (u - 0.42, -0.14, SOFFIT + 0.3), (u + 0.42, 0, SOFFIT + 0.75), STONE_LIGHT)
        box(plan, (u - 0.34, -0.1, SOFFIT + 0.75), (u + 0.34, 0, top - 0.2), STONE_LIGHT)
        for i in range(4):
            panel(plan, rectangle(0.07, top - SOFFIT - 1.5, u - 0.225 + i * 0.15, SOFFIT + 0.95), STONE_SEAM, 0.11)
    foot, height = SOFFIT + 0.55, top - SOFFIT - 1.2
    panel(plan, rectangle(1.35, height, middle, foot), srgb("cfd2d3"), 0.03)
    rows = round(height / 0.75)
    for row in range(rows):
        for side, width in ((-0.2, 0.72), (0.4, 0.42)):
            panel(plan, rectangle(width, height / rows - 0.08, middle + side, foot + height * row / rows + 0.04), GLASS, 0.05)


def french_window(wall, balcony=True):
    panel(wall, rectangle(2.3, 2.3, 0, 0), IRON, 0.02)
    for i in range(3):
        panel(wall, rectangle(0.7, 2.16, -0.75 + i * 0.75, 0.07), GLASS, 0.04)
    if balcony:
        box(wall, (-1.35, -0.28, -0.2), (1.35, 0, -0.04), STONE_LIGHT, underside=True)
        guard_rail(wall, -1.2, 1.2, -0.2, 0, height=0.95, spacing=0.13)


def backs(plan):
    for start, end in edges(FLATS)[1:]:
        wall, length = along(plan, start, end)
        if length < 16:
            continue
        count = round(length / 3.6)
        for storey in range(-1, STORIES + 1):
            for i in range(count):
                u, v = length * (i + 0.5) / count, SOFFIT + 1.1 + storey * STOREY
                panel(wall, rectangle(1.6, 1.4, u, v), IRON, 0.03)
                for side in (-1, 1):
                    panel(wall, rectangle(0.7, 1.26, u + side * 0.38, v + 0.07), GLASS, 0.05)


def shopfront(wall):
    """Two storeys of dark glass. The band with the name runs in front of the lower one."""
    panel(wall, rectangle(LENGTH, SOFFIT, LENGTH / 2, 0), DARK_GLASS, 0.02)
    count = 28
    pane = LENGTH / count
    for i in range(count):
        u = pane * (i + 0.5)
        if not STAIRS[1][0] < u < STAIRS[1][1]:
            for foot, height in ((0.15, 2.75), (3.75, 1.4), (5.2, 1.6)):
                panel(wall, rectangle(pane - 0.1, height, u, foot), PALE_GLASS if (i * 5 + int(foot)) % 7 < 2 else DARK_GLASS, 0.03)
            panel(wall, rectangle(0.06, SOFFIT, pane * i + 0.03, 0), MULLION, 0.06)
    for v in (0, 5.12):
        panel(wall, rectangle(LENGTH, 0.1, LENGTH / 2, v), MULLION, 0.05)
    passage(wall)
    for low, high in ((0, 2), (6.7, 19.2)):
        box(wall, (low, -0.18, 3.02), (high, 0, 3.62), WHITE, underside=True)
        band = wall.at(0, -0.18)
        panel(band, rectangle(high - low, 0.07, (low + high) / 2, 3.02), SKY, 0.01)
    for u in (1.05, 7.9, 11.9, 15.3, 18.1):
        pill(wall.at(u, -0.18, 3.17))
    climenova(wall)
    door(wall)


def pill(band):
    """Blue, with round ends."""
    half, radius = 0.95, 0.17
    middle = [(half - radius, 0), (half - radius * 0.3, 0.05), (half, radius), (half - radius * 0.3, 2 * radius - 0.05), (half - radius, 2 * radius)]
    panel(band, middle + [(-u, v) for u, v in reversed(middle)], BLUE, 0.02)
    printed(band, "Centro Médico Adeslas", -0.76, 0.115, 0.115, WHITE, 0.03)


def climenova(wall):
    """The surgeries upstairs share the front door."""
    box(wall, (2.1, -0.2, 4.1), (6.9, 0, 4.95), NAVY, underside=True)
    sign = wall.at(0, -0.2)
    printed(sign, "CENTRO MÉDICO", 3.55, 4.48, 0.27, WHITE, 0.02)
    printed(sign, "CLIMENOVA", 4.05, 4.2, 0.16, WHITE, 0.02)
    for radius, color, reach in ((0.24, WHITE, 0.02), (0.19, NAVY, 0.03), (0.1, WHITE, 0.04)):
        panel(sign, circle(radius, 16, 3.1, 4.52), color, reach)


def door(wall):
    panel(wall, rectangle(2.1, 2.95, 5.5, 0), OPENING, 0.07)
    for i in range(3):
        panel(wall, rectangle(0.62, 2.6, 4.82 + i * 0.68, 0.05), PALE_GLASS, 0.08)
        panel(wall, rectangle(0.05, 2.7, 4.5 + i * 0.68, 0), MULLION, 0.09)
    panel(wall, rectangle(0.95, 0.42, 3.25, 1.55), SKY, 0.08)
    for i in range(3):
        panel(wall, rectangle(0.7, 0.03, 3.25, 1.64 + i * 0.1), WHITE, 0.09)


def passage(wall):
    """The gate to the back of the building, beside the last glass of the medical centre."""
    low, high = STAIRS[1]
    panel(wall, rectangle(high - low, SOFFIT, (low + high) / 2, 0), OPENING, 0.05)
    panel(wall, rectangle(high - low, SOFFIT - 3.2, (low + high) / 2, 3.2), CEILING, 0.06)
    for i in range(32):
        panel(wall, rectangle(0.04, 1.9, low + 0.1 + i * (high - low - 0.2) / 31, 0.05), STEEL_DARK, 0.1)
