"""The house of the Café Moderno in Praza de San Xosé: seven bays with white iron balconies and glazed bow windows."""
from math import cos, pi, sin

from shapes.facades import corbel, glazing, ledge, segmental_arch
from shapes.model import Model
from shapes.outlines import edges, grow, rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, WHITE, WOOD, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, opening, panel
from shapes.white_ironwork import GLASS, IRONWORK, LACE, balcony, bow_window
from sites.ground import Ground
from sites.site import Site

PLAN = [(-112.3, 170.1), (-114.3, 192.8), (-104.8, 193.4), (-104.2, 197.6), (-87.2, 198.6), (-84.6, 172.1), (-95.3, 171.3), (-99.3, 171)]
SITE = Site(x=-100, z=184, references=["9377821NG2997N"], collision=[PLAN])
GROUND = Ground("edificio-moderno", SITE)

FOOT = -2
FIRST, SECOND, CORNICE = 5.1, 9.2, 13
AXES = (-9.75, -6.1, -3.6, 0, 3.6, 6.1, 9.75)
BOWS = (-9.75, 9.75)


def build():
    model = Model()
    base = model.at(0, 0, GROUND.at(-113.5, 181) + 0.1)
    body(base)
    wall, length = along(base, SITE.local(*PLAN[0]), SITE.local(*PLAN[1]))
    front(wall.at(length / 2), length / 2)
    return {"edificio-moderno": model}


def body(base):
    ring = [SITE.local(*p) for p in PLAN]
    prism(base, ring, FOOT, CORNICE, GRANITE)
    roof = [SITE.local(*p) for p in ((-112.5, 170.6), (-114, 192.6), (-87.8, 197.8), (-85.2, 172.4))]
    pitched_roof(base, roof, CORNICE + 0.2, 0.42, overhang=0.1, height=2.4, row=0.8)
    court = base.at(*SITE.local(-97.6, 182), CORNICE + 2.6, 4)
    prism(court, rectangle(6, 5, 0, -2.5), 0, 0.5, WHITE, lid=False)
    pitched_roof(court, rectangle(6, 5, 0, -2.5), 0.5, 0.35, overhang=0.1, colors=(srgb("b9cbd1"), srgb("aebfc6")), row=0.8)
    for start, end in ((1, 2), (3, 4), (4, 5), (7, 0)):
        wall, length = along(base, SITE.local(*PLAN[start]), SITE.local(*PLAN[end]))
        count = max(1, round(length / 3.4))
        for z in (FIRST, SECOND, CORNICE - 0.1):
            ledge(wall, 0, length, z, 0.18, 0.1)
        for i in range(count):
            for v, height in ((1.2, 1.9), (FIRST + 0.9, 2), (SECOND + 0.9, 2)):
                sash(wall, 1.1, height, (i + 0.5) * length / count, v)


def sash(wall, width, height, u, v, panes=(2, 3)):
    outline = rectangle(width, height, u, v)
    panel(wall, outline, GLASS, 0.02)
    glazing(wall, width, height, u, v, panes, IRONWORK, bar=0.08)
    for (a, b), (c, d) in zip(edges(outline), edges(grow(outline, 0.2))):
        wall.face([(x, -0.06, z) for x, z in (c, d, b, a)], GRANITE_LIGHT)


def front(wall, half):
    rustication(wall, half)
    for u in AXES:
        street_door(wall, u)
    for before, after in zip((-half - 0.95, *AXES), (*AXES, half + 0.95)):
        ledge(wall, before + 0.95, after - 0.95, 0, 0.75, 0.1)
    for z, height, reach in ((FIRST - 0.35, 0.35, 0.22), (SECOND - 0.25, 0.25, 0.2), (CORNICE - 0.75, 0.2, 0.12), (CORNICE - 0.1, 0.3, 0.6)):
        ledge(wall, -half, half, z, height, reach)
    for floor, tall in ((FIRST, 2.9), (SECOND, 2.7)):
        for u in AXES:
            if u in BOWS:
                bow_window(wall, u, floor, 1.3 if floor == FIRST else 1.2, tall + 0.35)
            else:
                french_window(wall, u, floor, tall)
        balcony(wall, -7.25, -2.55, floor)
        balcony(wall, -1.15, 1.15, floor)
        balcony(wall, 2.55, 7.25, floor)
    parapet(wall, half)


def rustication(wall, half):
    """Pilaster strips of cushioned blocks between the bays."""
    for u in (-half + 0.45, -7.95, -1.95, 1.95, 7.95, half - 0.45):
        for floor, top in ((0.75, FIRST - 0.35), (FIRST, SECOND - 0.25), (SECOND, CORNICE - 0.75)):
            count = round((top - floor) / 0.55)
            step = (top - floor) / count
            for i in range(count):
                block(wall, rectangle(0.8, step - 0.09, u, floor + i * step + 0.045), GRANITE_LIGHT, 0.08)
        for x in (-0.22, 0.22):
            corbel(wall, u + x, CORNICE - 0.1, 0.42, GRANITE_LIGHT, 0.2, 0.55)


def street_door(wall, u):
    outline = segmental_arch(1.55, 3.75, 0.45, u, 0.05)
    hood = segmental_arch(2.5, 1.35, 0.6, u, 3)
    block(wall, hood, GRANITE_LIGHT, 0.1)
    wall = wall.at(0, -0.1)
    opening(wall, outline, GRANITE_LIGHT, GLASS, border=0.22, reach=0.08)
    block(wall, [(u - 0.17, 3.8), (u + 0.17, 3.8), (u + 0.26, 4.5), (u - 0.26, 4.5)], GRANITE_LIGHT, 0.24)
    leaf = WOOD if u == 0 else IRONWORK
    panel(wall, rectangle(1.55, 0.14, u, 3), leaf, 0.08)
    for i in range(1, 6):
        angle = pi * i / 6
        beam(wall, (u, -0.07, 3.15), (u + 0.7 * cos(angle), -0.07, 3.15 + 0.52 * sin(angle)), 0.04, LACE, sides=3, caps=False)
    for x in (-0.39, 0.39):
        panel(wall, rectangle(0.74, 2.95, u + x, 0.05), leaf, 0.06)
        if u == 0:
            for z in (0.25, 1.15, 2.05):
                panel(wall, rectangle(0.5, 0.75, u + x, z), srgb("6d4a33"), 0.08)
        else:
            panel(wall, rectangle(0.46, 1.7, u + x, 1.05), GLASS, 0.075)


def french_window(wall, u, floor, tall):
    opening(wall, rectangle(1.05, tall, u, floor + 0.05), GRANITE_LIGHT, GLASS, border=0.2, reach=0.1)
    for x in (-0.48, -0.03, 0.03, 0.48):
        panel(wall, rectangle(0.1, tall, u + x, floor + 0.05), IRONWORK, 0.055)
    for z in (0.05, 0.75, tall * 0.76, tall - 0.06):
        panel(wall, rectangle(1.05, 0.1, u, floor + z), IRONWORK, 0.06)
    box(wall, (u - 0.85, -0.26, floor + tall + 0.42), (u + 0.85, 0, floor + tall + 0.56), GRANITE_LIGHT, underside=True)
    block(wall, rectangle(1.2, 0.16, u, floor + tall + 0.24), GRANITE_DARK, 0.05)


def parapet(wall, half):
    """Small battlements with four pinnacles and a crest over the door."""
    z = CORNICE + 0.2
    box(wall, (-half, -0.45, z), (half, 0.1, z + 0.4), GRANITE)
    count = 26
    for i in range(count):
        u = -half + 2 * half * (i + 0.5) / count
        if i % 2 == 0 and abs(u) > 1.3:
            box(wall, (u - 0.36, -0.45, z + 0.4), (u + 0.36, 0.1, z + 0.72), GRANITE)
    for u, tall in ((-half + 0.4, 1.1), (-7.95, 1.1), (-1.95, 1.8), (1.95, 1.8), (7.95, 1.1), (half - 0.4, 1.1)):
        box(wall, (u - 0.28, -0.5, z), (u + 0.28, 0.12, z + 0.8), GRANITE_LIGHT)
        lathe(wall.at(u, -0.19), [(0.36, z + 0.8), (0.2, z + 0.95), (0.24, z + 0.8 + tall * 0.35), (0, z + 0.4 + tall)], 6, GRANITE_LIGHT)
    for middle, size in ((0, 1), (-9.6, 0.7), (9.6, 0.7)):
        crest = [(middle + x * size, z + 0.4 + y * size) for x, y in ((-0.9, 0), (0.9, 0), (0.75, 0.35), (0.35, 0.5), (0.2, 0.85), (-0.2, 0.85), (-0.35, 0.5), (-0.75, 0.35))]
        block(wall.at(0, -0.1), crest, GRANITE_LIGHT, 0.3)
        wall.face([(u, -0.1, v) for u, v in reversed(crest)], GRANITE_LIGHT)
