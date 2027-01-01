"""Teatro Principal and Liceo Casino: one long granite block with a temple front to the west and a columned bay to the east."""
from math import cos, pi, sin

from shapes.facades import DARK_FRAME, balcony, column, glazing, iron_rail, ledge
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import anticlockwise, arc, circle, edges, grow, rectangle, round_arch
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, OPENING, WOOD, srgb
from shapes.solids import box, lathe, prism
from shapes.stonework import ashlar, scroll
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, opening, panel, pierced_wall
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway

PLAN = [(-178.1, -154.2), (-118.3, -155.9), (-118.2, -175.5), (-178.2, -173.6)]
# The open bay of the Liceo: half its width, how far it stands out, and the steps around it.
BAY, BAY_DEPTH = 3.55, 2.5
STEPS_HALF, STEPS, TREAD, RISER = 7, 6, 0.36, 0.17
LICEO_FLOOR = 14.6 - 0.75


def on_street(u, v):
    """From the middle of the Liceo's bay: u along the front, v towards the street."""
    return -115.8 + v, -166.1 - u


def pier(u):
    return [on_street(u + x, v) for x, v in ((-0.3, 0), (0.3, 0), (0.3, -0.5), (-0.3, -0.5))]


SITE = Site(x=-148, z=-165, references=["9280302NG2998S", "9280301NG2998S"], collision=[PLAN, *[pier(BAY * i / 3) for i in (-3, -1, 1, 3)]])
GROUND = Ground("liceo-teatro", SITE)


def walkways():
    """The Liceo's steps, and the floor under its arches."""
    walkway = Walkway(SITE, on_street, LICEO_FLOOR - GROUND.foot)
    out, foot, low = 0.5 + TREAD, 0.5 + TREAD * STEPS, -RISER * STEPS
    walkway.floor((-BAY - 0.5, -BAY_DEPTH, 0), (BAY + 0.5, -BAY_DEPTH, 0), (BAY + 0.5, 0.5, 0), (-BAY - 0.5, 0.5, 0))
    walkway.floor((-BAY - 0.5, 0.5, 0), (BAY + 0.5, 0.5, 0), (BAY + 0.5, out, -RISER), (-BAY - 0.5, out, -RISER))
    for side in (-1, 1):
        walkway.floor((side * (BAY + 0.5), -BAY_DEPTH, -RISER), (side * STEPS_HALF, -BAY_DEPTH, -RISER), (side * STEPS_HALF, out, -RISER), (side * (BAY + 0.5), out, -RISER))
        walkway.rail((side * STEPS_HALF, -BAY_DEPTH, -RISER), (side * STEPS_HALF, out, -RISER), (side * STEPS_HALF, foot, low))
    walkway.floor((-STEPS_HALF, out, -RISER), (STEPS_HALF, out, -RISER), (STEPS_HALF, foot, low), (-STEPS_HALF, foot, low))


walkways()

FOOT = -4
EAVES, PITCH = 12.6, 0.4
SMOKED = srgb("4a5560")
BLUE_FRAME = srgb("39424f")
CYPRESS = srgb("2f4a2c")


def build():
    model = Model()
    base = model.at(0, 0, 14.6 - GROUND.foot)
    body(base)
    theatre, length = along(base, SITE.local(-178.2, -173.6), SITE.local(-178.1, -154.2))
    theatre_front(theatre.at(length / 2, 0, 0.35), length)
    liceo, _ = along(base, SITE.local(-118.3, -159.2), SITE.local(-118.3, -173.0))
    liceo_front(liceo.at(6.9, 0, LICEO_FLOOR - 14.6))
    return {"liceo-teatro": model}


def body(base):
    west, east = -26.6, 23.5
    ring = [(west, -10.6), (east, -9.45), (east, 10.2), (west, 8.7)]
    prism(base, ring, FOOT, EAVES, GRANITE, lid=False)
    pitched_roof(base, ring, EAVES, PITCH, overhang=0.6, gables=(3,), row=1, wall=GRANITE)
    end = [(22, -9.45), (29.65, -9.2), (29.65, 10.45), (22, 10.25)]
    prism(base, end, FOOT, 9.3, GRANITE, lid=False)
    pitched_roof(base, end, 9.3, PITCH, overhang=0.45, gables=(3,), row=1, wall=GRANITE)
    for wall, length in (along(base, ring[0], ring[1]), along(base, ring[2], ring[3])):
        for z in (4.1, 8.4):
            ledge(wall, 0, length, z, 0.2, 0.1)
        count = 12
        for i in range(count):
            u = (i + 0.5) * length / count
            for z, height in ((1.1, 1.7), (5.1, 2.4), (9.6, 1.5)):
                pane(wall, 1.1, height, u, z, (2, 3), DARK_FRAME, border=0.18)


def pane(wall, width, height, u, v, panes, frame, border=0.2, glass=SMOKED, reach=0.06):
    outline = rectangle(width, height, u, v)
    panel(wall, outline, glass, 0.02)
    glazing(wall, width, height, u, v, panes, frame, bar=0.07)
    for (a, b), (c, d) in zip(edges(outline), edges(grow(outline, border))):
        wall.face([(x, -reach, z) for x, z in (c, d, b, a)], GRANITE_LIGHT)


def theatre_front(wall, length):
    """Five bays between pilasters, under a free-standing gable pierced by a round arch."""
    half, depth = length / 2, 0.8
    box(wall, (-half, 0, FOOT), (half, 3.9, 12.45), GRANITE)
    wall.face([(-half, 0.8, 12.46), (half, 0.8, 12.46), (half, 3.9, 12.46), (-half, 3.9, 12.46)], GRANITE_DARK)
    ashlar(wall, -half, half, 0.1, 12.3, course=0.55, block=1.4)
    bays = [-8, -4, 0, 4, 8]
    for z, height, reach in ((3.85, 0.45, 0.22), (4.55, 0.22, 0.4), (8.65, 0.55, 0.2), (9.2, 0.35, 0.42), (12.3, 0.3, 0.3)):
        ledge(wall, -half, half, z, height, reach)
    for u in (-9.6, -6, -2, 2, 6, 9.6):
        for low, high in ((0, 3.85), (4.77, 8.65)):
            block(wall, rectangle(0.55, high - low, u, low), GRANITE_LIGHT, 0.16)
            box(wall, (u - 0.38, -0.3, high - 0.3), (u + 0.38, 0, high), GRANITE_LIGHT, underside=True)
            box(wall, (u - 0.36, -0.26, low), (u + 0.36, 0, low + 0.25), GRANITE_LIGHT)
        for z in (4.55, 9.2):
            box(wall, (u - 0.42, -0.58, z), (u + 0.42, 0, z + 0.3), GRANITE_LIGHT, underside=True)
    for i, u in enumerate(bays):
        width, height = (2.3, 3.15) if u == 0 else (1.5, 2.5)
        opening(wall, rectangle(width, height, u, 0), GRANITE_LIGHT, OPENING, border=0.22, reach=0.08)
        glazing(wall, width, height, u, 0, (6 if u == 0 else 4, 7), srgb("3a3634"), bar=0.06)
        pane(wall, 1.5, 2.75, u, 5.35, (3, 4), DARK_FRAME, 0.24, reach=0.1)
        box(wall, (u - 1.15, -0.35, 8.3), (u + 1.15, 0, 8.55), GRANITE_LIGHT, underside=True)
        for side in (-1, 1):
            box(wall, (u + side * 1.05 - 0.12, -0.28, 7.75), (u + side * 1.05 + 0.12, 0, 8.3), GRANITE_LIGHT, underside=True)
        if u:
            pane(wall, 0.95, 0.95, u, 10.6, (2, 2), DARK_FRAME, 0.16)
        else:
            pane(wall, 1.1, 2.5, 0, 9.6, (1, 4), DARK_FRAME, 0.16)
    lettering(wall, "TEATRO PRINCIPAL", 0, 4.02, 0.34, reach=0.25)
    gable(wall, half, depth)
    for u in (-6, 6):
        block(wall, rectangle(1, 1.5, u, 1.1), GRANITE_DARK, 0.3)
        panel(wall, rectangle(0.85, 1.3, u, 1.2), srgb("c9c6bb"), 0.31)
    for i in range(3):
        box(wall, (-half, -1.1 - 0.35 * i, FOOT), (half, 0, -0.02 - 0.16 * i), GRANITE_LIGHT)


def gable(wall, half, depth):
    """Two sides of the wall around a half-round opening, with a stone coping."""
    foot, corner, peak, radius = 12.45, 12.5, 16.6, 1.6
    hoop = arc(radius, 12, 0, pi, 0, foot + 0.15)
    right = [(half, foot), (half, corner), (0, peak), *reversed(hoop[:7]), (radius, foot)]
    left = [(-radius, foot), *reversed(hoop[6:]), (0, peak), (-half, corner), (-half, foot)]
    for y, seen in ((0, True), (depth, False)):
        for side in (right, left):
            wall.face([(u, y, v) for u, v in (side if seen else reversed(side))], GRANITE)
    for a, b in zip(hoop, hoop[1:]):
        wall.face([(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], depth, b[1]), (a[0], depth, a[1])], GRANITE_DARK)
    for inner, outer, reach in ((radius, 2.15, 0.1), (2.15, 2.6, 0.2)):
        rings = [arc(r, 14, 0, pi, 0, foot + 0.15) for r in (inner, outer)]
        for (a, b), (c, d) in zip(zip(rings[0], rings[0][1:]), zip(rings[1], rings[1][1:])):
            wall.face([(x, -reach, z) for x, z in (c, d, b, a)], GRANITE_LIGHT)
            wall.face([(c[0], -reach, c[1]), (c[0], 0, c[1]), (d[0], 0, d[1]), (d[0], -reach, d[1])], GRANITE_LIGHT)
            wall.face([(a[0], -reach, a[1]), (b[0], -reach, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], GRANITE_LIGHT)
    for side in (-1, 1):
        low, high = (side * (half + 0.2), corner - 0.17), (0, peak - 0.08)
        slab = [low, high, (high[0], high[1] + 0.32), (low[0], low[1] + 0.32)]
        slab = slab if side < 0 else slab[::-1]
        block(wall, slab, GRANITE_LIGHT, 0.3)
        wall.face([(u, depth + 0.1, v) for u, v in reversed(slab)], GRANITE_LIGHT)
        top = [(low[0], -0.3, low[1] + 0.32), (0, -0.3, high[1] + 0.32), (0, depth + 0.1, high[1] + 0.32), (low[0], depth + 0.1, low[1] + 0.32)]
        wall.face(top if side < 0 else top[::-1], GRANITE_LIGHT)


def liceo_front(wall):
    """A bay of three storeys on columns, between lower wings with curling parapets."""
    wings(wall)
    half, deep = BAY, BAY_DEPTH
    front = wall.at(0, -deep)
    stops = [-half, -half / 3, half / 3, half]
    floor(front, half, deep)
    portico(front, stops, deep)
    band(front, half, deep, 3.9, 4.95)
    gallery(front, stops, deep)
    band(front, half, deep, 8.5, 9.55)
    attic(front, half, deep)


def wings(wall):
    half = 6.95
    box(wall, (-half, 0, FOOT), (half, 1.6, 10.2), GRANITE)
    ashlar(wall, -half, half, 0.2, 10, course=0.5, block=1.2)
    for z, height, reach in ((0.7, 0.15, 0.08), (3.95, 0.7, 0.08), (4.65, 0.2, 0.2), (7.5, 0.25, 0.25), (10, 0.3, 0.3)):
        ledge(wall, -half, half, z, height, reach)
    for side in (-1, 1):
        u = side * 5.5
        pane(wall, 1.1, 1.6, u, 1.25, (1, 2), DARK_FRAME)
        for v, height, crown in ((4.95, 1.65, 6.75), (8, 1.15, 9.25)):
            width = 1.1 if v < 6 else 0.8
            pane(wall, width, height, u, v, (2, 3), DARK_FRAME, border=0.16)
            lunette(wall, u, v + height + 0.18, width / 2)
        balcony(wall, u - 0.85, u + 0.85, 4.92, 0.6, slab=0.16)
        iron_rail(wall, u - 0.45, u + 0.45, -0.1, 7.9, 0.6)
        crest(wall, side)
    for i in range(9):
        for side in (-1, 1):
            u = side * (3.75 + 0.36 * i)
            panel(wall, circle(0.1, 6, u, 4.3), GRANITE_LIGHT, 0.1)


def crest(wall, side):
    """The curling parapet that climbs towards the bay."""
    line = [(6.95, 10.3), (6.95, 10.75), (6.5, 10.85), (6.1, 10.6), (5.6, 10.75), (5.1, 11.15), (4.6, 11.3), (4.2, 11.7), (3.4, 11.95), (3.4, 10.3)]
    shape = [(side * u, v) for u, v in line]
    ring = anticlockwise(shape)
    block(wall.at(0, 0.45), ring, GRANITE, 0.45)
    wall.face([(u, 0.45, v) for u, v in reversed(ring)], GRANITE)
    for u, v, size in ((6.55, 10.68, 0.55), (5.2, 11, 0.5), (4.05, 11.55, 0.55)):
        scroll(wall, side * u, v, size)


def lunette(wall, u, v, radius):
    opening(wall, arc(radius, 8, 0, pi, u, v), GRANITE_LIGHT, SMOKED, border=0.18, reach=0.07)
    for angle in (pi / 4, pi / 2, 3 * pi / 4):
        x, z = cos(angle), sin(angle)
        panel(wall, [(u + 0.03 * z, v - 0.03 * x), (u + radius * x + 0.03 * z, v + radius * z - 0.03 * x), (u + radius * x - 0.03 * z, v + radius * z + 0.03 * x), (u - 0.03 * z, v + 0.03 * x)], DARK_FRAME, 0.05)


def floor(front, half, deep):
    box(front, (-half - 0.5, -0.5, FOOT), (half + 0.5, deep, 0), GRANITE_LIGHT)
    for i in range(1, STEPS + 1):
        reach = 0.5 + TREAD * i
        box(front, (-6.95 - 0.1 * i, -reach, FOOT), (6.95 + 0.1 * i, deep, -RISER * i), GRANITE_LIGHT if i % 2 else GRANITE)


def arches(front, stops, deep, foot, top, crown, clear):
    """Arches on the three open sides of the bay."""
    for left, right in zip(stops, stops[1:]):
        width = right - left
        pierced_wall(front.at(left), width, foot, top, 0.5, round_arch(clear, crown - foot, width / 2, foot, sides=10), GRANITE)
    for u, turn in ((stops[0], -90), (stops[-1], 90)):
        side = front.at(u, deep if turn < 0 else 0, 0, turn)
        pierced_wall(side, deep, foot, top, 0.5, round_arch(min(clear, deep - 0.9), crown - foot - 0.2, deep / 2, foot, sides=10), GRANITE)


def portico(front, stops, deep):
    arches(front, stops, deep, 0, 3.9, 3.35, 1.55)
    for u in stops:
        box(front, (u - 0.42, -0.42, 0), (u + 0.42, 0.42, 0.35), GRANITE_LIGHT)
        column(front, u, -0.08, 0.35, 3.55, 0.27, GRANITE_LIGHT, 12)
    back = front.at(0, deep - 0.02)
    panel(back, rectangle(stops[-1] * 2, 3.9, 0, 0), GRANITE_DARK, 0)
    panel(back, round_arch(1.45, 3.2, 0, 0), OPENING, 0.02)
    panel(back, rectangle(1.4, 2.1, 0, 0), WOOD, 0.04)
    for x in (-0.35, 0.35):
        for z in (0.15, 0.8, 1.45):
            panel(back, rectangle(0.5, 0.5, x, z), srgb("6b4632"), 0.06)
    for left, right in ((0, 1), (2, 3)):
        panel(back, round_arch(1.1, 2.4, (stops[left] + stops[right]) / 2, 0.6), GRANITE, 0.03)
    front.face([(stops[0], 0, 3.85), (stops[0], deep, 3.85), (stops[-1], deep, 3.85), (stops[-1], 0, 3.85)], GRANITE_DARK)


def band(front, half, deep, bottom, top):
    """The heavy entablature that wraps the bay."""
    box(front, (-half - 0.2, -0.25, bottom), (half + 0.2, deep, top - 0.3), GRANITE, underside=True)
    box(front, (-half - 0.55, -0.6, top - 0.3), (half + 0.55, deep, top), GRANITE_LIGHT, underside=True)
    for i in range(18):
        u = -half + 0.2 + (2 * half - 0.4) * i / 17
        box(front, (u - 0.07, -0.45, top - 0.45), (u + 0.07, -0.25, top - 0.3), GRANITE_LIGHT, underside=True)


def gallery(front, stops, deep):
    """The glazed arches of the ballroom, behind an iron balcony."""
    half = stops[-1]
    balcony(front, -half - 0.95, half + 0.95, 5.12, 1, slab=0.17)
    for u, turn in ((-half, -90), (half, 90)):
        side = front.at(u, deep if turn < 0 else 0, 0, turn)
        balcony(side, 0, deep, 5.12, 0.95, slab=0.17)
    arches(front, stops, deep, 5, 8.5, 8.1, 1.65)
    box(front, (-half + 0.1, 0.3, 5), (half - 0.1, deep, 8.5), SMOKED)
    for u in stops:
        column(front, u, -0.05, 5.05, 3.45, 0.2, GRANITE_LIGHT, 10)
    for left, right in zip(stops, stops[1:]):
        glass = front.at((left + right) / 2, 0.27)
        for x in (-0.8, -0.27, 0.27, 0.8):
            panel(glass, rectangle(0.09, 2.3, x, 5), BLUE_FRAME, 0.02)
        for x in (-0.53, 0, 0.53):
            panel(glass, round_arch(0.36, 1.7, x, 5.3), srgb("c9d3d6"), 0.015)
        panel(glass, rectangle(1.65, 0.16, 0, 7.2), BLUE_FRAME, 0.03)
        for angle in range(1, 6):
            x, z = cos(angle * pi / 6), sin(angle * pi / 6)
            panel(glass, [(0.03 * z, 7.3 - 0.03 * x), (0.85 * x + 0.03 * z, 7.3 + 0.85 * z - 0.03 * x), (0.85 * x - 0.03 * z, 7.3 + 0.85 * z + 0.03 * x), (-0.03 * z, 7.3 + 0.03 * x)], BLUE_FRAME, 0.03)
    for u in (-2.9, -1.75, 1.75, 2.9):
        lathe(front.at(u, -0.55), [(0.18, 5.12), (0.22, 5.4), (0.34, 5.5), (0.24, 6.1), (0, 6.75)], 7, CYPRESS)


def attic(front, half, deep):
    """The top storey, its long panel and a tiled pediment."""
    back = deep + 1.4
    box(front, (-half - 0.05, 0.05, 9.55), (half + 0.05, back, 12.2), GRANITE)
    ashlar(front.at(0, 0.05), -half, half, 9.6, 12.1, course=0.5, block=1.2)
    for u in (-2.35, 0, 2.35):
        pane(front.at(0, 0.05), 0.85, 1.1, u, 9.62, (2, 2), DARK_FRAME, border=0.14)
        lunette(front.at(0, 0.05), u, 10.88, 0.42)
    for u, turn in ((-half - 0.05, -90), (half + 0.05, 90)):
        side = front.at(u, back if turn < 0 else 0, 0, turn)
        pane(side, 0.75, 1.1, back - deep / 2 - 0.2 if turn < 0 else deep / 2 + 0.2, 9.62, (2, 2), DARK_FRAME, border=0.14)
    box(front, (-half - 0.3, -0.2, 12.2), (half + 0.3, back, 12.55), GRANITE_LIGHT, underside=True)
    top = 3.05
    box(front, (-top, 0.15, 12.55), (top, back, 14.35), GRANITE)
    block(front.at(0, 0.15), rectangle(5.5, 1.25, 0, 12.85), GRANITE_LIGHT, 0.12)
    for side in (-1, 1):
        scroll(front.at(0, 0.2), side * 3.3, 12.95, 0.75)
        block(front.at(0, 0.3), rectangle(0.5, 1.1, side * 3.2, 12.55), GRANITE, 0.2)
    pediment = [(-top, 14.35), (top, 14.35), (0, 15.85)]
    front.face([(u, 0.15, v) for u, v in pediment], GRANITE)
    opening(front.at(0, 0.15), circle(0.28, 10, 0, 14.95), GRANITE_LIGHT, OPENING, border=0.12, reach=0.08)
    pitched_roof(front, [(-top, 0.15), (top, 0.15), (top, 9.5), (-top, 9.5)], 14.35, 0.5, overhang=0.35, gables=(0, 2), row=0.6, wall=GRANITE)
    for side in (-1, 1):
        low, high = (side * (top + 0.35), 14.1), (0, 15.8)
        strip = [low, high, (0, high[1] + 0.2), (low[0], low[1] + 0.2)]
        block(front.at(0, 0.15), strip if side < 0 else strip[::-1], GRANITE_LIGHT, 0.25)
