"""Museo de Pontevedra: the houses of Castro Monteagudo and García Flórez on Praza da Leña, and the arch that joins them."""
from math import pi

from shapes.facades import DARK_FRAME, DARK_GLASS, RAFTER, balcony, coat_of_arms, column, iron_rail, lettering_strip, rafters, tall_window, window
from shapes.masonry import cornice
from shapes.model import Model
from shapes.outlines import arc, rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, IRON, WOOD, srgb
from shapes.solids import beam, box, prism
from shapes.stonework import arcade, ashlar, chimney, robed_statue, scroll, turned_balustrade
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, opening, panel, pierced_wall
from sites.ground import Ground
from sites.site import Site

CASTRO = [(102.9, -180.6), (105, -180.3), (104.9, -179.8), (118.5, -177.5), (118.7, -184.9), (126.7, -185.2), (126.8, -176.3), (126.2, -169.4), (118.8, -168.1), (111.7, -166.8), (107.8, -167.8), (107.3, -169.7), (101.9, -171.1), (102.2, -172.1), (101.5, -172.1)]
FLOREZ = [(104.3, -186.7), (109.3, -208.5), (119.5, -208.9), (119.1, -187.7), (118.7, -187.2)]
TERRACE = [(102.9, -180.6), (103.4, -183.5), (107.4, -183.3), (107.2, -179.9)]
SITE = Site(x=112, z=-188, references=["9480501NG2998S", "9581001NG2998S"], collision=[CASTRO, FLOREZ, TERRACE])
GROUND = Ground("museo-pontevedra", SITE)

STONE = srgb("b3a68d")
DOOR = srgb("1f2626")


def level(height):
    """From metres above the sea to metres above the foot of the model."""
    return height - GROUND.foot


def side(model, start, end):
    return along(model, SITE.local(*start), SITE.local(*end))


def build():
    museum = Model()
    castro_monteagudo(museum)
    garcia_florez(museum)
    bridge(museum)
    return {"museo-pontevedra": museum}


def volume(museum, points, bottom, top):
    ring = SITE.ring(points)
    prism(museum, ring, level(bottom), level(top), STONE, lid=False)
    return ring


def small_window(wall, u, z, width=0.9, height=1.2, sill=True):
    window(wall, width, height, u, level(z), panes=(3, 4), glass=DARK_GLASS, frame=DARK_FRAME, border=0.16, reach=0.07, sill=sill)


def eaves(museum, points, height, pitch, overhang, wood=True):
    ring = SITE.ring(points)
    cornice(museum, ring, level(height) - 0.65, 0.5, 0.28, GRANITE_LIGHT)
    pitched_roof(museum, ring, level(height), pitch, overhang=overhang, soffit=RAFTER if wood else GRANITE_LIGHT)
    return ring


# Castro Monteagudo


def castro_monteagudo(museum):
    front = [(101.5, -172.1), (102.9, -180.6), (118.5, -177.6), (118.7, -171)]
    volume(museum, front, 11, 20.9)
    eaves(museum, front, 20.9, 0.36, 0.95)
    house_front(museum)
    loggia(museum)
    east = [(118.7, -176.3), (126.8, -176.3), (126.2, -169.4), (118.8, -168.1)]
    volume(museum, east, 12, 23.8)
    eaves(museum, east, 23.8, 0.36, 0.9)
    north = [(118.5, -176), (118.7, -184.9), (126.7, -185.2), (126.8, -176)]
    volume(museum, north, 10.5, 19.6)
    eaves(museum, north, 19.6, 0.34, 0.7)
    for start, end, spots, heights in (
        ((118.8, -168.1), (126.2, -169.4), (1.6, 3.8, 6), (16.4, 18.9, 21.6)),
        ((126.2, -169.4), (126.8, -176.3), (2, 5), (16.4, 21.6)),
        ((126.8, -176.3), (126.7, -185.2), (2.4, 6), (14.2, 17)),
        ((118.7, -176.3), (118.8, -168.1), (5, 7), (21.6,)),
        ((126.7, -185.2), (118.7, -184.9), (2.2, 5.6), (14, 17)),
    ):
        wall, length = side(museum, start, end)
        ashlar(wall, 0, length, level(heights[-1]) - 2, level(heights[-1]) + 1.6)
        for u in spots:
            for z in heights:
                small_window(wall, u, z, 1, 1.4)


def house_front(museum):
    wall, length = side(museum, (102.9, -180.6), (101.5, -172.1))
    middle = length / 2
    ashlar(wall, 0, length, level(12), level(20.2))
    threshold = level(13.2)
    for u in (1.55, length - 1.55):
        window(wall, 1.15, 1.65, u, threshold + 1.05, panes=(4, 4), glass=DARK_GLASS, frame=DARK_FRAME, border=0.14, reach=0.04, sill=False)
        tall_window(wall, 1.1, 2.15, u, level(17.95), border=0.24, sill=True)
        for x in (-0.95, 0.95):
            block(wall, rectangle(0.16, 1, u + x, level(19.2)), GRANITE_LIGHT, 0.07)
    opening(wall, rectangle(1.45, 2.75, middle, threshold - 0.1), GRANITE_LIGHT, DOOR, border=0.2, reach=0.08)
    panel(wall, rectangle(0.05, 2.7, middle, threshold - 0.1), GRANITE_DARK, 0.06)
    tall_window(wall, 1.1, 2.95, middle, level(17.15), border=0.24)
    balcony(wall, middle - 1.75, middle + 1.75, level(17.1), depth=1, corbels=2)
    lettering_strip(wall, length - 1.7, level(16.35), 1.35, 0.26, GRANITE_DARK)
    for u in (0.4, length - 0.4):
        block(wall, rectangle(0.3, 1.6, u, level(18.5)), GRANITE_LIGHT, 0.1)
        block(wall, rectangle(0.42, 0.25, u, level(19.6)), GRANITE_LIGHT, 0.13)
    rafters(wall, 0.1, length - 0.1, level(20.4), 0.85)
    north, length = side(museum, (118.5, -177.6), (102.9, -180.6))
    ashlar(north, 0, length, level(13), level(20.2))
    for u in (3, 7, 11.4):
        tall_window(north, 1.1, 2.1, u, level(17.9), border=0.2, sill=True)
    rafters(north, 0.1, length - 0.1, level(20.4), 0.85)


def loggia(museum):
    """The open gallery on the corner, carried on stone scrolls over the slope."""
    strip = [(101.8, -169.4), (101.9, -172.3), (118.7, -172.3), (118.8, -168.1), (111.7, -166.8)]
    roof = SITE.ring(strip)
    pitched_roof(museum, roof, level(19.7), 0.32, overhang=0.7, soffit=RAFTER)
    floor, head = 16.1, 19.55
    closed = [(107.8, -167.82), (107, -170.8), (118.7, -172), (118.8, -168.1), (111.7, -166.8)]
    volume(museum, closed, 12, head)
    inner = [(103, -171.2), (103.2, -172.3), (108, -172.3), (107.2, -170)]
    volume(museum, [(101.75, -171.1), (101.85, -172.3), (108, -172.3), (107.3, -169.7)], 12, floor)
    volume(museum, inner, floor - 0.1, head)
    slab = [(101.8, -169.4), (101.6, -171.4), (107.6, -169.9), (107.8, -167.8)]
    ring = SITE.ring(slab)
    prism(museum, ring, level(floor) - 0.28, level(floor), GRANITE_LIGHT, underside=True)
    prism(museum, ring, level(head) - 0.1, level(head) + 0.12, RAFTER, underside=True)
    south, length = side(museum, (101.8, -169.4), (107.8, -167.8))
    for u in (0.25, 2.05, 3.9):
        column(south, u, 0.25, level(floor), head - floor - 0.1, 0.14)
        bracket(south.at(u, 0), level(floor) - 0.28)
    iron_rail(south, 0.2, length, 0.25, level(floor))
    west, reach = side(museum, (101.7, -171.3), (101.8, -169.4))
    iron_rail(west, 0, reach - 0.2, 0.2, level(floor))
    window(side(museum, (103, -171.2), (107.2, -170.05))[0], 0.8, 1.35, 2.5, level(17), panes=(2, 4), glass=DARK_GLASS, frame=DARK_FRAME, border=0.12, sill=False)
    wall, length = side(museum, (107.8, -167.82), (111.7, -166.8))
    ashlar(wall, 0, length, level(13.5), level(19.5))
    small_window(wall, 2.2, 17.2)
    wall, length = side(museum, (111.7, -166.8), (118.8, -168.1))
    ashlar(wall, 0, length, level(14), level(19.5))
    for u in (1.4, 3.6, 5.8):
        small_window(wall, u, 17.2)
    opening(wall, rectangle(1.1, 2.1, 3.6, level(14.85)), GRANITE_LIGHT, DOOR, border=0.15, reach=0.08)


def bracket(wall, top):
    """A double scroll that grows out of the wall behind, 2 m back."""
    back, width = 2, 0.32
    outline = [(0.1, top), (0.1, top - 0.3), (0.35, top - 0.62), (0.75, top - 0.7), (0.95, top - 1.05), (1.35, top - 1.5), (back, top - 1.75), (back, top)]
    for x, turned in ((-width / 2, False), (width / 2, True)):
        points = [(x, y, z) for y, z in outline]
        wall.face(points if turned else points[::-1], STONE)
    for (y0, z0), (y1, z1) in zip(outline, outline[1:-1]):
        wall.face([(-width / 2, y1, z1), (width / 2, y1, z1), (width / 2, y0, z0), (-width / 2, y0, z0)], GRANITE_LIGHT)


# García Flórez

PORCH = 3
SPRING_FLOOR, EAVES = 14.55, 22.5


def garcia_florez(museum):
    ring = volume(museum, FLOREZ, SPRING_FLOOR, EAVES)
    museum.face([(*p, level(SPRING_FLOOR)) for p in reversed(ring)], GRANITE_DARK)
    volume(museum, [(119.5, -208.9), (119.4, -205.9), (118.8, -205.9), (118.9, -208.9)], 9, SPRING_FLOOR)
    behind = [(104.3, -186.7), (108.66, -205.7), (119.4, -205.9), (119.1, -187.7), (118.7, -187.2)]
    volume(museum, behind, 9, SPRING_FLOOR)
    eaves(museum, FLOREZ, EAVES, 0.36, 0.75, wood=False)
    south_end = [(104.3, -186.7), (106.1, -194.5), (119.1, -194.6), (119.1, -187.7), (118.7, -187.2)]
    pitched_roof(museum, SITE.ring(south_end), level(EAVES) + 0.12, 0.37, overhang=1.5, soffit=RAFTER)
    north_front(museum)
    west_side(museum)
    south_side(museum)
    east, length = side(museum, (119.1, -187.7), (119.5, -208.9))
    ashlar(east, 0, length - PORCH, level(12), level(EAVES - 0.7))
    for u in (4, 8, 12, 16):
        for z in (15, 19.2):
            small_window(east, u, z, 1, 1.5)
    x, y = SITE.local(106.9, -193.4)
    chimney(museum, x, y, level(EAVES), level(27), 1.9, 1.2, STONE, turn=-77)


def north_front(museum):
    wall, length = side(museum, (119.5, -208.9), (109.3, -208.5))
    ashlar(wall, 0, length, level(SPRING_FLOOR), level(EAVES - 0.7))
    arcade(wall, [0.55, 3.6, 6.65, length - 0.55], level(9.5), level(SPRING_FLOOR), 0.8, level(13.75), pier=0.72, color=STONE, columns=True)
    for u in (0, length - 0.55):
        box(wall, (u, 0, level(9)), (u + 0.55, 0.8, level(SPRING_FLOOR)), STONE)
    back = wall.at(0, PORCH)
    for u in (2.1, 5.1):
        opening(back, rectangle(1.7, 3, u, level(10.5)), GRANITE_LIGHT, DOOR, border=0.15, reach=0.06)
    for u in (2.1, length / 2, length - 2.1):
        tall_window(wall, 1.2, 2.95, u, level(14.95), border=0.2)
        block(wall, rectangle(2.3, 0.2, u, level(14.6)), GRANITE_LIGHT, 0.2)
        scroll(wall, u - 1.15, level(15.35), 0.55)
        scroll(wall, u + 1.15, level(15.35), 0.55)
    for u in (2.1, length - 2.1):
        tall_window(wall, 1.15, 2.6, u, level(19.05), border=0.16)
    panel(wall, rectangle(1.1, 0.55, length / 2, level(21.1)), DARK_GLASS)
    coat_of_arms(wall, length / 2, level(19.9), 2.9, GRANITE_LIGHT, GRANITE)
    corner_balcony(wall, -0.95, 3.55, level(19))
    corner_balcony(wall, length - 3.55, length + 0.95, level(19))
    for u in (0.35, length - 0.35):
        block(wall, rectangle(0.36, 1.5, u, level(20)), GRANITE_LIGHT, 0.1)
        block(wall, rectangle(0.5, 0.3, u, level(21.1)), GRANITE_LIGHT, 0.14)
        robed_statue(wall, u, 0.3, level(EAVES) + 0.35, 1.7)


def corner_balcony(wall, start, end, z, depth=0.95):
    """One arm of a balcony that turns a corner, on a moulding that swells towards the slab."""
    box(wall, (start, -depth, z - 0.2), (end, 0, z), GRANITE_LIGHT, underside=True)
    for reach, low in ((0.7, 0.42), (0.42, 0.66), (0.2, 0.9)):
        grow = depth - reach
        box(wall, (start + (grow if start < 0 else 0.15), -reach, z - low), (end - (grow if start >= 0 else 0.15), 0, z - low + 0.24), GRANITE, underside=True)
    iron_rail(wall, start + 0.06, end - 0.06, -depth + 0.07, z, spacing=0.2)


def rail_end(wall, u, z, depth=0.95):
    iron_rail(wall.at(u, 0, 0, -90), 0, depth - 0.07, 0, z, spacing=0.2)


def west_side(museum):
    wall, length = side(museum, (109.3, -208.5), (104.3, -186.7))
    ashlar(wall, PORCH, length, level(10.5), level(SPRING_FLOOR))
    ashlar(wall, 0, length, level(SPRING_FLOOR), level(EAVES - 0.7))
    arcade(wall, [0, PORCH + 0.3], level(9.5), level(SPRING_FLOOR), 0.8, level(13.6), pier=0.9, color=STONE)
    tall_window(wall, 1.2, 2.95, 1.75, level(14.95), border=0.2, sill=True)
    tall_window(wall, 1.15, 2.6, 1.75, level(19.05), border=0.16)
    corner_balcony(wall, -0.95, 3.4, level(19))
    rail_end(wall, 3.34, level(19))
    corner_balcony(wall, length - 3.4, length + 0.95, level(19))
    rail_end(wall, length - 3.34, level(19))
    tall_window(wall, 1.15, 2.6, length - 1.7, level(19.05), border=0.16)
    tall_window(wall, 1.05, 2.95, length - 1.7, level(14.9), border=0.18, sill=True)
    for u, z, width, height in (
        (6.2, 12.2, 1.05, 1.3), (8.7, 19.3, 1, 1.5), (9, 16.6, 1, 1.3), (9.1, 14.3, 0.9, 0.6),
        (12.4, 17.6, 1, 1.5), (12.8, 14.3, 1, 1.4), (12.2, 12.4, 0.7, 0.5),
        (17, 19.3, 0.95, 1.2), (17.2, 15.8, 0.9, 1.3),
    ):
        small_window(wall, u, z, width, height, sill=height > 0.7)
    opening(wall, rectangle(0.9, 1.7, 14.6, level(12)), GRANITE_LIGHT, DOOR, border=0.12, reach=0.06)
    coat_of_arms(wall, 3.95, level(13.7), 1.1, GRANITE_DARK, GRANITE)
    for u in (3.7, length - 3.7):
        beam(wall, (u, -0.1, level(11)), (u, -0.1, level(EAVES - 0.3)), 0.12, WOOD, sides=5)


def south_side(museum):
    wall, length = side(museum, (104.3, -186.7), (118.7, -187.2))
    ashlar(wall, 0, length, level(12.4), level(EAVES - 0.7))
    corner_balcony(wall, -0.95, length - 0.1, level(19))
    rail_end(wall, length - 0.16, level(19))
    for u in (3.1, 7.2, 11.3):
        tall_window(wall, 1.15, 2.6, u, level(19.05), border=0.16)
        tall_window(wall, 1.05, 2.2, u + 1.2, level(16.2), border=0.16)
    opening(wall, rectangle(1.05, 2.2, 1.5, level(16.05)), GRANITE_LIGHT, DOOR, border=0.18, reach=0.1)
    for i in range(6):
        u = 0.1 + i * (length - 0.4) / 5
        beam(wall, (u, -0.88, level(19)), (u, -0.88, level(EAVES - 0.4)), 0.05, IRON, caps=False)
    rafters(wall, 0, length, level(EAVES) - 0.6, 1.35)


# The arch


def bridge(museum):
    """A low arch over the passage and the terrace beside it, with one balustrade along both."""
    deck = level(15.95)
    ring = SITE.ring(TERRACE)
    prism(museum, ring, level(11), deck, GRANITE)
    front, length = side(museum, (104.3, -186.9), (103.4, -183.5))
    outline = [(0.1, level(11)), (length, level(11)), *arc((length - 0.1) / 2, 8, 0, pi, (length + 0.1) / 2, level(13.4))]
    outline = [(u, level(13.4) + (z - level(13.4)) * 0.95 if z > level(13.4) else z) for u, z in outline]
    pierced_wall(front, length + 0.1, level(11), deck, 2.6, outline, GRANITE)
    face, length = side(museum, (103.4, -183.5), (102.9, -180.6))
    ashlar(face, 0, length, level(12), deck, srgb("6f6654"))
    for start, end in (((104.4, -186.6), (103.5, -183.5)), ((103.5, -183.5), (103, -180.8))):
        turned_balustrade(museum, SITE.local(*start), SITE.local(*end), deck, 1.05)
    turned_balustrade(museum, SITE.local(107, -183.2), SITE.local(106.9, -186.5), deck, 1.05)
    turned_balustrade(museum, SITE.local(106.9, -180.3), SITE.local(107.2, -183.2), deck, 1.05)
    x, y = SITE.local(103.5, -183.5)
    box(museum.at(x, y, deck), (-0.25, -0.25, 0), (0.25, 0.25, 1.2), GRANITE)
