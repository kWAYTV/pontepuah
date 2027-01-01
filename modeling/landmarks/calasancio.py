"""Colexio Calasancio: three storeys of pebbledash and terracotta tiles behind rolled shutters, between heavy concrete bands, on the corner of Rúa Blanco Porto and Rúa Joaquín Costa, around a yellow playground."""
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import anticlockwise, rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, panel
from sites.ground import Ground
from sites.site import Site

NORTH, JOINT_WEST, CORNER, EAST = (411.2, 246.3), (406.8, 258.7), (398.2, 282.4), (435.2, 298.5)
YARD_NORTH_WEST, YARD_SOUTH_WEST, YARD_SOUTH_EAST, YARD_NORTH_EAST = (414.6, 261.6), (409.1, 277.9), (429.4, 286.7), (434.5, 268.1)
NORTH_WING = [NORTH, (436.6, 255.5), (432.3, 267.5), YARD_NORTH_WEST, JOINT_WEST]
WEST_WING = [JOINT_WEST, YARD_NORTH_WEST, YARD_SOUTH_WEST, CORNER]
SOUTH_WING = [CORNER, YARD_SOUTH_WEST, YARD_SOUTH_EAST, EAST]
EAST_WING = [YARD_NORTH_EAST, (444.8, 271.9), EAST, (428.2, 291)]
STAIR = [(444.8, 271.9), (448, 273.1), (446, 278.9), (442.9, 277.8)]
ANNEX = [(436.6, 255.5), (452, 261), (448, 273.1), (432.3, 267.5)]

SITE = Site(x=417, z=272, references=["9876917NG2997N"], collision=[NORTH_WING, WEST_WING, SOUTH_WING, EAST_WING, STAIR, ANNEX])
GROUND = Ground("calasancio", SITE)
STREET = GROUND.at(*CORNER)

# Heights above the pavement of the corner.
FOOT, FIRST, STOREY = -1.5, 3.9, 3.35
EAVES = FIRST + 3 * STOREY
BAND = 0.36
SETBACK, HALL = 0.5, 2
ENTRANCE, SIDE_DOOR = (21.3, 25.9), (11.6, 14.2)
NORTH_LENGTH, WEST_LENGTH = 13.16, 38.37
SOUTH_BREAK, SOUTH_LENGTH = 21.5, 40.35

PEBBLE, PEBBLE_DARK = srgb("8f8272"), srgb("85786a")
BAND_COLOR = srgb("6f685d")
TILE, TILE_JOINT = srgb("9c634d"), srgb("7c4b3a")
SHUTTER, SLAT = srgb("d3cdbd"), srgb("b7b1a1")
STONE, STONE_JOINT = srgb("a99d88"), srgb("8f846f")
STEEL, DARK = srgb("8d9192"), srgb("23272a")
YELLOW, YARD_GLASS, YARD_BLUE = srgb("dcc27f"), srgb("4b5c68"), srgb("3c4a7c")
NAVY = srgb("1d2c66")
COURT = srgb("4b7a5c")
ORANGE_TILES = (srgb("a86f50"), srgb("a0684b"))
RED_TILES = (srgb("a8625a"), srgb("a05c54"))
STEP = srgb("9a948a")

# Shuttered windows of each street front, as middle and width. The west front runs from north to south.
WEST_WINDOWS = [(1.9, 1.9), (4.9, 1.9), (7.9, 1.9), (10.9, 1.9), (14.95, 2.7), (17.85, 2.7), (24.1, 2.7), (27, 2.7), (33.15, 2.7), (36.05, 2.7)]
SOUTH_WINDOWS = [(3.75, 2.7), (9.3, 2.7), (12.2, 2.7), (17, 2.9), (19.7, 0.8), (24, 2.2), (28, 2.2), (31.6, 1.8), (34.2, 1.8), (37.4, 2.2)]


def build():
    model = Model()
    plan = model.at(0, 0, STREET)
    volumes(plan)
    west, _ = along(plan, SITE.local(*NORTH), SITE.local(*CORNER))
    south, _ = along(plan, SITE.local(*CORNER), SITE.local(*EAST))
    upper_floors(west, WEST_WINDOWS, [(0, NORTH_LENGTH, 0.45), (NORTH_LENGTH, WEST_LENGTH + 0.3, 0)])
    upper_floors(south, SOUTH_WINDOWS, [(-0.3, SOUTH_BREAK, 0), (SOUTH_BREAK, SOUTH_LENGTH, -0.5)])
    west_ground_floor(west.at(0, SETBACK))
    south_ground_floor(south.at(0, SETBACK))
    playground(plan)
    roofs(plan)
    for wall, start, end in ((west, 20, 35), (south, 2, 16)):
        kerb_rail(wall.at(0, -2.4), start, end)
    return {"calasancio": model}


def place(ring):
    return anticlockwise([SITE.local(*corner) for corner in ring])


def volumes(plan):
    for ring in (NORTH_WING, WEST_WING, SOUTH_WING, EAST_WING):
        prism(plan, place(ring), FIRST - 0.3, EAVES, PEBBLE, underside=True)
    inner = [(414.8, 247.6), (436.6, 255.5), (432.3, 267.5), YARD_NORTH_WEST, YARD_SOUTH_WEST, YARD_SOUTH_EAST, (428.2, 291), YARD_NORTH_EAST, (444.8, 271.9), (436.2, 296.2), (401.2, 281.3)]
    for ring in ([inner[0], inner[1], inner[2], inner[3]], [inner[0], inner[3], inner[4], inner[10]], [inner[10], inner[4], inner[5], inner[9]], [inner[7], inner[8], inner[9], inner[6]]):
        prism(plan, place(ring), FOOT, FIRST, DARK, lid=False)
    prism(plan, place(STAIR), FOOT, 11.5, PEBBLE)
    prism(plan, place(ANNEX), FOOT, 4.9, YELLOW)


def upper_floors(wall, windows, spans):
    for left, right, lift in spans:
        for floor in range(4):
            z = FIRST + floor * STOREY + (lift if floor < 3 else 0)
            box(wall, (left, -0.4, z - BAND), (right, 0.05, z), BAND_COLOR, underside=True)
        for floor in range(3):
            low = FIRST + floor * STOREY + lift
            high = FIRST + (floor + 1) * STOREY - BAND + (lift if floor < 2 else 0)
            for u, width in windows:
                if left < u < right:
                    shuttered_window(wall, u, width, low, high)


def shuttered_window(wall, u, width, low, high):
    """Terracotta below and above a closed shutter of upright slats."""
    panel(wall, rectangle(width, high - low, u, low), TILE, 0.04)
    sill, head = low + (high - low) * 0.34, high - 0.28
    for v in range(1, 4):
        panel(wall, rectangle(width, 0.025, u, low + (sill - low) * v / 4), TILE_JOINT, 0.05)
    for i in range(1, round(width / 0.27)):
        panel(wall, rectangle(0.02, sill - low, u - width / 2 + i * 0.27, low), TILE_JOINT, 0.05)
    box(wall, (u - width / 2 + 0.03, -0.1, sill), (u + width / 2 - 0.03, 0, head), WHITE, underside=True)
    panel(wall, rectangle(width - 0.16, head - sill - 0.1, u, sill + 0.05), SHUTTER, 0.11)
    for i in range(1, round(width / 0.3)):
        panel(wall, rectangle(0.05, head - sill - 0.1, u - width / 2 + i * 0.3, sill + 0.05), SLAT, 0.12)


def stone_wall(wall, left, right, strips, top=FIRST - 0.3):
    """Sandstone slabs up to a row of high windows under the overhang."""
    box(wall, (left, 0, FOOT), (right, HALL, top), STONE)
    for row in range(5):
        v = 0.45 + row * 0.47
        panel(wall, rectangle(right - left, 0.02, (left + right) / 2, v), STONE_JOINT, 0.015)
        count = max(1, round((right - left) / 1.1))
        for i in range(count):
            u = left + (right - left) * (i + (0.25, 0.7, 0.45, 0.1, 0.6)[row]) / count
            panel(wall, rectangle(0.02, 0.47, u, v - 0.47), STONE_JOINT, 0.015)
    panel(wall, rectangle(right - left, top - 2.5, (left + right) / 2, 2.5), PEBBLE_DARK, 0.02)
    for start, end in strips:
        middle, width = (start + end) / 2, end - start
        panel(wall, rectangle(width, 0.85, middle, 2.55), DARK, 0.04)
        panes = max(1, round(width / 1.3))
        for i in range(panes + 1):
            panel(wall, rectangle(0.07, 0.85, start + width * i / panes, 2.55), STEEL, 0.055)
        for v in (2.55, 3.34):
            panel(wall, rectangle(width, 0.06, middle, v), STEEL, 0.055)


def west_ground_floor(wall):
    left, right = ENTRANCE
    stone_wall(wall, 0.3, 1.6, [])
    stone_wall(wall, 3.6, left, [(5.5, 7.4), (9.2, 12.2), (14.2, 20.4)])
    stone_wall(wall, right, WEST_LENGTH - 0.45, [(26.4, 31.4), (32, 37.6)])
    gate(wall.at(0, HALL - 0.6), left, right)
    for i in range(3):
        box(wall, (left, 0.1 + i * 0.36, FOOT), (right, HALL, 0.15 * (i + 1)), STEP)
    sign(wall.at(0, HALL - 0.75), (left + right) / 2 + 0.2)
    panel(wall.at(0, HALL - 0.05), rectangle(1.9, 2.5, 2.6, 0), STEEL, 0)
    school_name(wall, 34.8, 2.95, 0.2)
    for u in (left - 0.15, right + 0.15):
        beam(wall, (u, -0.08, 0), (u, -0.08, FIRST - 0.3), 0.1, SHUTTER, sides=6)


def school_name(wall, u, v, height):
    """Written on the corner windows. The shared capitals have no H, so its strokes go in the gap left for it."""
    words, advance = "CALASANCIO PLURILINGUAL SC OOL", height / 4 * 3.1
    lettering(wall, words, u, v, height, WHITE, 0.07)
    left = u + (words.index(" OOL") - len(words) / 2) * advance
    for x in (0, height / 2):
        panel(wall, rectangle(height * 0.14, height, left + x, v), WHITE, 0.07)
    panel(wall, rectangle(height / 2, height * 0.14, left + height / 4, v + height * 0.43), WHITE, 0.07)


def gate(wall, left, right):
    """Steel bars over the glass doors at the top of the steps."""
    panel(wall, rectangle(right - left, FIRST - 0.75, (left + right) / 2, 0.45), YARD_GLASS, 0)
    for v in (0.5, 1.45, 2.55, 3.5):
        panel(wall, rectangle(right - left, 0.08, (left + right) / 2, v), STEEL, 0.06)
    count = 32
    for i in range(count + 1):
        u = left + (right - left) * i / count
        wide = 0.1 if i % 8 == 0 else 0.03
        panel(wall, rectangle(wide, FIRST - 0.75, u, 0.45), STEEL, 0.07)


def sign(wall, u):
    box(wall, (u - 1.75, -0.12, 2.6), (u + 1.75, 0, 3.4), NAVY, underside=True)
    for v in (2.68, 3.3):
        panel(wall, rectangle(3.3, 0.02, u, v), WHITE, 0.13)
    lettering(wall, "COLEGIO CALASANCIO", u, 2.85, 0.24, WHITE, 0.13)


def south_ground_floor(wall):
    left, right = SIDE_DOOR
    stone_wall(wall, 0.45, 8, [(0.7, 7.2)])
    stone_wall(wall, 8, left, [])
    stone_wall(wall, right, SOUTH_LENGTH - 0.05, [(17.7, 19), (22.5, 24)])
    for u, width in ((9.8, 3.4), (16, 2.4)):
        box(wall, (u - width / 2, -0.06, 0.75), (u + width / 2, 0, 2.75), SHUTTER, underside=True)
        for i in range(1, round(width / 0.25)):
            panel(wall, rectangle(0.05, 2, u - width / 2 + i * 0.25, 0.75), SLAT, 0.07)
        panel(wall, rectangle(width, 0.7, u, 2.8), DARK, 0.05)
    door = wall.at(0, 0.5)
    middle = (left + right) / 2
    panel(door, rectangle(right - left, 3.9, middle, -0.3), STEEL, 0)
    for u in (left + 0.75, middle + 0.1, right - 0.6):
        for v in (0.95, 1.9, 2.75):
            panel(door, rectangle(0.62, 0.8, u, v), YARD_GLASS, 0.03)
    panel(wall, rectangle(3, 0.8, 34, 2.1), SHUTTER, 0.05)


def playground(plan):
    """Yellow walls with long rows of classroom windows around a green floor."""
    yard = [YARD_NORTH_WEST, YARD_NORTH_EAST, YARD_SOUTH_EAST, YARD_SOUTH_WEST]
    floor = max(GROUND.at(*corner) for corner in yard) - STREET + 0.08
    plan.face([(*corner, floor) for corner in place(yard)], COURT)
    for start, end in ((YARD_NORTH_WEST, (432.3, 267.5)), (YARD_SOUTH_WEST, YARD_NORTH_WEST), (YARD_SOUTH_EAST, YARD_SOUTH_WEST), (YARD_NORTH_EAST, YARD_SOUTH_EAST)):
        wall, length = along(plan, SITE.local(*start), SITE.local(*end))
        panel(wall, rectangle(length, EAVES - FIRST + 0.3, length / 2, FIRST - 0.3), YELLOW, 0.03)
        panel(wall, rectangle(length, 0.9, length / 2, 0), YARD_BLUE, 0.03)
        for i in range(round(length / 4) + 1):
            panel(wall, rectangle(0.45, FIRST, min(max(i * 4, 0.25), length - 0.25), 0), YELLOW, 0.05)
        for floor_number in range(3):
            v = FIRST + floor_number * STOREY + 0.95
            panel(wall, rectangle(length - 1.2, 1.65, length / 2, v), YARD_GLASS, 0.05)
            panel(wall, rectangle(length - 1.2, 0.05, length / 2, v + 1.1), STEEL, 0.06)
            panes = round((length - 1.2) / 0.95)
            for i in range(panes + 1):
                panel(wall, rectangle(0.06, 1.65, 0.6 + (length - 1.2) * i / panes, v), STEEL, 0.06)


def side_between(ring, first, second):
    """The number of the side of a wing that joins two corners."""
    points, ends = place(ring), {SITE.local(*first), SITE.local(*second)}
    return next(i for i, point in enumerate(points) if {point, points[(i + 1) % len(points)]} == ends)


def roofs(plan):
    north = [JOINT_WEST, NORTH, (436.6, 255.5), (432.3, 267.5)]
    pitched_roof(plan, place(north), EAVES, 0.5, overhang=0.35, gables=[side_between(north, (436.6, 255.5), (432.3, 267.5))], colors=RED_TILES, soffit=BAND_COLOR, wall=PEBBLE)
    pitched_roof(plan, place(WEST_WING), EAVES, 0.32, overhang=0.35, gables=[side_between(WEST_WING, JOINT_WEST, YARD_NORTH_WEST), side_between(WEST_WING, YARD_SOUTH_WEST, CORNER)], colors=ORANGE_TILES, soffit=BAND_COLOR, wall=PEBBLE)
    pitched_roof(plan, place(SOUTH_WING), EAVES, 0.32, overhang=0.35, gables=[side_between(SOUTH_WING, YARD_SOUTH_WEST, CORNER)], colors=ORANGE_TILES, soffit=BAND_COLOR, wall=PEBBLE)
    pitched_roof(plan, place(EAST_WING), EAVES, 0.32, overhang=0.35, colors=ORANGE_TILES, soffit=BAND_COLOR, wall=PEBBLE)


def kerb_rail(wall, start, end):
    """The steel rail that keeps children off the road."""
    count = round((end - start) / 1.9)
    heights = lambda u: max(wall_ground(wall, u), -0.6)
    for i in range(count + 1):
        u = start + (end - start) * i / count
        foot = heights(u)
        beam(wall, (u, 0, foot), (u, -0.18, foot + 1), 0.09, DARK)
    for lift in (0.35, 0.65, 1):
        beam(wall, (start, -0.18 * lift, heights(start) + lift), (end, -0.18 * lift, heights(end) + lift), 0.06, STEEL, sides=6)


def wall_ground(wall, u):
    x, y, _ = wall.frame.to_translation() + wall.frame.to_3x3().col[0] * u
    return GROUND.under((x, y)) - STREET
