"""Facultade de Belas Artes, the old San Fernando barracks: a long pink front with a stone centrepiece under a round gable."""
from shapes.balusters import flat_balustrade
from shapes.facades import coat_of_arms, ledge, quoins, sash_window, segmental_arch
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import arc, edges, grow, rectangle, round_arch
from shapes.palette import GRANITE_DARK, GRANITE_LIGHT, srgb
from shapes.solids import box, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, panel
from sites.site import Site
from sites.walkway import plan_of, solid

SOUTH, NORTH = (-370.3, -58.7), (-343.5, -113.8)
# From the south corner: u along the front, v into the building.
LENGTH, WING = 61.3, 12.6
FOOT = -3
PLINTH, FIRST, SECOND, EAVES, TOP = 1.1, 5.1, 9.7, 14.1, 15.2
MIDDLE, HALF, PROUD = LENGTH / 2, 6.7, 0.55
SIDE_BAYS = 6
STONE = srgb("a89a80")
PLINTH_REACH = 0.2
PINK = srgb("e3c1ab")
ORANGE = srgb("dca26f")
TURQUOISE = srgb("6db6c6")
GLASS = srgb("3f5a66")
COURT_GLASS = srgb("9fc0c2")
FLAT_ROOF = srgb("8d8a83")
OUTLINE = [
    (0, 0), (LENGTH, 0), (60.6, 12.8), (56.3, 12.6), (52.7, 95.4), (57, 95.5), (56.7, 103.3), (34.8, 102.7), (34.6, 107.1),
    (2.8, 102), (-7.3, 101.4), (-5.3, 76.7), (-2.4, 30.3), (-0.7, 12.4),
]
NORTH_WING = [(56.3, WING), (52.7, 95.4), (39.5, 95), (42.5, WING)]
SOUTH_WING = [(-0.7, WING), (11, WING), (11.5, 63), (9, 90), (-6.4, 90), (-5.3, 76.7), (-2.4, 30.3)]
WEST_WING = [(-6.4, 90), (52.9, 91), (52.7, 95.4), (57, 95.5), (56.7, 103.3), (34.8, 102.7), (34.6, 107.1), (2.8, 102), (-7.3, 101.4)]
HALL = [(10.9, WING), (42.6, WING), (40.6, 63), (11.4, 63)]
HALL_TOP = 9

world = plan_of(SOUTH, NORTH)
SITE = Site(x=-371, z=-58, references=["8980002NG2988S"], collision=[solid(world, OUTLINE)])


def build():
    model = Model()
    front, _ = along(model, SITE.local(*SOUTH), SITE.local(*NORTH))
    masses(front)
    main_front(front)
    gabled_end(along(front, OUTLINE[1], OUTLINE[2])[0])
    for start, end in ((3, 4), (4, 5), (5, 6), (6, 7), (8, 9), (11, 12)):
        plain_wall(*along(front, OUTLINE[start], OUTLINE[end]))
    courtyard(front)
    return {"facultade-belas-artes": model}


def masses(front):
    for ring in ([(0, 0), (LENGTH, 0), (60.6, 12.8), (-0.7, 12.6)], NORTH_WING, SOUTH_WING, WEST_WING):
        prism(front, ring, FOOT, EAVES, PINK, lid=False)
    for ring in ([(0.5, 0.5), (LENGTH - 0.5, 0.5), (60.2, 12.5), (-0.2, 12.3)], NORTH_WING, [(-0.7, WING), (11, WING), (9, 90), (-6.4, 90)], [(-6.4, 90), (52.9, 91), (52.7, 102), (-7, 101)]):
        pitched_roof(front, ring, EAVES + 0.5, 0.3, overhang=0, row=1.1)
    prism(front, WEST_WING, EAVES, EAVES + 0.45, STONE)
    prism(front, HALL, FOOT, HALL_TOP, COURT_GLASS, lid=False)
    front.face([(u, v, HALL_TOP) for u, v in HALL], FLAT_ROOF)


def main_front(front):
    """Six bays on either side of the centrepiece."""
    pitch = (MIDDLE - HALF) / SIDE_BAYS
    for start, doors in ((0, (0, 3)), (MIDDLE + HALF, (2, 5))):
        wing = front.at(start)
        bands(wing, MIDDLE - HALF)
        for i in range(SIDE_BAYS):
            bay(wing, pitch * (i + 0.5), door=i in doors)
    quoins(front, 0, PLINTH, EAVES, STONE)
    quoins(front, LENGTH, PLINTH, EAVES, STONE, towards=-1)
    centrepiece(front.at(MIDDLE, -PROUD))


def bands(wall, length):
    """Plinth, orange ground floor, string courses and the cornice with its parapet."""
    panel(wall, rectangle(length, FIRST - FOOT, length / 2, FOOT), ORANGE, 0.01)
    box(wall, (0, -0.14, FOOT), (length, 0, PLINTH), STONE)
    ledge(wall, 0, length, PLINTH, 0.14, PLINTH_REACH)
    for z in (FIRST, SECOND):
        ledge(wall, 0, length, z - 0.42, 0.42, 0.1, STONE)
        ledge(wall, 0, length, z, 0.16, 0.22)
    cornice(wall, 0, length)


def cornice(wall, start, end):
    ledge(wall, start, end, EAVES - 0.55, 0.5, 0.12, STONE)
    ledge(wall, start, end, EAVES - 0.05, 0.28, 0.5)
    box(wall, (start, -0.2, EAVES + 0.23), (end, 0.35, TOP), STONE)
    box(wall, (start, -0.32, TOP), (end, 0.45, TOP + 0.16), GRANITE_LIGHT, underside=True)


def bay(wall, u, door=False):
    if door:
        doorway = wall.at(0, -PLINTH_REACH)
        box(wall, (u - 1.05, -PLINTH_REACH, FOOT), (u + 1.05, 0, 4.1), STONE)
        surround(doorway, 1.5, 3.75, u, 0.15)
        sash_window(doorway, segmental_arch(1.5, 3.75, 0.25, u, 0.15, 4), (2, 1), TURQUOISE, TURQUOISE)
        panel(doorway, rectangle(0.05, 3.4, u, 0.15), GLASS, 0.07)
    else:
        arched_window(wall, u, 1.7, 2.2)
    for floor in (FIRST, SECOND):
        arched_window(wall, u, floor + 1.15, 2.3)
        block(wall, rectangle(1.75, 0.72, u, floor + 0.2), STONE, 0.07)
        panel(wall, rectangle(1.15, 0.3, u, floor + 0.4), GRANITE_LIGHT, 0.09)


def arched_window(wall, u, sill, height, width=1.25):
    surround(wall, width, height, u, sill)
    sash_window(wall, segmental_arch(width, height, 0.22, u, sill, 4), (2, 1), TURQUOISE, GLASS)
    panel(wall, rectangle(width - 0.16, 0.08, u, sill + height * 0.72), TURQUOISE, 0.07)
    ledge(wall, u - width / 2 - 0.38, u + width / 2 + 0.38, sill - 0.2, 0.18, 0.2)


def surround(wall, width, height, u, v):
    """Flat stone around an opening, with ears and a keystone."""
    panel(wall, grow(segmental_arch(width, height, 0.22, u, v, 4), 0.28), STONE, 0.03)
    panel(wall, rectangle(width + 1, 0.55, u, v + height - 0.55), STONE, 0.028)
    block(wall, [(u - 0.15, v + height - 0.05), (u + 0.15, v + height - 0.05), (u + 0.24, v + height + 0.42), (u - 0.24, v + height + 0.42)], GRANITE_LIGHT, 0.16)


def centrepiece(wall):
    """Stone bays between pilasters: paired arched windows over the door, and the royal arms above."""
    box(wall, (-HALF, 0, FOOT), (HALF, PROUD + 0.1, EAVES), STONE)
    box(wall, (-HALF, -0.14, FOOT), (HALF, 0, PLINTH), STONE)
    for z in (FIRST, SECOND):
        ledge(wall, -HALF, HALF, z - 0.3, 0.3, 0.2, STONE)
        ledge(wall, -HALF, HALF, z, 0.18, 0.34)
    for u in (-HALF + 0.45, -3, 3, HALF - 0.45):
        for low, high in ((FIRST + 0.18, SECOND - 0.3), (SECOND + 0.18, EAVES - 0.5)):
            box(wall, (u - 0.38, -0.22, low), (u + 0.38, 0, high), STONE)
            box(wall, (u - 0.5, -0.32, high - 0.4), (u + 0.5, 0, high), GRANITE_LIGHT, underside=True)
        box(wall, (u - 0.5, -0.45, EAVES), (u + 0.5, 0.2, TOP + 0.35), GRANITE_LIGHT)
    for floor in (FIRST, SECOND):
        for u in (-4.6, 4.6):
            arched_window(wall, u, floor + 1.15, 2.4)
            flat_balustrade(wall, u - 0.85, u + 0.85, -0.25, floor + 0.18, 0.85, 0.3)
        for u in (-1.15, 1.15):
            outline = round_arch(1.45, 3.05, u, floor + 1.0)
            sash_window(wall, outline, (2, 1), TURQUOISE, GLASS, border=0.3)
            panel(wall, rectangle(1.3, 0.09, u, floor + 3.2), TURQUOISE, 0.07)
            flat_balustrade(wall, u - 0.95, u + 0.95, -0.25, floor + 0.18, 0.85, 0.3)
    doorway = wall.at(0, -PLINTH_REACH)
    box(wall, (-1.65, -PLINTH_REACH, FOOT), (1.65, 0, 4.4), STONE)
    surround(doorway, 2.6, 4, 0, 0.15)
    panel(doorway, segmental_arch(2.6, 4, 0.22, 0, 0.15), srgb("1e2425"), 0.05)
    for side in (-1, 1):
        panel(doorway, rectangle(0.62, 3.6, side * 0.98, 0.15), TURQUOISE, 0.07)
    lettering(wall, "FACULTADE DE", 4.55, 3.3, 0.36, GRANITE_DARK)
    lettering(wall, "BELAS ARTES", 4.55, 2.7, 0.36, GRANITE_DARK)
    cornice(wall, -HALF, HALF)
    round_gable(wall)


def round_gable(wall):
    low = TOP + 0.16
    outer = [(-3.1, low), (3.1, low), (3.1, low + 0.35), *arc(2.55, 12, 0.12, 3.02, 0, low + 0.2), (-3.1, low + 0.35)]
    standing(wall, outer, STONE, 0.2)
    inner = arc(2.1, 12, 0, 3.1416, 0, low + 0.2)
    panel(wall, inner, srgb("93866f"), 0.22)
    coat_of_arms(wall.at(0, -0.2), 0, low + 1.2, 1.7)
    palmette = [(-0.45, low + 2.6), (0.45, low + 2.6), (0.6, low + 3.1), (0.25, low + 3.4), (0, low + 3.95), (-0.25, low + 3.4), (-0.6, low + 3.1)]
    standing(wall, palmette, GRANITE_LIGHT, 0.26)


def standing(wall, outline, color, reach, thickness=0.4):
    """A crest that is seen from both sides."""
    block(wall, outline, color, reach)
    wall.face([(u, thickness, v) for u, v in reversed(outline)], color)
    for a, b in edges(outline):
        wall.face([(a[0], 0, a[1]), (a[0], thickness, a[1]), (b[0], thickness, b[1]), (b[0], 0, b[1])], color)


def gabled_end(wall):
    """The short side on Rúa Xeral Martitegui, with its own stepped gable."""
    length = 12.8
    bands(wall, length)
    quoins(wall, 0, PLINTH, EAVES, STONE)
    quoins(wall, length, PLINTH, EAVES, STONE, towards=-1)
    for u in (2.5, 6.4, 10.3):
        bay(wall, u)
    middle, low = length / 2, TOP + 0.16
    half = [(4.6, 0), (4.6, 0.7), (3.3, 0.7), (3.3, 1.4), (2, 1.4), (1.7, 2.6), (0.9, 3), (0.7, 3.6), (0.3, 3.8)]
    standing(wall, [(middle - 4.6, low), *((middle + u, low + v) for u, v in half), *((middle - u, low + v) for u, v in reversed(half[1:]))], STONE, 0.12)
    sash_window(wall.at(0, -0.1), rectangle(0.9, 1.5, middle, low + 0.5), (2, 1), TURQUOISE, GLASS, border=0.2)
    for u in (0.5, length - 0.5):
        box(wall, (u - 0.35, -0.3, low), (u + 0.35, 0.4, low + 0.9), GRANITE_LIGHT)


def plain_wall(wall, length):
    bands(wall, length)
    count = max(1, round(length / 4))
    for i in range(count):
        bay(wall, length * (i + 0.5) / count)


def courtyard(front):
    """Glass galleries look onto the paved yard."""
    yard = [(11.4, 63), (40.6, 63), (39.5, 91), (9, 90)]
    front.face([(*p, 0.05) for p in yard], srgb("8b867c"))
    for start, end in edges(yard[::-1]):
        wall, length = along(front, start, end)
        bays = round(length / 2.4)
        for i in range(bays):
            for low, high in ((0.6, 4.4), (5, 8.8)):
                panel(wall, rectangle(length / bays - 0.15, high - low, length * (i + 0.5) / bays, low), COURT_GLASS, 0.08)
