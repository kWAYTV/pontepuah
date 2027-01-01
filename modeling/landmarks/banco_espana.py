"""The old Banco de España on Rúa Michelena: three storeys of granite and white plaster on a street corner, and an attic."""
from shapes.facades import corbel, sash_window, segmental_arch
from shapes.balusters import flat_balustrade
from shapes.model import Model
from shapes.outlines import anticlockwise, grow, rectangle, round_arch
from shapes.palette import GRANITE_DARK, GRANITE_LIGHT, WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.walls import along, block, opening, panel
from sites.site import Site
from sites.walkway import plan_of, solid

WEST, CORNER = (-134.6, -54), (-119, -44.4)
# From the west end of the Michelena front: u along it, v into the building.
OUTLINE = [(0, 0), (17.5, 0), (18.5, 0.9), (24.2, 27.5), (4.9, 30.6)]
FOOT = -4.5
PLINTH, FIRST, SECOND, CORNICE, ATTIC = 1.3, 5.7, 9.5, 12.7, 15.9
STONE = srgb("b9ae98")
PLASTER = srgb("e9e7e1")
GLASS = srgb("5d7078")
ROOF = srgb("8a867e")

world = plan_of(WEST, CORNER)
SITE = Site(x=-119, z=-42, references=["9280016NG2998S"], collision=[solid(world, OUTLINE)])


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*WEST), SITE.local(*CORNER), 0.05)
    ring = anticlockwise(OUTLINE)
    prism(plan, ring, FOOT, CORNICE, STONE, lid=False)
    prism(plan, grow(ring, -0.35), CORNICE, ATTIC, STONE, lid=False)
    for reach, low, high, color in ((0.14, FOOT, PLINTH, STONE), (0.22, PLINTH, PLINTH + 0.16, GRANITE_LIGHT), (0.12, FIRST - 0.35, FIRST + 0.55, STONE), (0.22, FIRST + 0.55, FIRST + 0.7, GRANITE_LIGHT), (0.16, SECOND + 0.1, SECOND + 0.24, GRANITE_LIGHT), (0.12, CORNICE - 0.5, CORNICE, STONE), (0.65, CORNICE, CORNICE + 0.3, GRANITE_LIGHT), (-0.15, ATTIC, ATTIC + 0.3, GRANITE_LIGHT)):
        prism(plan, grow(ring, reach), low, high, color, underside=True)
    plan.face([(*p, ATTIC + 0.32) for p in grow(ring, -0.6)], ROOF)
    michelena(plan)
    side_street(*along(plan, OUTLINE[2], OUTLINE[3]))
    back(*along(plan, OUTLINE[3], OUTLINE[4]))
    return {"banco-espana": model}


def plaster(wall, left, right):
    """White fields between the stone strips of the two upper storeys."""
    if right - left > 0.25:
        for low, high in ((FIRST + 0.75, SECOND + 0.05), (SECOND + 0.3, CORNICE - 0.55)):
            panel(wall, rectangle(right - left, high - low, (left + right) / 2, low), PLASTER, 0.02)


def carved_window(wall, u, sill, height, width=1.35):
    """Segmental, with carved ears at the top and a wide keystone."""
    panel(wall, rectangle(width + 0.8, height + 0.95, u, sill - 0.3), STONE, 0.05)
    at = wall.at(0, -0.05)
    sash_window(at, segmental_arch(width, height, 0.2, u, sill, 4), (2, 1), WHITE, GLASS, bar=0.09, border=0.1)
    panel(at, rectangle(width - 0.1, 0.09, u, sill + height * 0.74), WHITE, 0.07)
    for side in (-1, 1):
        block(at, rectangle(0.2, 0.75, u + side * (width / 2 + 0.28), sill + height - 0.15), GRANITE_LIGHT, 0.09)
    block(at, [(u - 0.2, sill + height), (u + 0.2, sill + height), (u + 0.32, sill + height + 0.5), (u - 0.32, sill + height + 0.5)], GRANITE_LIGHT, 0.12)
    block(at, rectangle(width + 0.7, 0.16, u, sill - 0.2), GRANITE_LIGHT, 0.2)


def column_of_windows(wall, u, ground=True, width=1.35):
    if ground:
        carved_window(wall, u, 1.85, 2.9, width)
    carved_window(wall, u, FIRST + 1, 2.15, width)
    carved_window(wall, u, SECOND + 0.75, 1.65, width * 0.9)
    attic_window(wall, u)


def attic_window(wall, u, width=1.05):
    sash_window(wall.at(0, 0.35), rectangle(width, 1.55, u, CORNICE + 0.85), (2, 1), WHITE, GLASS, border=0.18, stone=GRANITE_LIGHT)


def cellar(wall, u, low=0.25):
    panel(wall, rectangle(1, 0.6, u, low), srgb("20282a"), 0.16)


def michelena(wall):
    """Stone below and plaster above, with the door to the left under its balcony."""
    for left, right in ((3.1, 3.5), (7, 8.3), (10.6, 12.9), (15.2, 16.6)):
        plaster(wall, left, right)
    for u in (9.45, 14.05):
        column_of_windows(wall, u)
        cellar(wall, u)
    for x in (1.45, 2.35):
        for sill, height in ((FIRST + 1, 2), (SECOND + 0.75, 1.6)):
            sash_window(wall, segmental_arch(0.6, height, 0.12, x, sill, 3), (1, 2), WHITE, GLASS, border=0.16)
        attic_window(wall, x, 0.6)
    carved_window(wall, 1.9, 1.85, 2.7, 0.95)
    cellar(wall, 1.9)
    door = 5.3
    carved_window(wall, door, SECOND + 0.75, 1.65)
    attic_window(wall, door)
    box(wall, (door - 1.5, -0.24, FOOT), (door + 1.5, 0, FIRST - 0.35), STONE)
    porch = wall.at(0, -0.24)
    opening(porch, round_arch(1.75, 4.1, door, 0.05), GRANITE_LIGHT, srgb("d9d6cd"), border=0.45, reach=0.16)
    panel(porch, rectangle(1.55, 2.7, door, 0.1), srgb("b9b3a6"), 0.07)
    panel(porch, rectangle(0.06, 2.7, door, 0.1), GRANITE_DARK, 0.08)
    for u in (door - 1.35, door + 1.35):
        corbel(wall, u, FIRST + 0.1, 0.95, GRANITE_LIGHT, 0.45, 1.3)
        corbel(wall, u, FIRST + 3.75, 0.5, GRANITE_LIGHT, 0.3, 0.7)
    box(wall, (door - 1.75, -1.15, FIRST + 0.1), (door + 1.75, 0, FIRST + 0.35), GRANITE_LIGHT, underside=True)
    flat_balustrade(wall, door - 1.7, door + 1.7, -1, FIRST + 0.35, 0.95, 0.27)
    for u in (door - 1.65, door + 1.65):
        box(wall, (u - 0.1, -1, FIRST + 0.35), (u + 0.1, 0, FIRST + 1.3), GRANITE_LIGHT)
    sash_window(wall, rectangle(1.3, 2.75, door, FIRST + 0.5), (2, 2), WHITE, GLASS, border=0.3)
    box(wall, (door - 1.65, -0.6, FIRST + 3.75), (door + 1.65, 0, FIRST + 3.95), GRANITE_LIGHT, underside=True)
    for u, stripes in ((door - 0.9, ("e8ecee", "7fa9d0", "e8ecee")), (door, ("a93328", "d9a92e", "a93328")), (door + 0.9, ("2f4a8c",) * 3)):
        flag(wall, u, stripes)


def flag(wall, u, stripes):
    low = FIRST + 1
    beam(wall, (u, -1, low), (u, -1.9, low + 2), 0.05, WHITE, sides=5)
    for i, color in enumerate(stripes):
        left = u + 0.03 + i * 0.2
        cloth = [(left, -1.75, low + 0.1), (left + 0.2, -1.75, low), (left + 0.2, -1.8, low + 1.45 - i * 0.15), (left, -1.8, low + 1.65 - i * 0.15)]
        wall.face(cloth, srgb(color))
        wall.face(cloth[::-1], srgb(color))


def side_street(wall, length):
    """Rúa Fernández Villaverde: a wide bay at each end, slits, and four bays of plaster that reach the ground floor."""
    ends = (2.9, length - 2.9)
    inner = [length / 2 + (i - 1.5) * 3.7 for i in range(4)]
    for u in (*ends, *inner):
        column_of_windows(wall, u)
        for side in (-1, 1):
            left, right = sorted((u + side * 1.1, u + side * (1.8 if u in inner else 1.9)))
            plaster(wall, left, right)
            panel(wall, rectangle(right - left, FIRST - 2.3, (left + right) / 2, 1.75), PLASTER, 0.02)
        cellar(wall, u, -0.9)
    for u in (5.5, length - 5.5):
        for sill, height in ((2.4, 1.3), (FIRST + 1.3, 1.3), (SECOND + 0.9, 1.2)):
            sash_window(wall, rectangle(0.35, height, u, sill), (1, 1), GRANITE_DARK, GLASS, border=0.1)


def back(wall, length):
    """Plain stone frames on white plaster."""
    panel(wall, rectangle(length - 2.4, FIRST - 2.1, length / 2, 1.7), PLASTER, 0.015)
    for low, high in ((FIRST + 0.75, SECOND + 0.05), (SECOND + 0.3, CORNICE - 0.55)):
        panel(wall, rectangle(length - 2.4, high - low, length / 2, low), PLASTER, 0.015)
    for i in range(5):
        u = length * (i + 0.5) / 5
        for sill, height in ((1.9, 2.8), (FIRST + 1, 2.1), (SECOND + 0.75, 1.6)):
            sash_window(wall, rectangle(1.25, height, u, sill), (2, 2), WHITE, GLASS, border=0.3, stone=STONE)
        attic_window(wall, u)
