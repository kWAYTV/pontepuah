"""Recinto Feiral: a long shed of ribbed aluminium with gills along its front, a ribbon of green glass at the foot, and a wall of glass towards the river road."""
from random import Random

from landmarks import recinto_feiral_terraces as terraces
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import GRANITE_LIGHT, OPENING, WHITE, srgb
from shapes.solids import box
from shapes.walls import along, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, plan_of, solid

# u runs along the front as seen from the esplanade, from the west corner; v back towards the lower car park.
world = plan_of((340.3, -605.1), (474.6, -510))
LENGTH, DEPTH = 164.5, 32.3
RIBBON_START, RIBBON_END = 3, 104
RECESS = 0.9
GLASS_START = 22
HALL_END = LENGTH - 2.6

SITE = Site(
    x=405,
    z=-565,
    references=["9895001NG2999N"],
    collision=[
        solid(world, [(0, 0), (RIBBON_START, 0), (RIBBON_START, RECESS), (RIBBON_END, RECESS), (RIBBON_END, 0), (LENGTH, 0), (LENGTH, 1.3), (HALL_END, 1.3), (HALL_END, DEPTH), (0, DEPTH)]),
        *terraces.solids(),
    ],
)
GROUND = Ground("recinto-feiral", SITE)

# Heights are metres above the sea.
LEVEL = 8.55
SILL = LEVEL + 2.7
EAVES = 19.5
BACK_EAVES = 19
RIDGE, RIDGE_AT = 20.1, 11
FOOT = 2
STAGE = 10.5
ALUMINIUM = srgb("a8a3a1")
SHEETS = [srgb("aca7a5"), srgb("a5a09e"), srgb("a19c9b"), srgb("aeaaa9")]
RIB = srgb("938e8c")
PANEL = srgb("a9b6bf")
PANEL_RIB = srgb("93a1ab")
TRIM = srgb("7f7d7c")
ROOF = srgb("c3c7c9")
SEAM = srgb("aeb3b6")
GREEN_GLASS = srgb("43695f")
DARK_GLASS = srgb("2f4a45")
SKY_GLASS = srgb("8fa5ad")
DEEP_GLASS = srgb("6b8189")
BRONZE = srgb("8d7a63")
PLINTH = srgb("55585a")
PLINTH_RIB = srgb("474a4c")
STONE = srgb("b3a898")


def walkways():
    """The granite pavement in front of the doors."""
    walkway = Walkway(SITE, world, LEVEL - GROUND.foot)
    walkway.floor((0.5, -2.4, 0), (RIBBON_END + 1, -2.4, 0), (RIBBON_END + 1, RECESS, 0), (0.5, RECESS, 0))
    terraces.walkways(SITE, GROUND)


walkways()


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*world(0, 0)), SITE.local(*world(10, 0)), -GROUND.foot)
    front(plan)
    west_end(along(plan, (0, DEPTH), (0, 0))[0])
    east_end(plan)
    back(along(plan, (LENGTH, DEPTH), (0, DEPTH))[0])
    roof(plan)
    terraces.draw(model.at(0, 0, -GROUND.foot), SITE)
    return {"recinto-feiral": model}


def front(wall):
    cladding(wall, 0, LENGTH, SILL, EAVES, 21)
    wall.face([(RIBBON_END, 0, FOOT), (LENGTH, 0, FOOT), (LENGTH, 0, SILL), (RIBBON_END, 0, SILL)], ALUMINIUM)
    for v in (LEVEL + 0.6, LEVEL + 1.7):
        strip(wall, RIBBON_END, LENGTH, v, 0.05, RIB)
    # The smooth blue sheet folds round the corner and hangs a little in front.
    sheet = [(-0.15, SILL - 0.1), (6.1, SILL - 0.1), (4.5, EAVES), (-0.15, EAVES)]
    panel(wall, sheet, PANEL, 0.15)
    wall.face([(6.1, -0.15, SILL - 0.1), (6.1, 0, SILL - 0.1), (4.5, 0, EAVES), (4.5, -0.15, EAVES)], PANEL_RIB)
    wall.face([(-0.15, -0.15, SILL - 0.1), (-0.15, 0, SILL - 0.1), (6.1, 0, SILL - 0.1), (6.1, -0.15, SILL - 0.1)], TRIM)
    for i in range(1, 12):
        panel(wall, rectangle(0.05, EAVES - SILL, i * 0.4, SILL - 0.1), PANEL_RIB, 0.165)
    for start, lengths, top, size in ((5.2, (12.5, 11, 8.5, 6.5, 5), 18.5, 1.5), (40, (9.5, 8, 6.5, 5), 17.6, 1.25), (94, (8.5, 7, 6, 4.5), 17.4, 1.2), (135, (12,), 17.2, 1.1)):
        for i, length in enumerate(lengths):
            gill(wall, start + i * 0.28, length, top - i * size * 1.02, size)
    ribbon(wall)
    wall.face([(0, -0.3, EAVES), (LENGTH, -0.3, EAVES), (LENGTH, -0.3, EAVES + 0.25), (0, -0.3, EAVES + 0.25)], TRIM)
    wall.face([(0, 0, EAVES), (LENGTH, 0, EAVES), (LENGTH, -0.3, EAVES), (0, -0.3, EAVES)], TRIM)


def gill(wall, u, length, top, size):
    """A fold of the cladding that opens towards the west and lets air in from below."""
    low = top - size
    upper, lower, lip, tip = (u, -0.03, top), (u, -0.03, low), (u - 0.1, -1, low - 0.1), (u + length, -0.03, low + size * 0.85)
    wall.face([lip, tip, upper], ALUMINIUM)
    wall.face([upper, lower, lip], PANEL)
    wall.face([lower, tip, lip], OPENING)


def ribbon(wall):
    """Doors and green panes in bronze frames, set back under the cladding."""
    glass = wall.at(0, RECESS)
    width = RIBBON_END - RIBBON_START
    glass.face([(RIBBON_START, 0, LEVEL - 0.6), (RIBBON_END, 0, LEVEL - 0.6), (RIBBON_END, 0, SILL), (RIBBON_START, 0, SILL)], GREEN_GLASS)
    wall.face([(RIBBON_START, RECESS, SILL), (RIBBON_END, RECESS, SILL), (RIBBON_END, 0, SILL), (RIBBON_START, 0, SILL)], TRIM)
    # Stone at the west corner, aluminium where the ribbon ends.
    wall.face([(0, 0.15, FOOT), (RIBBON_START, 0.15, FOOT), (RIBBON_START, 0.15, SILL), (0, 0.15, SILL)], STONE)
    wall.face([(RIBBON_START, 0.15, FOOT), (RIBBON_START, RECESS, FOOT), (RIBBON_START, RECESS, SILL), (RIBBON_START, 0.15, SILL)], STONE)
    wall.face([(RIBBON_END, RECESS, FOOT), (RIBBON_END, 0, FOOT), (RIBBON_END, 0, SILL), (RIBBON_END, RECESS, SILL)], ALUMINIUM)
    for v in (LEVEL + 0.8, LEVEL + 1.6, LEVEL + 2.2):
        strip(wall, 0, RIBBON_START, v, 0.04, GRANITE_LIGHT, -0.13)
    bays = 42
    step = width / bays
    doors = (1, 4, 13, 23, 33)
    for i in range(bays + 1):
        panel(glass, rectangle(0.09, SILL - LEVEL, RIBBON_START + i * step, LEVEL), BRONZE, 0.07)
    for v in (LEVEL, LEVEL + 0.75, SILL - 0.12):
        strip(glass, RIBBON_START, RIBBON_END, v, 0.08, BRONZE, 0.06)
    for i in doors:
        u = RIBBON_START + (i + 0.5) * step
        panel(glass, rectangle(step - 0.1, 2.15, u, LEVEL), DARK_GLASS, 0.075)
        panel(glass, rectangle(0.07, 2.15, u, LEVEL), BRONZE, 0.09)
        for side in (-0.14, 0.14):
            panel(glass, rectangle(0.05, 1.2, u + side, LEVEL + 0.5), WHITE, 0.1)
    lettering(glass, "ENTRADA", RIBBON_START + 1.5 * step, LEVEL + 2.28, 0.2, WHITE, 0.08)
    box(wall, (0.5, -2.4, LEVEL - 1.2), (RIBBON_END + 1, RECESS, LEVEL), GRANITE_LIGHT)
    for u in range(3, 104, 4):
        wall.face([(u, -2.4, LEVEL + 0.01), (u + 0.05, -2.4, LEVEL + 0.01), (u + 0.05, RECESS, LEVEL + 0.01), (u, RECESS, LEVEL + 0.01)], STONE)


def west_end(wall):
    """The blue sheet covers the third next to the front corner."""
    wall.face([(0, 0, FOOT), (DEPTH, 0, FOOT), (DEPTH, 0, SILL), (0, 0, SILL)], STONE)
    cladding(wall, 0, DEPTH, SILL, EAVES, 4)
    panel(wall, [(21, SILL - 0.1), (DEPTH + 0.15, SILL - 0.1), (DEPTH + 0.15, EAVES), (21, EAVES)], PANEL, 0.15)
    wall.face([(21, 0, SILL - 0.1), (21, -0.15, SILL - 0.1), (21, -0.15, EAVES), (21, 0, EAVES)], PANEL_RIB)
    for i in range(1, 23):
        panel(wall, rectangle(0.05, EAVES - SILL, 21 + i * 0.5, SILL - 0.1), PANEL_RIB, 0.165)
    wall.face([(0, -0.3, EAVES), (DEPTH + 0.3, -0.3, EAVES), (DEPTH + 0.3, -0.3, EAVES + 0.25), (0, -0.3, EAVES + 0.25)], TRIM)
    wall.face([(0, 0, EAVES), (DEPTH, 0, EAVES), (DEPTH + 0.3, -0.3, EAVES), (0, -0.3, EAVES)], TRIM)


def east_end(plan):
    """A deep frame round the glass that looks at the Pazo da Cultura."""
    wall, _ = along(plan, (LENGTH, 0), (LENGTH, DEPTH))
    deep = LENGTH - HALL_END
    wall.face([(0, 0, FOOT), (1.3, 0, FOOT), (2.2, 0, EAVES - 1.3), (0, 0, EAVES - 1.3)], ALUMINIUM)
    wall.face([(0, 0, EAVES - 1.3), (DEPTH, 0, EAVES - 1.3), (DEPTH, 0, EAVES), (0, 0, EAVES)], ALUMINIUM)
    wall.face([(1.3, 0, FOOT), (1.3, deep, FOOT), (2.2, deep, EAVES - 1.3), (2.2, 0, EAVES - 1.3)], TRIM)
    wall.face([(0, deep, EAVES - 1.3), (DEPTH, deep, EAVES - 1.3), (DEPTH, 0, EAVES - 1.3), (0, 0, EAVES - 1.3)], TRIM)
    wall.face([(DEPTH, 0, EAVES - 1.3), (DEPTH, deep, EAVES - 1.3), (DEPTH, deep, EAVES), (DEPTH, 0, EAVES)], ALUMINIUM)
    glazing(wall.at(0, deep), 1.3, DEPTH, 10.2, EAVES - 1.3, 4)
    wall.at(0, deep).face([(1.3, 0, FOOT), (DEPTH, 0, FOOT), (DEPTH, 0, 10.2), (1.3, 0, 10.2)], PLINTH)
    for u in (8.5, 24):
        panel(wall.at(0, deep), rectangle(3, 2.4, u, 10.2), DARK_GLASS, 0.08)
        panel(wall.at(0, deep), rectangle(0.08, 2.4, u, 10.2), WHITE, 0.1)


def back(wall):
    """u starts at the east corner. Dark ribbed plinth below, the glazed hall above."""
    west = LENGTH - GLASS_START
    wall.face([(0, 0, FOOT), (LENGTH, 0, FOOT), (LENGTH, 0, STAGE), (0, 0, STAGE)], PLINTH)
    for i in range(12):
        strip(wall, 0, LENGTH, 4.9 + i * 0.47, 0.1, PLINTH_RIB)
    wall.face([(LENGTH - HALL_END, 0, STAGE), (west, 0, STAGE), (west, 0, BACK_EAVES), (LENGTH - HALL_END, 0, BACK_EAVES)], SKY_GLASS)
    glazing(wall, LENGTH - HALL_END, west, STAGE, BACK_EAVES - 0.3, 9.2)
    wall.face([(west, 0, STAGE), (LENGTH, 0, STAGE), (LENGTH, 0, EAVES), (west, 0, BACK_EAVES)], ALUMINIUM)
    cladding(wall.at(0, -0.05), west, LENGTH, STAGE, BACK_EAVES, 3)
    # Loading doors at the level of the lower car park.
    for u in (30, 62, 98, 131):
        panel(wall, rectangle(4.2, 3.6, u, 4.6), TRIM, 0.04)
        for v in (5.5, 6.4, 7.3):
            strip(wall, u - 2.1, u + 2.1, v, 0.05, PLINTH, 0.055)
    wall.face([(0, 0, BACK_EAVES), (LENGTH, 0, BACK_EAVES), (LENGTH, -0.9, BACK_EAVES), (0, -0.9, BACK_EAVES)], TRIM)
    wall.face([(0, -0.9, BACK_EAVES), (LENGTH, -0.9, BACK_EAVES), (LENGTH, -0.9, BACK_EAVES + 0.35), (0, -0.9, BACK_EAVES + 0.35)], ALUMINIUM)


def glazing(wall, start, end, bottom, top, bay):
    """White columns behind a grid of thin bars, with the roof beams fading into the hall."""
    count = max(1, round((end - start) / bay))
    step = (end - start) / count
    for i in range(count):
        left = start + i * step
        wall.face([(left, -0.02, bottom), (left + step, -0.02, bottom), (left + step, -0.02, top), (left, -0.02, top)], SKY_GLASS)
        panel(wall, [(left, bottom), (left + step, bottom), (left + step, bottom + (top - bottom) * 0.5), (left, bottom + (top - bottom) * 0.62)], DEEP_GLASS, 0.03)
        panel(wall, rectangle(0.45, top - bottom, left + 0.23, bottom), WHITE, 0.04)
        # The beams under the roof run back into the hall.
        for k in range(1, 4):
            reach = step * k / 4
            panel(wall, [(left + reach, top), (left + reach * 0.75 + 0.3, top - 1.7), (left + reach * 0.75 + 0.5, top - 1.7), (left + reach + 0.35, top)], WHITE, 0.035)
        panes = max(2, round(step / 1.85))
        for k in range(1, panes):
            panel(wall, rectangle(0.07, top - bottom, left + step * k / panes, bottom), WHITE, 0.055)
    for k in range(6):
        strip(wall, start, end, bottom + (top - bottom) * k / 5 - 0.04, 0.08, WHITE, 0.06)


def roof(plan):
    """Hardly pitched sheets with standing seams, and the machines at the west end."""
    edge, rear = -0.3, DEPTH + 0.9
    low, far = EAVES + 0.25, BACK_EAVES + 0.35
    plan.face([(0, edge, low), (LENGTH, edge, low), (LENGTH, RIDGE_AT, RIDGE), (0, RIDGE_AT, RIDGE)], ROOF)
    plan.face([(0, RIDGE_AT, RIDGE), (LENGTH, RIDGE_AT, RIDGE), (LENGTH, rear, far), (0, rear, far)], ROOF)
    for u, turned in ((0, True), (LENGTH, False)):
        end = [(u, edge, low), (u, rear, far - 0.35), (u, rear, far), (u, RIDGE_AT, RIDGE)]
        plan.face(end[::-1] if turned else end, TRIM)
    for i in range(1, 27):
        u = i * LENGTH / 27
        for (v0, h0), (v1, h1) in (((edge, low), (RIDGE_AT, RIDGE)), ((RIDGE_AT, RIDGE), (rear, far))):
            plan.face([(u, v0, h0 + 0.02), (u + 0.12, v0, h0 + 0.02), (u + 0.12, v1, h1 + 0.02), (u, v1, h1 + 0.02)], SEAM)
    for row, v in ((0, 5), (1, 13.5)):
        for i in range(5 - row):
            box(plan, (13 + i * 2.4, v, 19.6), (14.1 + i * 2.4, v + 6.5, 20.7), SEAM)
    for v in (4, 11, 19, 26):
        box(plan, (1.5, v, 19.2), (3.6, v + 4.2, 21), ALUMINIUM)


def cladding(wall, start, end, bottom, top, columns):
    """Sheets that catch the sky a little differently, with their joints."""
    chance = Random(columns)
    rows = round((top - bottom) / 1.05)
    width, height = (end - start) / columns, (top - bottom) / rows
    for column in range(columns):
        tones = [chance.choice(SHEETS) for _ in range(rows // 2)]
        for row, tone in enumerate(tones):
            left, low = start + column * width, bottom + (top - bottom) * row / len(tones)
            wall.face([(left, 0, low), (left + width, 0, low), (left + width, 0, low + (top - bottom) / len(tones)), (left, 0, low + (top - bottom) / len(tones))], tone)
        if column:
            panel(wall, rectangle(0.05, top - bottom, start + column * width, bottom), RIB, 0.02)
    for row in range(1, rows):
        strip(wall, start, end, bottom + row * height, 0.05, RIB)


def strip(wall, start, end, v, height, color, reach=0.02):
    panel(wall, [(start, v), (end, v), (end, v + height), (start, v + height)], color, reach)
