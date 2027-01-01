"""Edificio administrativo da Deputación, the old teachers' school: red brick framed in granite, beside the Alameda."""
from shapes.facades import coat_of_arms, corbel, ledge, quoins, sash_window, segmental_arch
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import GRANITE_DARK, GRANITE_LIGHT, WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.walls import along, block, panel
from sites.site import Site
from sites.walkway import plan_of, solid

EAST, WEST = (-376.4, 111.2), (-394.6, 127.3)
WIDTH, DEPTH = 24.3, 35.1
FOOT = -3
PLINTH, FIRST, CORNICE, ATTIC = 1.9, 6.3, 11.1, 14.3
LEVEL = -0.2
BRICK = srgb("bd7a63")
STONE = srgb("a39c8c")
GLASS = srgb("7f9aa8")
ROOF = srgb("8a867e")
TRIPLE = (-1.65, 0, 1.65)

world = plan_of(EAST, WEST)
SITE = Site(x=-376, z=110, references=["8977501NG2987N"], collision=[solid(world, [(0, 0), (WIDTH, 0), (WIDTH, DEPTH), (0, DEPTH)])])


def build():
    model = Model()
    front, _ = along(model, SITE.local(*EAST), SITE.local(*WEST), LEVEL)
    ring = [(0, 0), (WIDTH, 0), (WIDTH, DEPTH), (0, DEPTH)]
    prism(front, ring, FOOT, ATTIC, BRICK, lid=False)
    front.face([(*p, ATTIC + 0.1) for p in ring], ROOF)
    end_front(front, entrance)
    end_front(front.at(WIDTH, DEPTH, 0, 180), garden_door)
    long_front(front.at(WIDTH, 0, 0, 90))
    long_front(front.at(0, DEPTH, 0, -90))
    return {"escola-normal": model}


def bands(wall, length):
    box(wall, (0, -0.16, FOOT), (length, 0, PLINTH), STONE)
    ledge(wall, 0, length, PLINTH, 0.18, 0.24)
    ledge(wall, 0, length, FIRST - 0.35, 0.35, 0.1, STONE)
    ledge(wall, 0, length, FIRST, 0.18, 0.24)
    ledge(wall, 0, length, CORNICE - 0.4, 0.4, 0.12, STONE)
    ledge(wall, 0, length, CORNICE, 0.32, 0.6)
    ledge(wall, 0, length, ATTIC - 0.45, 0.35, 0.1, STONE)
    ledge(wall, 0, length, ATTIC - 0.1, 0.3, 0.34)
    box(wall, (0, -0.1, ATTIC + 0.2), (length, 0.3, ATTIC + 0.6), STONE)
    for u, towards in ((0, 1), (length, -1)):
        for low, high in ((PLINTH + 0.18, FIRST - 0.35), (FIRST + 0.18, CORNICE - 0.4), (CORNICE + 0.32, ATTIC - 0.45)):
            quoins(wall, u, low, high, STONE, towards, long=1.35, short=1.0, reach=0.1)


def strip(wall, u, width=0.7):
    """A granite pilaster from the plinth to the attic."""
    for low, high in ((PLINTH + 0.18, FIRST - 0.35), (FIRST + 0.18, CORNICE - 0.4), (CORNICE + 0.32, ATTIC - 0.45)):
        block(wall, rectangle(width, high - low, u, low), STONE, 0.1)


def bay(wall, u, places):
    """Windows that share one granite frame on every floor: arched below, square above."""
    reach = max(places) + 0.95 if len(places) > 1 else 0.95
    for low, high in ((PLINTH + 0.75, 5.5), (FIRST + 0.75, 10.35), (CORNICE + 0.8, 13.5)):
        panel(wall, rectangle(reach * 2, high - low, u, low), STONE, 0.04)
    block(wall, rectangle(reach * 2 + 0.3, 0.2, u, 10.2), GRANITE_LIGHT, 0.2)
    block(wall, rectangle(reach * 2 + 0.2, 0.18, u, FIRST + 0.62), GRANITE_LIGHT, 0.18)
    block(wall, rectangle(reach * 2 + 0.2, 0.18, u, PLINTH + 0.62), GRANITE_LIGHT, 0.18)
    for x in places:
        panel(wall, rectangle(0.9, 0.55, u + x, 0.55), srgb("22282b"), 0.18)
        light(wall, segmental_arch(1.1, 2.55, 0.2, u + x, PLINTH + 0.85, 4))
        block(wall, [(u + x - 0.16, 5.3), (u + x + 0.16, 5.3), (u + x + 0.24, 5.85), (u + x - 0.24, 5.85)], GRANITE_LIGHT, 0.16)
        light(wall, rectangle(1.15, 2.6, u + x, FIRST + 0.85))
        light(wall, rectangle(1.1, 1.55, u + x, CORNICE + 0.9))


def light(wall, outline):
    wall = wall.at(0, -0.03)
    sash_window(wall, outline, (2, 3), WHITE, GLASS, bar=0.1)


def end_front(wall, middle):
    bands(wall, WIDTH)
    for u in (7.4, WIDTH - 7.4):
        strip(wall, u)
    for u in (4.1, WIDTH - 4.1):
        bay(wall, u, TRIPLE)
    for u in (8.95, WIDTH - 8.95):
        bay(wall, u, (0,))
    middle(wall.at(WIDTH / 2))


def entrance(wall):
    """A stone bay with the door, a balcony on brackets and the arms of the province."""
    half = 1.95
    box(wall, (-half, -0.25, FOOT), (half, 0, CORNICE - 0.1), STONE)
    face = wall.at(0, -0.25)
    sash_window(face, segmental_arch(1.9, 4.1, 0.3, 0, 1.05), (2, 3), WHITE, srgb("d8dad6"), border=0.25, stone=GRANITE_LIGHT)
    panel(face, rectangle(0.8, 2.9, 0.42, 1.1), srgb("2a2c2c"), 0.08)
    for u in (-1.5, 1.5):
        corbel(face, u, FIRST - 0.05, 0.85, GRANITE_LIGHT, 0.5, 0.9)
    box(face, (-half - 0.1, -1.05, FIRST - 0.05), (half + 0.1, 0, FIRST + 0.2), GRANITE_LIGHT, underside=True)
    box(face, (-half, -1, FIRST + 0.2), (half, -0.8, FIRST + 1.1), STONE)
    box(face, (-half - 0.05, -1.05, FIRST + 1.1), (half + 0.05, -0.75, FIRST + 1.22), GRANITE_LIGHT, underside=True)
    for u in range(-3, 4):
        panel(face, rectangle(0.34, 0.5, u * 0.52, FIRST + 0.4), GRANITE_DARK, 1.02)
    light(face, rectangle(1.2, 2.7, 0, FIRST + 0.7))
    for u in (-1.35, 1.35):
        block(face, rectangle(0.55, 3.6, u, FIRST + 0.2), GRANITE_LIGHT, 0.14)
        corbel(face, u, CORNICE - 0.1, 0.5, GRANITE_LIGHT, 0.5, 0.8)
    coat_of_arms(face, 0, FIRST + 4.1, 1.3)
    light(wall, rectangle(1.1, 1.55, 0, CORNICE + 0.9))
    for i in range(6):
        reach = 1.1 + 0.34 * (6 - i)
        box(face, (-1.5 - 0.3 * (5 - i), -reach, FOOT), (1.5 + 0.3 * (5 - i), 0, 0.17 * (i + 1)), GRANITE_LIGHT if i % 2 else STONE)
    flags(face)


def flags(face):
    for u, stripes in ((-4.4, ("e8ecee", "5b87bb", "e8ecee")), (-1.1, ("a93328", "d9a92e", "a93328")), (1.1, ("e8ecee", "7fa9d0", "e8ecee")), (4.4, ("2f4a8c",) * 3)):
        beam(face, (u, -1.1, FIRST + 1.1), (u, -1.5, FIRST + 4.2), 0.06, WHITE, sides=5)
        for i, color in enumerate(stripes):
            left = u + 0.05 + i * 0.28
            cloth = [(left, -1.45, FIRST + 2.3 - i * 0.12), (left + 0.28, -1.5, FIRST + 2.18 - i * 0.12), (left + 0.28, -1.5, FIRST + 3.7 - i * 0.2), (left, -1.45, FIRST + 3.95 - i * 0.2)]
            face.face(cloth, srgb(color))
            face.face(cloth[::-1], srgb(color))


def garden_door(wall):
    """The back repeats the front with a smaller door and a shallow balcony."""
    bay(wall, 0, (0,))
    sash_window(wall.at(0, -0.12), segmental_arch(1.5, 3.3, 0.25, 0, PLINTH + 0.1), (2, 3), WHITE, srgb("d8dad6"), border=0.2)
    box(wall, (-1.3, -0.7, FIRST), (1.3, 0, FIRST + 0.2), GRANITE_LIGHT, underside=True)
    box(wall, (-1.3, -0.7, FIRST + 0.2), (1.3, -0.5, FIRST + 1.05), STONE)
    for i in range(10):
        box(wall, (-1.2, -0.4 - 0.3 * (10 - i), FOOT), (1.2, 0, 0.2 * (i + 1)), STONE)


def long_front(wall):
    bands(wall, DEPTH)
    for u in (DEPTH * 0.27, DEPTH * 0.5, DEPTH * 0.73):
        strip(wall, u)
    for u in (0.15, 0.385, 0.615, 0.85):
        bay(wall, DEPTH * u, TRIPLE)
