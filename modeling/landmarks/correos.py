"""Casa de Correos e Telégrafos: pale stone with a slate mansard, and an open porch under the tower on the corner of Rúa da Oliva."""
from shapes.facades import coat_of_arms, column, ledge, sash_window, segmental_arch
from shapes.lettering import lettering
from shapes.masonry import finial
from shapes.model import Model
from shapes.outlines import edges, grow, rectangle
from shapes.palette import GRANITE_DARK, srgb
from shapes.solids import box, lathe, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, panel, pierced_wall
from sites.site import Site
from sites.walkway import plan_of, solid

CORNER, EAST = (-55.3, 106.5), (-19.5, 116)
# From the south corner of the porch: u along Rúa García Camba, v into the building.
OUTLINE = [
    (0, 0), (37, 0), (37.3, 15.4), (34.9, 18.2), (38, 26.2), (31.1, 27.1), (25.8, 13.4), (19.6, 16.3), (11.5, 16.9), (12.8, 19.2), (7.4, 21.7),
    (0.1, 8.2), (-2, 4.4),
]
PORCH = [(0, 0), (4.9, 0), (4.84, 3.98), (3.67, 6.05), (0.1, 8.2), (-2, 4.4)]
BODY = [(4.9, 0), *OUTLINE[1:12], *PORCH[3:1:-1]]
FOOT = -3
PLINTH, CEILING, FIRST, SECOND, EAVES, TOWER = 1.9, 6.4, 6.9, 11.1, 14.5, 15.7
ROOF_HEIGHT, ROOF_PITCH = 3, 1.7
STONE = srgb("c6bba3")
TRIM = srgb("d3c9b2")
BASE = srgb("a89d87")
FRAME = srgb("27302f")
GLASS = srgb("5a6c76")
SLATES = (srgb("55677a"), srgb("4c5d70"))
FLAT_ROOF = srgb("8a867e")

world = plan_of(CORNER, EAST)
SITE = Site(x=-50, z=120, references=["9478022NG2997N"], collision=[solid(world, OUTLINE)])


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*CORNER), SITE.local(*EAST), -0.05)
    prism(plan, BODY, FOOT, PLINTH, BASE, lid=False)
    prism(plan, BODY, PLINTH, EAVES, STONE, lid=False)
    plan.face([(*p, EAVES + 0.1) for p in BODY], FLAT_ROOF)
    roofs(plan)
    long_front(plan.at(4.9), 32.1, 9)
    long_front(*along(plan, (7.4, 21.7), (0.1, 8.2)), 4)
    east_end(*along(plan, OUTLINE[1], OUTLINE[2]))
    for i in (2, 3, 4, 5, 6, 7, 8, 9):
        rear(*along(plan, OUTLINE[i], OUTLINE[i + 1]))
    tower(plan)
    return {"correos": model}


def roofs(plan):
    for ring in ([(5, 0), (37, 0), (37.2, 12.5), (5, 12.5)], [(7.4, 21.7), (0.1, 8.2), (9, 3.4), (16.3, 16.9)]):
        pitched_roof(plan, grow(ring, -0.25), EAVES + 0.4, ROOF_PITCH, overhang=0, height=ROOF_HEIGHT, colors=SLATES, row=0.8)


def bands(wall, length):
    ledge(wall, 0, length, PLINTH - 0.25, 0.3, 0.18, TRIM)
    ledge(wall, 0, length, FIRST, 0.25, 0.22, TRIM)
    ledge(wall, 0, length, FIRST + 0.95, 0.12, 0.1, TRIM)
    ledge(wall, 0, length, SECOND, 0.22, 0.18, TRIM)
    ledge(wall, 0, length, EAVES - 0.1, 0.5, 0.45, TRIM)


def long_front(wall, length, bays):
    """Arched windows, stone crosses, pointed hoods, and a dormer or a stepped gable on the roof above."""
    bands(wall, length)
    pitch = length / bays
    for i in range(bays):
        u = pitch * (i + 0.5)
        storeys(wall, u, sign=i == 0 and bays > 4)
        block(wall, rectangle(0.28, 0.7, pitch * i + 0.2, FIRST - 0.7), TRIM, 0.28)
        block(wall, rectangle(0.28, 0.6, pitch * i + 0.2, EAVES - 0.7), TRIM, 0.3)
        if i % 4 == 0:
            stepped_gable(wall, u)
        elif i % 2 == 0:
            dormer(wall, u)
    finial(wall, length - 0.4, 0.1, EAVES + 0.4, 1.7, TRIM)


def storeys(wall, u, sign=False):
    panel(wall, rectangle(0.95, 0.85, u, 0.35), FRAME, 0.03)
    if sign:
        lettering(wall, "CORREOS", u, 3.6, 0.42, FRAME)
    else:
        arched_window(wall, u)
    crossed_window(wall, u, FIRST + 1.25)
    hooded_window(wall, u, SECOND + 0.75)


def arched_window(wall, u):
    hood = segmental_arch(2.5, 1.1, 0.5, u, 5.1, 6)
    block(wall, hood, TRIM, 0.16)
    sash_window(wall.at(0, -0.17), segmental_arch(1.75, 3.25, 0.5, u, 2.5, 6), (2, 2), FRAME, GLASS, bar=0.1)
    for side in (-1, 1):
        block(wall, rectangle(0.3, 0.3, u + side * 1.15, 4.85), TRIM, 0.26)
    block(wall, rectangle(2.3, 0.2, u, 2.28), TRIM, 0.22)


def crossed_window(wall, u, sill):
    """Two lights over two, parted by a stone cross."""
    block(wall, rectangle(2.1, 2.9, u, sill - 0.15), TRIM, 0.08)
    at = wall.at(0, -0.08)
    for side in (-1, 1):
        for low, height in ((sill, 1.55), (sill + 1.75, 0.8)):
            sash_window(at, rectangle(0.75, height, u + side * 0.48, low), (1, 1), FRAME, GLASS, bar=0.07)
    block(at, rectangle(2.3, 0.16, u, sill + 2.7), TRIM, 0.16)


def hooded_window(wall, u, sill):
    hood = [(u - 0.95, sill + 1.5), (u + 0.95, sill + 1.5), (u + 0.95, sill + 1.9), (u, sill + 2.3), (u - 0.95, sill + 1.9)]
    block(wall, hood, TRIM, 0.12)
    light = [(u - 0.6, sill), (u + 0.6, sill), (u + 0.6, sill + 1.65), (u, sill + 1.9), (u - 0.6, sill + 1.65)]
    sash_window(wall.at(0, -0.12), light, (2, 2), FRAME, GLASS, bar=0.08)
    block(wall, rectangle(1.6, 0.14, u, sill - 0.15), TRIM, 0.16)


def dormer(wall, u):
    low = EAVES + 0.4
    gable_block(wall, [(u - 0.8, low), (u + 0.8, low), (u + 0.8, low + 1.3), (u, low + 2.1), (u - 0.8, low + 1.3)], 1.4)
    sash_window(wall, rectangle(0.75, 1, u, low + 0.2), (1, 1), FRAME, GLASS, bar=0.07)
    finial(wall, u, 0.2, low + 2, 0.9, TRIM)


def stepped_gable(wall, u):
    low = EAVES + 0.4
    right = [(1.5, low), (1.5, low + 1.5), (1.05, low + 1.7), (1.05, low + 2.4), (0.55, low + 2.7), (0.55, low + 3.3)]
    gable_block(wall, [*((u + x, z) for x, z in right), *((u - x, z) for x, z in reversed(right))], 2)
    sash_window(wall, rectangle(1, 1.25, u, low + 0.3), (2, 1), FRAME, GLASS, bar=0.07, border=0.16, stone=TRIM)
    for x, z in ((-1.35, low + 1.5), (1.35, low + 1.5), (0, low + 3.3)):
        finial(wall, u + x, 0.2, z, 1.2, TRIM)


def gable_block(wall, outline, depth):
    """Runs back into the roof, so its sides are seen too."""
    wall.face([(u, 0, v) for u, v in outline], STONE)
    for a, b in edges(outline):
        wall.face([(a[0], 0, a[1]), (a[0], depth, a[1]), (b[0], depth, b[1]), (b[0], 0, b[1])], TRIM)
    wall.face([(u, depth, v) for u, v in reversed(outline)], STONE)


def east_end(wall, length):
    bands(wall, length)
    for i in range(4):
        storeys(wall, length * (i + 0.5) / 4)


def rear(wall, length):
    """Seen only from the yards of the block."""
    for i in range(round(length / 4)):
        u = length * (i + 0.5) / round(length / 4)
        for sill in (2.6, FIRST + 1.2, SECOND + 0.8):
            sash_window(wall, rectangle(1.1, 1.8, u, sill), (2, 1), FRAME, GLASS, border=0.15, stone=TRIM)


def tower(plan):
    """Three arches on piers and columns hold up the corner, above the stairs to the door."""
    porch(plan)
    prism(plan, PORCH, CEILING, TOWER, STONE, underside=True)
    fronts = [along(plan, PORCH[5], PORCH[0]), along(plan, PORCH[0], PORCH[1]), along(plan, PORCH[4], PORCH[5])]
    for wall, length in fronts:
        middle = length / 2
        box(wall, (-0.1, -0.35, FIRST - 0.2), (length + 0.1, 0, FIRST + 0.05), TRIM, underside=True)
        box(wall, (-0.1, -0.35, FIRST + 0.05), (length + 0.1, -0.15, FIRST + 0.95), STONE)
        box(wall, (-0.15, -0.42, FIRST + 0.95), (length + 0.15, 0, FIRST + 1.1), TRIM, underside=True)
        for i in range(4):
            block(wall.at(0, -0.35), rectangle(0.5, 0.5, length * (i + 0.5) / 4, FIRST + 0.25), TRIM, 0.05)
        crossed_window(wall, middle, FIRST + 1.35)
        ledge(wall, 0, length, SECOND + 0.35, 0.3, 0.25, TRIM)
        hooded_window(wall, middle, SECOND + 1.35)
        ledge(wall, 0, length, TOWER - 0.15, 0.35, 0.4, TRIM)
        for u in (0.15, length - 0.15):
            lathe(wall.at(u, 0.1), [(0.1, SECOND + 2.6), (0.34, SECOND + 3.1), (0.34, TOWER + 0.9), (0.2, TOWER + 1)], 8, TRIM)
            finial(wall, u, 0.1, TOWER + 0.9, 1.3, TRIM)
    crown(*fronts[0])
    for wall, length in fronts[1:]:
        gable_block(wall, [(length / 2 - 1, TOWER + 0.2), (length / 2 + 1, TOWER + 0.2), (length / 2 + 1, TOWER + 1.3), (length / 2, TOWER + 2.4), (length / 2 - 1, TOWER + 1.3)], 1.5)
        sash_window(wall, rectangle(0.7, 0.9, length / 2, TOWER + 0.45), (1, 1), FRAME, GLASS, bar=0.07)
        finial(wall, length / 2, 0.2, TOWER + 2.3, 1, TRIM)


def crown(wall, length):
    """The panel with the name of the house, between two finials and under the arms of the city."""
    middle, low = length / 2, TOWER + 0.2
    gable_block(wall, rectangle(3.4, 2.5, middle, low), 0.9)
    for side in (-1, 1):
        box(wall, (middle + side * 1.55 - 0.26, -0.14, low), (middle + side * 1.55 + 0.26, 0.5, low + 2.5), TRIM)
        finial(wall, middle + side * 1.55, 0.2, low + 2.75, 1, TRIM)
    box(wall, (middle - 1.95, -0.25, low + 2.5), (middle + 1.95, 1, low + 2.75), TRIM, underside=True)
    lettering(wall, "CORREOS", middle, low + 1.35, 0.3, GRANITE_DARK)
    lettering(wall, "TELEGRAFOS", middle, low + 0.75, 0.3, GRANITE_DARK)
    crest = [(middle - 1.1, low + 2.75), (middle + 1.1, low + 2.75), (middle + 0.6, low + 3.3), (middle + 0.55, low + 4.6), (middle - 0.55, low + 4.6), (middle - 0.6, low + 3.3)]
    gable_block(wall, crest, 0.5)
    coat_of_arms(wall, middle, low + 3.85, 1.25, TRIM)


def porch(plan):
    floor = grow(PORCH, -1.9)
    prism(plan, floor, FOOT, PLINTH, BASE)
    for start, end, opening in ((PORCH[5], PORCH[0], 2.7), (PORCH[0], PORCH[1], 2.4), (PORCH[4], PORCH[5], 2.2)):
        wall, length = along(plan, start, end)
        middle = length / 2
        arch = segmental_arch(opening, CEILING - 0.4 + 1, 0.7, middle, -1, 8)
        pierced_wall(wall, length, -1, CEILING, 0.75, arch, STONE)
        for side in (-1, 1):
            edge = middle + side * opening / 2
            outer = 0 if side < 0 else length
            box(wall, (min(edge, outer), -0.14, FOOT), (max(edge, outer), 0.8, PLINTH), BASE)
            column(wall, edge + side * 0.02, 0.1, PLINTH, 3.3, 0.24, TRIM)
        block(wall, [(middle - 0.2, CEILING - 0.45), (middle + 0.2, CEILING - 0.45), (middle + 0.3, CEILING + 0.1), (middle - 0.3, CEILING + 0.1)], TRIM, 0.3)
        steps = 10
        for i in range(steps):
            rise = PLINTH * (i + 1) / (steps + 1)
            box(wall, (middle - opening / 2, -0.35 + 0.23 * i, FOOT), (middle + opening / 2, 2.2, rise), TRIM if i % 2 else BASE)
    for start, end in ((PORCH[4], PORCH[3]), (PORCH[3], PORCH[2]), (PORCH[2], PORCH[1])):
        wall, length = along(plan, start, end)
        if length < 3:
            sash_window(wall, segmental_arch(1.6, 3.4, 0.5, length / 2, PLINTH, 6), (2, 1), FRAME, GLASS, border=0.3, stone=TRIM)
