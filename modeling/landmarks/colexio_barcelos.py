"""CEIP Plurilingüe Praza de Barcelos: the classrooms of 1980 with the rooster of Barcelos over the door, and the older stone wing with its tower in the street behind."""
from landmarks.barcelos_rooster import rooster
from shapes.facades import iron_rail, sash_window
from shapes.model import Model
from shapes.outlines import rectangle, round_arch
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, WHITE, srgb
from shapes.printed import printed
from shapes.solids import beam, box, lathe, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, panel
from sites.corridor import corridor
from sites.ground import Ground
from sites.site import Site
from sites.walkway import plan_of

SOUTH, NORTH = (248.83, -32.28), (260.12, -53.16)
CLASSROOMS = [SOUTH, NORTH, (246.2, -64.7), (233.39, -41.53)]
ARCADE = [(215.85, -39.36), (243.19, -24.29), (247.39, -32.1), (220.3, -47.2)]
TOWER = [(216.83, -41.53), (223.81, -37.74), (227.35, -44.0), (220.33, -48.15)]
WEST_WING = [(222.56, -46.76), (227.35, -44.22), (236.12, -59.13), (231.02, -61.94)]
PORCH = [(244.45, -25.42), (246.71, -24.23), (249.76, -30.01), (247.5, -31.21)]

WIDTH = 23.7
EAVES, WING_EAVES, TOWER_EAVES = 18.6, 8.1, 12.2
SILLS = (6.9, 10.3, 13.7, 17.05)
BAYS, BAY = (8.7, 13.2, 17.4, 21.4), 3.1
SLOT = (4.75, 6.2, 2.2)
CANOPY = (2.8, 11.3, 2.0)
FENCE = 4.6

RENDER, JOINT, RENDER_SHADE = srgb("a39b8f"), srgb("877f74"), srgb("7f776c")
SHUTTER, GLASS, DARK = srgb("c9c3b4"), srgb("8fa0a8"), srgb("31363a")
SIGN, SIGN_TEXT, STEEL = srgb("7d8891"), srgb("8e1f2b"), srgb("69737a")

SITE = Site(x=246, z=-44, references=["9780011NG2998S"])
GROUND = Ground("colexio-barcelos", SITE)
front_plan = plan_of(SOUTH, NORTH)


def fence_line():
    return [front_plan(u, -FENCE) for u in (-1.2, WIDTH + 0.1)]


SITE.collision = [*([list(point) for point in ring] for ring in (CLASSROOMS, ARCADE, TOWER, WEST_WING, PORCH)), *corridor(fence_line(), 0.25)]


def build():
    model = Model()
    classrooms(model)
    old_wing(model)
    return {"colexio-barcelos": model}


def classrooms(model):
    level = GROUND.at(*front_plan(WIDTH / 2, -0.5))
    wall, length = along(model, SITE.local(*SOUTH), SITE.local(*NORTH), level)
    left, right, depth = SLOT
    for a, b in ((0, left), (right, length)):
        wall.face([(a, 0, -1.5), (b, 0, -1.5), (b, 0, EAVES), (a, 0, EAVES)], RENDER)
    wall.face([(left, 0, -1.5), (left, depth, -1.5), (left, depth, EAVES), (left, 0, EAVES)], RENDER_SHADE)
    wall.face([(right, depth, -1.5), (right, 0, -1.5), (right, 0, EAVES), (right, depth, EAVES)], RENDER_SHADE)
    wall.face([(left, depth, -1.5), (right, depth, -1.5), (right, depth, EAVES), (left, depth, EAVES)], RENDER_SHADE)
    for sill in SILLS:
        panel(wall.at(0, depth), rectangle(0.9, 1.2, (left + right) / 2, sill), DARK, 0.03)
        for v in (sill - 0.16, sill + 1.75):
            for a, b in ((0, left), (right, length)):
                panel(wall, [(a, v), (b, v), (b, v + 0.05), (a, v + 0.05)], JOINT, 0.01)
        for i, u in enumerate(BAYS):
            classroom_window(wall, u, sill, (int(sill) + i) % 3)
    for u in (13.2, 17.4, 21.4):
        sash_window(wall, rectangle(1.15, 2.3, u - 0.5, 1.5), (1, 2), WHITE, DARK)
    entrance(wall)
    fence(wall, level)
    rings = [SITE.local(*point) for point in CLASSROOMS]
    for a, b in ((1, 2), (2, 3), (3, 0)):
        side, width = along(model, rings[a], rings[b], level)
        side.face([(0, 0, -2), (width, 0, -2), (width, 0, EAVES), (0, 0, EAVES)], RENDER)
        if a == 1:
            continue
        for sill in (3.4, *SILLS):
            for i in range(round(width / 5)):
                classroom_window(side, width * (i + 0.5) / round(width / 5), sill, (i + int(sill)) % 3, 2.4)
    pitched_roof(model, rings, level + EAVES, 0.22, overhang=0.55)


def classroom_window(wall, u, sill, blinds, width=BAY):
    """White sliding windows. `blinds` is how many of its halves have the shutter down."""
    panel(wall, rectangle(width, 1.75, u, sill), WHITE, 0.02)
    for side in (-1, 1):
        middle = u + side * width / 4
        if (blinds == 1 and side > 0) or blinds == 2:
            panel(wall, rectangle(width / 2 - 0.1, 1.62, middle, sill + 0.06), SHUTTER, 0.035)
            continue
        panel(wall, rectangle(width / 2 - 0.1, 0.3, middle, sill + 1.38), SHUTTER, 0.035)
        for half in (-1, 1):
            panel(wall, rectangle(width / 4 - 0.1, 1.2, middle + half * width / 8, sill + 0.1), GLASS, 0.035)
    block(wall, rectangle(width + 0.25, 0.09, u, sill - 0.09), WHITE, 0.14)


def entrance(wall):
    """The grey box with the name and the rooster, a glass canopy and the doors."""
    left, right, reach = CANOPY
    middle = (left + right) / 2
    box(wall, (left, -reach, 3.9), (right, 0, 6.05), SIGN, underside=True)
    face = wall.at(0, -reach)
    printed(face, "CEIP PLURILINGÜE", left + 0.75, 5.1, 0.4, SIGN_TEXT, 0.02)
    printed(face, "PRAZA DE BARCELOS", left + 0.7, 4.3, 0.4, SIGN_TEXT, 0.02)
    rooster(face.at(right - 1.45, -0.02, 4.1), 1.72)
    box(wall, (left - 0.3, -reach - 0.5, 3.2), (right - 0.1, 0, 3.28), STEEL, underside=True)
    for i in range(6):
        u = left + (right - left - 0.6) * i / 5
        beam(wall, (u, -reach - 0.45, 3.35), (u, 0, 3.35), 0.07, STEEL)
    panel(wall, [(left + 0.2, 0.1), (right - 0.2, 0.1), (right - 0.2, 3.1), (left + 0.2, 3.1)], DARK, 0.02)
    for i in range(7):
        u = left + 0.25 + (right - left - 0.5) * i / 6
        block(wall, rectangle(0.14, 3.0, u, 0.1), WHITE, 0.08)
    block(wall, [(left + 0.2, 2.35), (right - 0.2, 2.35), (right - 0.2, 2.47), (left + 0.2, 2.47)], WHITE, 0.08)
    for i, colors in enumerate((("2c4a9a",) * 3, ("b2302a", "e0b030", "b2302a"), ("eef1f3", "6ba0d2", "eef1f3"))):
        flag(face, middle - 3.2 + i * 2.1, 6.05, colors)


def flag(face, u, v, colors):
    beam(face, (u, 0.3, v), (u, 0.3, v + 3.1), 0.05, STEEL, sides=5)
    for i, code in enumerate(colors):
        x, wave = u + i * 0.13, 0.25 + 0.05 * (i % 2)
        cloth = [(x, wave, v + 0.95 - 0.1 * i), (x + 0.13, 0.3, v + 0.85 - 0.1 * i), (x + 0.13, 0.3, v + 2.75 - 0.18 * i), (x, wave, v + 2.95 - 0.18 * i)]
        face.face(cloth, srgb(code))
        face.face(cloth[::-1], srgb(code))


def fence(wall, level):
    """Stone posts with balls, iron between them and the double gate in front of the door."""
    posts = (-1.2, 1.9, 5.0, 9.3, 13.2, 16.6, 20.1, WIDTH + 0.1)
    line = wall.at(0, -FENCE)
    grounds = [GROUND.at(*front_plan(u, -FENCE)) - level for u in posts]
    for u, foot in zip(posts, grounds):
        box(line, (u - 0.24, -0.24, foot - 0.6), (u + 0.24, 0.24, foot + 1.85), GRANITE)
        box(line, (u - 0.32, -0.32, foot + 1.85), (u + 0.32, 0.32, foot + 2.0), GRANITE_LIGHT, underside=True)
        lathe(line.at(u, 0, foot + 2.0), [(0.12, 0), (0.1, 0.05), (0.19, 0.15), (0.21, 0.25), (0.17, 0.37), (0, 0.45)], 10, GRANITE)
    for i, (a, b) in enumerate(zip(posts, posts[1:])):
        foot = min(grounds[i], grounds[i + 1])
        if i == 2:
            box(line, (a + 0.24, -0.03, foot + 0.1), (b - 0.24, 0.03, foot + 0.55), STEEL, underside=True)
            iron_rail(line, a + 0.24, b - 0.24, 0, foot + 0.5, height=1.2, spacing=0.15)
            beam(line, ((a + b) / 2, 0, foot), ((a + b) / 2, 0, foot + 1.8), 0.09, DARK)
            continue
        box(line, (a + 0.24, -0.16, foot - 0.6), (b - 0.24, 0.16, foot + 0.45), GRANITE_DARK)
        iron_rail(line, a + 0.24, b - 0.24, 0, foot + 0.45, height=1.2, spacing=0.15)


def old_wing(model):
    """Two floors of stone with an arcade to the street, and a tower where its two arms meet."""
    level = GROUND.at(*ARCADE[0])
    arcade, tower, west, porch = ([SITE.local(*point) for point in ring] for ring in (ARCADE, TOWER, WEST_WING, PORCH))
    for ring, eaves in ((arcade, WING_EAVES), (west, WING_EAVES)):
        prism(model, ring, level - 2, level + eaves, GRANITE, lid=False)
        pitched_roof(model, ring, level + eaves, 0.4, overhang=0.7)
    prism(model, tower, level - 2, level + TOWER_EAVES, GRANITE, lid=False)
    pitched_roof(model, tower, level + TOWER_EAVES, 0.38, overhang=0.9)
    prism(model, porch, level - 2, level + 3.2, GRANITE_LIGHT)
    street, length = along(model, arcade[0], arcade[1], level)
    arcade_front(street, length)
    gable, width = along(model, arcade[3], arcade[0], level)
    stone_windows(gable, width, 1, (4.9,))
    for ring, first, last, count in ((west, 3, 0, 7), (west, 1, 2, 6), (arcade, 2, 3, 7)):
        side, width = along(model, ring[first], ring[last], level)
        stone_windows(side, width, count, (1.3, 4.9))
    for a, b in ((3, 0), (0, 1)):
        side, width = along(model, tower[a], tower[b], level)
        tower_front(side, width)


def arcade_front(wall, length):
    """Nine square openings below and a window over each."""
    count = 9
    block(wall, [(0, 4.05), (length, 4.05), (length, 4.25), (0, 4.25)], GRANITE_LIGHT, 0.12)
    for i in range(count):
        u = length * (i + 0.5) / count
        panel(wall, rectangle(length / count - 0.85, 3.3, u, 0), DARK, 0.03)
        panel(wall, rectangle(1.5, 2.3, u, 0.2), srgb("6b7377"), 0.04)
    stone_windows(wall, length, count, (4.9,))


def stone_windows(wall, length, count, sills):
    for sill in sills:
        for i in range(count):
            u = length * (i + 0.5) / count
            sash_window(wall, rectangle(1.25, 1.9, u, sill), (2, 2), WHITE, GLASS, border=0.2)


def tower_front(wall, width):
    """Three arches side by side under the roof, and two long slits."""
    middle = width / 2
    block(wall, [(0, 9.0), (width, 9.0), (width, 9.2), (0, 9.2)], GRANITE_LIGHT, 0.14)
    for side in (-1, 0, 1):
        panel(wall, round_arch(1.2, 2.15, middle + side * 1.25, 9.55), GRANITE_LIGHT, 0.04)
        panel(wall, round_arch(0.9, 1.95, middle + side * 1.25, 9.6), GLASS, 0.06)
        panel(wall, rectangle(0.06, 1.9, middle + side * 1.25, 9.6), WHITE, 0.07)
    for side in (-0.45, 0.45):
        for sill, height in ((1.4, 2.5), (5.0, 3.2)):
            panel(wall, rectangle(0.42, height, middle + side, sill), DARK, 0.04)
