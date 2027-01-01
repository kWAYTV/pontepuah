"""Hospital Quirónsalud Miguel Domínguez: the dark glass front on Rúa Frei Xoán de Navarrete, the grey panelled one on Rúa Castelao, and the wards between them."""
from random import Random

from shapes.limbs import limb
from shapes.model import Model
from shapes.outlines import edges, rectangle
from shapes.palette import GLASS, IRON, OPENING, WHITE, srgb
from shapes.printed import printed
from shapes.solids import beam, box, ellipsoid, lathe, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, panel, walls
from sites.ground import Ground
from sites.site import Site
from sites.walkway import plan_of, solid

# Each front has its own plan: u from left to right as seen from its street, v into the building.
navarrete = plan_of((168.6, 182.0), (177.8, 184.4))
castelao = plan_of((198.5, 127.9), (178.1, 120.4))
NAVARRETE, CASTELAO = 9.5, 21.7

WARDS = [(0, 1.2), (9.5, 1.2), (10.9, 12.3), (11.7, 20.8), (10, 20.9), (13, 34), (2.6, 33.8), (0.5, 12.3)]
WARD_ROOFS = [[(0, 1.2), (9.5, 1.2), (10.9, 12.3), (0.5, 12.3)], [(0.5, 12.3), (10.9, 12.3), (11.7, 20.8), (1.45, 21)], [(1.45, 21), (10, 20.9), (13, 34), (2.6, 33.8)]]
BLOCK = [(0, 1.2), (CASTELAO, 1.2), (23, 26.2), (-0.7, 23.7)]
ATTIC = [(0, 2.6), (CASTELAO, 2.6), (23, 26.2), (-0.7, 23.7)]
ANNEX = [(165.2, 150.9), (177.6, 155.3), (180.1, 148.9), (167.9, 144.5)]

SITE = Site(
    x=183,
    z=152,
    references=["9578005NG2997N", "9578004NG2997N"],
    collision=[solid(navarrete, WARDS), solid(castelao, BLOCK), [list(corner) for corner in ANNEX]],
)
GROUND = Ground("hospital-dominguez", SITE)
SOUTH = GROUND.at(*navarrete(NAVARRETE / 2, -0.5))
NORTH = GROUND.at(*castelao(CASTELAO / 2, -0.5))

INK, TEAL, RED = srgb("54534f"), srgb("0aa5a5"), srgb("e0324b")
ALUMINIUM, STEEL = srgb("d9dadb"), srgb("a9adb0")
SPANDREL, SPANDREL_BLUE = srgb("23272e"), srgb("2b323b")
GRANITE_BLACK, GRANITE_SEAM = srgb("35383d"), srgb("25272b")
RELIEF, RELIEF_DEEP = srgb("d3bfae"), srgb("c2ab99")
PANEL, SEAM = srgb("c4c3c9"), srgb("55555b")
MIRRORS = [srgb("7f8d96"), srgb("94a2aa"), srgb("6c787f"), srgb("a7b3b8")]
BROWN_MARBLE, BROWN_DARK = srgb("6f5a4c"), srgb("3a302b")
BEIGE = srgb("c0ab8c")
RENDER = srgb("bdb4a5")
SLATE, SLATE_SHADE = srgb("6b655f"), srgb("625c57")
TILE, TILE_SHADE = srgb("a8654c"), srgb("9b5b45")


def build():
    model = Model()
    south = along(model, SITE.local(*navarrete(0, 0)), SITE.local(*navarrete(10, 0)), SOUTH)[0]
    north = along(model, SITE.local(*castelao(0, 0)), SITE.local(*castelao(10, 0)), NORTH)[0]
    wards(south)
    glass_front(south)
    entrance(south)
    main_block(north)
    panelled_front(north)
    arcade(north)
    walls(model, SITE.ring(ANNEX), 7, RENDER)
    return {"hospital-dominguez": model}


def name(wall, u, v, height, reach):
    """The sign of the hospital: two leaves between the words."""
    u = printed(wall, "Hospital", u, v, height, INK, reach)
    leaf = height * 0.62
    panel(wall, [(u + leaf * a, v + leaf * b) for a, b in ((0.7, -0.35), (0.95, 0.3), (0.85, 1.2), (0.45, 1.75), (0.1, 1.2), (0, 0.55), (0.25, -0.05))], TEAL, reach)
    panel(wall, [(u + leaf * a, v + leaf * b) for a, b in ((1.05, 0.45), (1.3, 0.7), (1.45, 1.2), (1.35, 1.55), (1.1, 1.25), (1.0, 0.85))], RED, reach)
    u = printed(wall, "quirón", u + leaf * 1.65, v, height, INK, reach) - height * 0.36
    u = printed(wall, "salud", u, v, height, TEAL, reach)
    return printed(wall, "Miguel Domínguez", u, v, height, INK, reach)


# Rúa Frei Xoán de Navarrete

CANOPY = 3.45
GLASS_FOOT = 4.3
ROWS = ((0.95, False), (0.75, False), (1.35, True)) * 3 + ((1.0, False),)
EAVES = GLASS_FOOT + sum(height for height, _ in ROWS) + 0.45


def wards(south):
    walls(south, WARDS, EAVES - 0.3, RENDER, lid=False)
    for ring, colors in zip(WARD_ROOFS, ((TILE, TILE_SHADE), (SLATE, SLATE_SHADE), (SLATE, SLATE_SHADE))):
        pitched_roof(south, ring, EAVES - 0.3, 0.3, overhang=0.1, colors=colors)
    for start, end in ((WARDS[1], WARDS[2]), (WARDS[2], WARDS[3]), (WARDS[4], WARDS[5]), (WARDS[6], WARDS[7]), (WARDS[7], WARDS[0])):
        plain_windows(*along(south, start, end), range(4), 1.4)


def plain_windows(wall, length, floors, first):
    """The sides nobody has photographed."""
    count = max(1, round(length / 3.4))
    for floor in floors:
        for i in range(count):
            u, v = length * (i + 0.5) / count, first + floor * 3.1
            panel(wall, rectangle(1.5, 1.35, u, v), WHITE, 0.03)
            for side in (-1, 1):
                panel(wall, rectangle(0.64, 1.2, u + side * 0.35, v + 0.07), GLASS, 0.05)


def glass_front(south):
    """Eight columns of dark panes; the third and the sixth have no windows."""
    top = EAVES
    box(south, (0, 0, GLASS_FOOT - 0.5), (NAVARRETE, 1.3, top), ALUMINIUM, underside=True)
    box(south, (-0.08, -0.12, top), (NAVARRETE + 0.08, 1.4, top + 0.12), ALUMINIUM, underside=True)
    column = (NAVARRETE - 0.4) / 8
    chance = Random(4)
    v = GLASS_FOOT
    for height, opens in ROWS:
        for i in range(8):
            u = 0.2 + column * (i + 0.5)
            if opens and i not in (2, 5):
                panel(south, rectangle(column - 0.06, height - 0.06, u, v + 0.03), WHITE, 0.07)
                panel(south, rectangle(column - 0.24, height - 0.24, u, v + 0.12), GLASS, 0.09)
                blind = chance.choice((0, 0, 0.3, 0.5)) * (height - 0.24)
                if blind:
                    panel(south, rectangle(column - 0.24, blind, u, v + height - 0.12 - blind), srgb("8fa39f"), 0.1)
            else:
                panel(south, rectangle(column - 0.08, height - 0.07, u, v + 0.035), chance.choice((SPANDREL, SPANDREL_BLUE)), 0.02)
        v += height
    for i in range(8):
        for k in range(2):
            panel(south, rectangle(column - 0.08, 0.12, 0.2 + column * (i + 0.5), v + 0.06 + k * 0.19), SPANDREL, 0.02)
    for i in range(9):
        u = 0.2 + column * i
        box(south, (u - 0.04, -0.11, GLASS_FOOT), (u + 0.04, 0, top), ALUMINIUM)


def entrance(south):
    """Under the canopy: black granite with a carved relief, the stairs, a steel column and the shutter of the garage."""
    box(south, (-1.3, -1.7, CANOPY), (NAVARRETE + 0.15, 1.2, CANOPY + 0.95), WHITE, underside=True)
    name(south.at(0, -1.7), 0, CANOPY + 0.32, 0.38, 0.02)
    back = south.at(0, 1.2)
    panel(back, rectangle(3.3, CANOPY, 1.65, 0), GRANITE_BLACK, 0.03)
    for i in range(1, 3):
        panel(back, rectangle(3.3, 0.015, 1.65, i * 1.15), GRANITE_SEAM, 0.04)
    relief(back, 2.3, 0.45)
    box(south, (3.25, 0.2, -1), (3.45, 1.2, CANOPY), GRANITE_BLACK)
    plate = along(south, (3.45, 0.2), (3.45, 1.2))[0]
    panel(plate, rectangle(0.9, 0.95, 0.5, 1.75), WHITE, 0.03)
    panel(back, rectangle(3, CANOPY, 4.95, 0), OPENING, 0.03)
    for i in range(6):
        box(back, (3.45, -0.95 + i * 0.16, i * 0.17 - 0.4), (6.4, 0, (i + 1) * 0.17), srgb("4b4e52"))
    panel(back, rectangle(1.9, 2.2, 5, 1.02), IRON, 0.05)
    for side in (-1, 1):
        panel(back, rectangle(0.88, 2.1, 5 + side * 0.46, 1.04), GLASS, 0.07)
        panel(back, rectangle(0.05, 0.6, 5 + side * 0.08, 1.7), STEEL, 0.09)
    beam(south, (3.9, 0.3, 1), (3.9, 1.1, 2), 0.05, STEEL)
    lathe(south.at(6.15, -0.75), [(0.26, -0.5), (0.26, CANOPY)], 18, STEEL)
    box(south, (6.45, 0.1, -1), (6.85, 1.2, 2.75), BROWN_MARBLE)
    panel(back, rectangle(2.1, 0.72, 7.9, 2.73), srgb("b9b6ae"), 0.03)
    panel(back, rectangle(2.1, 2.73, 7.9, 0), STEEL, 0.03)
    for i in range(1, 22):
        panel(back, rectangle(2.1, 0.03, 7.9, i * 0.124), srgb("7d8184"), 0.04)
    box(south, (8.95, -0.1, -1), (NAVARRETE, 1.2, CANOPY), GRANITE_BLACK)


def relief(wall, u, v):
    """The healing of a patient, carved by Lucas Míguez on four slabs of pale stone."""
    for i in range(4):
        box(wall, (u - 0.35, -0.09, v + i * 0.62), (u + 0.35, 0, v + i * 0.62 + 0.61), RELIEF, underside=True)
    plate = wall.at(u, -0.09, v)
    figures = (((-0.1, 2.28), (0.1, 0.09)), ((-0.12, 1.9), (0.06, 0.42)), ((0.2, 2.05), (0.09, 0.12)), ((0.17, 1.6), (0.11, 0.36)), ((0.06, 1.2), (0.06, 0.34)), ((0.17, 0.98), (0.09, 0.11)), ((0.15, 0.55), (0.15, 0.36)), ((-0.05, 0.2), (0.24, 0.11)))
    for (x, z), (wide, tall) in figures:
        ellipsoid(plate, (x, 0, z), (wide, 0.045, tall), RELIEF_DEEP, rings=6, sides=10)
    limb(plate, [((-0.24, 0, 1.45), 0.02, 0.02), ((0, 0, 1.6), 0.03, 0.03), ((-0.24, 0, 1.78), 0.03, 0.03), ((0.02, 0, 1.98), 0.03, 0.03), ((-0.2, 0, 2.2), 0.03, 0.03)], RELIEF_DEEP, sides=6)


# Rúa Castelao

SOFFIT = 3.45
STOREY = 3.1
FIRST_WINDOWS = 5.1
PARAPET = 17.0
MODULE = 6.0
# The panes of a module, from left to right; the fourth one is blind in the last module.
PANES = 6


def main_block(north):
    walls(north, BLOCK, 16.2, RENDER)
    prism(north, ATTIC, 16.2, 19.6, BEIGE, lid=False)
    pitched_roof(north, ATTIC, 19.6, 0.5, overhang=0.15, colors=(SLATE, SLATE_SHADE), height=4.6)
    front, length = along(north, ATTIC[0], ATTIC[1])
    for i in range(1, 9):
        panel(front, rectangle(length, 0.02, length / 2, 16.2 + i * 0.38), srgb("a8947a"), 0.01)
    for i in range(6):
        u = length * (i + 0.5) / 6
        panel(front, rectangle(1.9, 1.35, u, 17.5), WHITE, 0.04)
        for side in (-1, 1):
            panel(front, rectangle(0.84, 1.2, u + side * 0.45, 17.57), GLASS, 0.06)
    for start, end in edges(BLOCK)[1:]:
        plain_windows(*along(north, start, end), range(3, 6), 1.5)


def panelled_front(north):
    """Four bands of mirrored windows between panels of grey metal."""
    box(north, (0, 0, SOFFIT), (CASTELAO, 1.3, PARAPET), PANEL, underside=True)
    joints = [CASTELAO - MODULE * i for i in range(1, 4)]
    for floor in range(4):
        foot = FIRST_WINDOWS + floor * STOREY
        for k in range(4):
            line = foot + 1.35 + (STOREY - 1.35) * k / 3
            if line < PARAPET - 0.2:
                panel(north, rectangle(CASTELAO, 0.03, CASTELAO / 2, line), SEAM, 0.01)
        window_band(north, foot, Random(floor))
    for v in (SOFFIT + 0.55, SOFFIT + 1.1):
        panel(north, rectangle(CASTELAO, 0.03, CASTELAO / 2, v), SEAM, 0.01)
    for u in joints:
        panel(north, rectangle(0.04, PARAPET - SOFFIT, u, SOFFIT), SEAM, 0.03)
    for u in (1.6, 6.2, 11.4, 14.2, 17.2):
        panel(north, rectangle(1.1, 0.3, u, PARAPET - 0.75), ALUMINIUM, 0.02)
        for k in range(4):
            panel(north, rectangle(1, 0.035, u, PARAPET - 0.71 + k * 0.065), IRON, 0.03)
    for v in (PARAPET + 0.45, PARAPET + 0.9):
        beam(north, (0, 0.15, v), (CASTELAO, 0.15, v), 0.04, WHITE, caps=False)
    for i in range(12):
        u = CASTELAO * i / 11
        beam(north, (u, 0.15, PARAPET), (u, 0.15, PARAPET + 0.9), 0.045, WHITE, caps=False)
    sign = north.at(10.4, -0.16)
    box(sign, (0, 0, SOFFIT + 0.3), (10.1, 0.16, SOFFIT + 1.15), WHITE, underside=True)
    name(sign, 0.75, SOFFIT + 0.57, 0.37, 0.02)


def window_band(north, foot, chance):
    panel(north, rectangle(CASTELAO, 1.35, CASTELAO / 2, foot), SEAM, 0.015)
    count = round(CASTELAO / MODULE * PANES)
    width = CASTELAO / count
    for i in range(count):
        blind = i == count - 3
        u = width * (i + 0.5)
        panel(north, rectangle(width - 0.03, 1.31, u, foot + 0.02), PANEL if blind else chance.choice(MIRRORS), 0.03)


def arcade(north):
    """Recessed behind pillars of polished brown marble: windows, the way in to the surgeries, the stairs and the ambulance passage."""
    back = north.at(0, 1.2)
    panel(back, rectangle(CASTELAO, SOFFIT, CASTELAO / 2, 0), BROWN_DARK, 0.02)
    for low, high in ((0.6, 3.4), (4.4, 8.6), (9.8, 12.2)):
        middle, width = (low + high) / 2, high - low
        panel(back, rectangle(width, 1.05, middle, 2.1), GLASS, 0.05)
        panel(back, rectangle(width, 0.25, middle, 1.85), STEEL, 0.05)
        for i in range(3):
            panel(back, rectangle(0.05, 0.16, low + width * (i + 0.5) / 3, 2.9), srgb("f4e7c0"), 0.07)
    for low, high in ((0.5, 3.5), (4.3, 8.7), (9.75, 12.25), (13, 13.7)):
        handrail(north, low, high)
    panel(back, rectangle(2, SOFFIT, 13.9, 0), OPENING, 0.04)
    panel(back, rectangle(1.9, 0.95, 13.95, 1.3), srgb("12764f"), 0.3)
    printed(back, "Consultas", 13.2, 1.88, 0.2, WHITE, 0.32)
    printed(back, "Externas", 13.25, 1.5, 0.2, WHITE, 0.32)
    panel(back, rectangle(1.6, SOFFIT, 17.15, 0), OPENING, 0.04)
    for i in range(7):
        box(back, (16.35, -1.1 + i * 0.15, i * 0.17 - 0.4), (17.95, 0, (i + 1) * 0.17), srgb("5b4a40"))
    beam(north, (17.8, 0.2, 0.9), (17.8, 1.1, 2), 0.05, STEEL)
    passage(back)
    for u, width in ((0.3, 0.5), (3.9, 0.7), (9.25, 0.9), (12.6, 0.6), (15, 0.35), (16, 0.7), (18.15, 0.35), (21.5, 0.4)):
        box(north, (u - width / 2, 0.05, -1), (u + width / 2, 1.2, SOFFIT), BROWN_MARBLE)


def passage(back):
    panel(back, rectangle(2.9, 2.9, 19.8, 0), srgb("5e3d29"), 0.04)
    panel(back, rectangle(1.9, 2.6, 19.9, 0), srgb("86573a"), 0.05)
    panel(back, rectangle(0.9, 2.1, 19.9, 0), srgb("49301f"), 0.06)
    panel(back, rectangle(0.25, 0.06, 19.8, 2.75), srgb("fff3cf"), 0.07)


def handrail(north, low, high):
    for k in range(5):
        beam(north, (low, 0.3, 0.2 + k * 0.18), (high, 0.3, 0.2 + k * 0.18), 0.05 if k == 4 else 0.03, STEEL, caps=False)
    count = max(1, round((high - low) / 1.1))
    for i in range(count + 1):
        u = low + (high - low) * i / count
        beam(north, (u, 0.3, -0.3), (u, 0.3, 0.92), 0.05, STEEL, caps=False)
