"""Mosteiro de San Salvador de Lérez: the baroque church front with its two towers, the double gallery along its south side and the old monastery behind."""
from math import pi

from shapes.domes import lantern
from shapes.facades import coat_of_arms, guard_rail, ledge
from shapes.masonry import belfry, cornice, finial
from shapes.model import Model
from shapes.outlines import arc, circle, edges, rectangle, round_arch
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, OPENING, PLASTER, WOOD, srgb
from shapes.ranges import spread, tiled_range, window_grid
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import ashlar, robed_statue, scroll
from shapes.tiled_roofs import TILES, TILES_SHADE
from shapes.walls import along, block, opening, panel, pierced_wall, wall_frames
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, pillars, plan_of, solid

# u runs along the church front from north to south as seen from the forecourt, v back along the nave.
world = plan_of((957.9, -2037.9), (957.4, -2023.4))
WIDTH = 14.5
FRONT = [(0, 0), (WIDTH, 0), (WIDTH, 4.3), (0, 4.3)]
NAVE = [(0.25, 4.2), (WIDTH - 0.25, 4.2), (WIDTH - 0.25, 26), (0.25, 26)]
CHANCEL = [(0.6, 25.8), (WIDTH, 25.8), (WIDTH, 32.4), (0.6, 32.4)]
CHAPEL = [(-9.4, 16.8), (0.4, 16.8), (0.4, 24.2), (-9.4, 24.2)]
SACRISTY = [(-4.2, 24.2), (0.8, 24.2), (0.8, 30.3), (-4.2, 30.3)]
PRIORY = [(8, 32.4), (WIDTH - 0.4, 32.4), (WIDTH - 0.4, 45.6), (8, 45.6)]
SOUTH_RANGE = [(8.4, 45.4), (19.6, 45.4), (19.6, 67.5), (8.4, 67.5)]
EAST_RANGE = [(-9.4, 55.7), (13, 55.7), (13, 67.45), (-9.4, 67.45)]
OLD_HALL = [(-17, 38.2), (-9, 38.2), (-9, 67.4), (-17, 67.4)]
GATE_LINE = 37.4
GATE_START, GATE_END = -9, 8
GATE_MIDDLE = 2.8

GALLERY_START, GALLERY_END = 10.4, 41.4
GALLERY_FRONT = 17.9
FIRST_BAY = 14
BAYS = 9
WALL = 0.5


def bays(count):
    return [FIRST_BAY + (GALLERY_END - FIRST_BAY) * i / count for i in range(count + 1)]


SITE = Site(
    x=990,
    z=-2030,
    references=["0399910NG3909N"],
    collision=[
        *[solid(world, ring) for ring in (FRONT, NAVE, CHANCEL, CHAPEL, SACRISTY, PRIORY, SOUTH_RANGE, EAST_RANGE, OLD_HALL)],
        solid(world, [(GATE_START, GATE_LINE - 0.4), (GATE_END, GATE_LINE - 0.4), (GATE_END, GATE_LINE + 0.4), (GATE_START, GATE_LINE + 0.4)]),
        # The low wall the arches stand on, the piers of the open bay and the far end.
        solid(world, [(GALLERY_FRONT - WALL, FIRST_BAY), (GALLERY_FRONT, FIRST_BAY), (GALLERY_FRONT, GALLERY_END), (GALLERY_FRONT - WALL, GALLERY_END)]),
        solid(world, [(WIDTH, GALLERY_END), (GALLERY_FRONT, GALLERY_END), (GALLERY_FRONT, 45.5), (WIDTH, 45.5)]),
        solid(world, [(17, GALLERY_START), (19.2, GALLERY_START - 0.3), (19.2, GALLERY_START + 1.1), (17, GALLERY_START + 1)]),
        solid(world, [(17.4, FIRST_BAY - 0.6), (19, FIRST_BAY - 0.6), (19, FIRST_BAY + 0.6), (17.4, FIRST_BAY + 0.6)]),
        *pillars(world, [(14.75, GALLERY_START + 0.25)], 0.25, 0.25),
    ],
)
GROUND = Ground("san-salvador-lerez", SITE)

# Heights are measured from the threshold of the gallery, given here above the sea.
LEVEL = 48.35
FOOT = -4
DOORSTEP = -0.45
CORNICE = 12.4
NAVE_EAVES = 12.7
BELLS = 14.8
UPPER = 4.35
GREEN = srgb("2f7a66")
GLASS = srgb("56666c")
FRAME = srgb("e2ddd0")
MOSSY = srgb("8b8166")
TIMBER = srgb("b98a55")


def walkways():
    """The ground floor of the gallery, entered by its west arch or through the open bay."""
    walkway = Walkway(SITE, world, LEVEL - GROUND.foot)
    walkway.floor((WIDTH, GALLERY_START - 0.2, 0), (GALLERY_FRONT + 0.1, GALLERY_START - 0.2, 0), (GALLERY_FRONT + 0.1, GALLERY_END, 0), (WIDTH, GALLERY_END, 0))


walkways()


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*world(0, 0)), SITE.local(*world(10, 0)), LEVEL - GROUND.foot)
    church(plan)
    front(plan)
    gable(plan)
    for u in (2.05, WIDTH - 2.05):
        tower(plan.at(u, 2.15, BELLS))
    beam(plan, (3.4, 3.6, 20), (3.4, 3.6, 27.5), 0.08, PLASTER, sides=4)
    gallery(plan)
    monastery(plan)
    gateway(along(plan, (GATE_START, GATE_LINE), (GATE_END, GATE_LINE))[0])
    return {"san-salvador-lerez": model}


def church(plan):
    tiled_range(plan, NAVE, FOOT, NAVE_EAVES, 0.3, gables=(0, 2), overhang=0.35)
    tiled_range(plan, CHANCEL, FOOT, NAVE_EAVES - 1.4, 0.32, overhang=0.35)
    tiled_range(plan, CHAPEL, FOOT, 8.4, 0.38, overhang=0.35)
    tiled_range(plan, SACRISTY, FOOT, 4.8, 0.3, overhang=0.3)
    lantern(plan.at(-3.4, 20.5, 9.5), 1, 2.3)
    south, length = along(plan, (WIDTH - 0.25, 4.2), (WIDTH - 0.25, 26))
    north, _ = along(plan, (0.25, 26), (0.25, 4.2))
    ashlar(south, 0, length, 5, NAVE_EAVES - 0.4, course=0.8, block=1.8)
    ashlar(north, 0, length, 0.4, NAVE_EAVES - 0.4, course=0.8, block=1.8)
    for wall, middles in ((south, (4.6, 10.4, 16.2)), (north, (12.6,))):
        for u in middles:
            opening(wall, rectangle(0.95, 1.6, u, 9.6), GRANITE_LIGHT, GLASS, border=0.16, reach=0.06)
    for start, end in (((WIDTH, 25.8), (WIDTH, 32.4)), ((0.6, 32.4), (0.6, 25.8))):
        wall, length = along(plan, start, end)
        opening(wall, rectangle(1, 1.7, length / 2, 8.2), GRANITE_LIGHT, GLASS, border=0.16, reach=0.06)
    chapel, length = along(plan, (-9.4, 24.2), (-9.4, 16.8))
    ashlar(chapel, 0, length, 0, 8, course=0.75, block=1.7)
    for side in (-1, 1):
        rise = [(length / 2, 5.6), (length / 2, 5.85), (length / 2 + side * 3.6, 4.35), (length / 2 + side * 3.6, 4.1)]
        block(chapel, rise if side < 0 else rise[::-1], GRANITE_DARK, 0.18)
    sacristy, length = along(plan, (-4.2, 30.3), (-4.2, 24.2))
    ashlar(sacristy, 0, length, 0, 4.5, course=0.75, block=1.7)
    opening(sacristy, rectangle(0.6, 1, 2, 2.9), GRANITE_LIGHT, OPENING, border=0.14, reach=0.05)


def front(plan):
    prism(plan, FRONT, FOOT, CORNICE + 0.3, GRANITE)
    cornice(plan, FRONT, CORNICE, 0.6, 0.6)
    cornice(plan, FRONT, CORNICE - 0.75, 0.15, 0.12)
    prism(plan, [(0.15, 0.15), (WIDTH - 0.15, 0.15), (WIDTH - 0.15, 4.2), (0.15, 4.2)], CORNICE + 0.5, BELLS - 0.2, GRANITE)
    for u in (2.05, WIDTH - 2.05):
        base = [(u - 2.05, 0.1), (u + 2.05, 0.1), (u + 2.05, 4.25), (u - 2.05, 4.25)]
        prism(plan, base, CORNICE + 0.5, BELLS - 0.2, GRANITE)
        cornice(plan, base, BELLS - 0.3, 0.3, 0.25)
    wall, length = along(plan, FRONT[0], FRONT[1])
    ashlar(wall, 0, length, 0.6, CORNICE - 0.8, course=0.62, block=1.5)
    side, depth = along(plan, FRONT[1], FRONT[2])
    ashlar(side, 0, depth, 0.6, CORNICE - 0.8, course=0.62, block=1.5)
    ledge(wall, -0.12, length + 0.12, DOORSTEP - 1, 1.5, 0.12, GRANITE)
    for u in (0.5, 3.75, length - 3.75, length - 0.5):
        panel(wall, rectangle(0.75, CORNICE - 1.3, u, 0.5), GRANITE_LIGHT, 0.06)
    door = length / 2
    block(wall, rectangle(3.3, 4.9, door, DOORSTEP), GRANITE_LIGHT, 0.12)
    panel(wall, rectangle(2.35, 4.35, door, DOORSTEP), GREEN, 0.135)
    for i in range(1, 8):
        panel(wall, rectangle(0.03, 4.35, door - 1.17 + 2.35 * i / 8, DOORSTEP), srgb("1f5a4b"), 0.15)
    box(wall, (door - 1.9, -0.75, DOORSTEP - 0.6), (door + 1.9, 0, DOORSTEP), GRANITE_LIGHT)
    for k, (width, reach) in enumerate(((3.6, 0.3), (4, 0.42), (4.4, 0.55))):
        box(wall, (door - width / 2, -reach, 5.35 + k * 0.16), (door + width / 2, 0, 5.51 + k * 0.16), GRANITE_LIGHT, underside=True)
    niche(wall, door, 5.85)
    block(wall, rectangle(2.1, 2.9, door, 9.05), GRANITE_LIGHT, 0.12)
    panel(wall, rectangle(1.35, 2.15, door, 9.4), GLASS, 0.135)
    for i in range(1, 5):
        panel(wall, rectangle(0.05, 2.15, door - 0.675 + 1.35 * i / 5, 9.4), OPENING, 0.15)
    for i in range(1, 6):
        panel(wall, rectangle(1.35, 0.05, door, 9.4 + 2.15 * i / 6), OPENING, 0.155)
    box(wall, (door - 1.2, -0.26, 11.95), (door + 1.2, 0, 12.12), GRANITE_LIGHT, underside=True)
    for u in (1.75, length - 1.75):
        opening(wall, rectangle(0.45, 1.15, u, 2.5), GRANITE_LIGHT, GREEN, border=0.14, reach=0.05)
    opening(side, rectangle(0.45, 1.15, 2, 2.5), GRANITE_LIGHT, GREEN, border=0.14, reach=0.05)


def niche(wall, u, v):
    """San Bieito with his crozier, between short pilasters under a round arch."""
    block(wall, round_arch(2, 2.9, u, v, sides=8), GRANITE_LIGHT, 0.24)
    panel(wall, round_arch(1.3, 2.4, u, v + 0.1, sides=8), GRANITE_DARK, 0.255)
    for side in (-1, 1):
        box(wall, (u + side * 1.25 - 0.3, -0.36, v), (u + side * 1.25 + 0.3, 0, v + 1.85), GRANITE_LIGHT)
        box(wall, (u + side * 1.25 - 0.4, -0.46, v + 1.85), (u + side * 1.25 + 0.4, 0, v + 2.1), GRANITE_LIGHT, underside=True)
        lathe(wall.at(u + side * 1.25, -0.2), [(0.2, v + 2.1), (0.08, v + 2.35), (0.16, v + 2.55), (0, v + 2.75)], 6, GRANITE_LIGHT)
        scroll(wall, u + side * 1.85, v + 0.4, 0.55)
    robed_statue(wall, u, -0.42, v + 0.45, 1.45)
    beam(wall, (u - 0.38, -0.62, v + 0.5), (u - 0.38, -0.62, v + 2.05), 0.05, srgb("2c3c66"), sides=4)


def gable(plan):
    """The curling crest between the towers, with shields and stone balls."""
    middle = WIDTH / 2
    wall = plan.at(0, 0.35)
    steps = [(3.3, 13.4), (3.3, 14.9), (2.55, 15), (2.2, 15.5), (2.3, 16.1), (1.5, 16.4), (1.15, 16.9), (1.1, 17.6), (0.4, 18)]
    right = [(middle + u, v) for u, v in steps]
    left = [(middle - u, v) for u, v in reversed(steps)]
    outline = [*right, *left]
    depth = 0.75
    wall.face([(u, 0, v) for u, v in outline], GRANITE)
    wall.face([(u, depth, v) for u, v in reversed(outline)], GRANITE)
    for a, b in edges(outline):
        wall.face([(a[0], -0.1, a[1]), (a[0], depth + 0.1, a[1]), (b[0], depth + 0.1, b[1]), (b[0], -0.1, b[1])], GRANITE_LIGHT)
    for side in (-1, 1):
        for u, v, size in ((2.15, 15.7, 1.5), (1.15, 17.1, 1)):
            block(wall, circle(size / 2, 10, middle + side * u, v), GRANITE_LIGHT, 0.18)
            panel(wall, circle(size * 0.3, 8, middle + side * u, v), GRANITE_DARK, 0.2)
            panel(wall, circle(size * 0.15, 6, middle + side * u, v), GRANITE_LIGHT, 0.22)
        finial(plan, middle + side * 3, 0.7, 14.9, 1.3)
    coat_of_arms(wall, middle, 13.4, 1.7)
    coat_of_arms(wall, middle, 15.7, 1.7)
    finial(plan, middle, 0.7, 17.95, 1.2)


def tower(at):
    """Bells under a low attic, and a small dome held by four scrolls."""
    half = 1.8
    belfry(at, half, 0, 4)
    attic, top = half - 0.15, 5.75
    ring = [(-attic, -attic), (attic, -attic), (attic, attic), (-attic, attic)]
    prism(at, ring, 4.4, top, GRANITE)
    cornice(at, ring, top, 0.3, 0.25)
    for x in (-1, 1):
        for y in (-1, 1):
            lathe(at.at(x * (half - 0.1), y * (half - 0.1), 4.45), [(0.2, 0), (0.08, 0.4), (0.18, 0.6), (0, 0.8)], 5, GRANITE_LIGHT)
            finial(at, x * attic, y * attic, top + 0.3, 0.95)
    lathe(at, [(1.25, top + 0.3), (1.25, top + 0.75), (1.05, top + 1.3), (0.65, top + 1.75), (0.3, top + 1.9)], 8, MOSSY)
    for wall, length in wall_frames(at, ring):
        rib = wall.at(length / 2, 0, 0, 90)
        curl = [(0, top + 0.3), (0.35, top + 0.95), (0.55, top + 1.55), (0.95, top + 1.95), (1.35, top + 1.95), (1.1, top + 0.3)]
        outline = curl[::-1]
        for y, ordered in ((-0.17, outline), (0.17, outline[::-1])):
            rib.face([(u, y, v) for u, v in ordered], GRANITE_LIGHT)
        for a, b in edges(outline):
            rib.face([(a[0], -0.17, a[1]), (a[0], 0.17, a[1]), (b[0], 0.17, b[1]), (b[0], -0.17, b[1])], GRANITE_LIGHT)
    lathe(at, [(0.42, top + 1.85), (0.42, top + 2.1), (0.15, top + 2.25), (0.28, top + 2.5), (0.12, top + 2.8), (0.24, top + 3), (0, top + 3.25)], 7, GRANITE_LIGHT)


def gallery(plan):
    """Round arches on columns below, twice as many above, under a lean-to roof against the church."""
    start, end = GALLERY_START, GALLERY_END
    front_wall, length = along(plan, (GALLERY_FRONT, start), (GALLERY_FRONT, end))
    first = FIRST_BAY - start
    back = GALLERY_FRONT - WIDTH
    low, high, eaves = 0.75, 7.1, 7.55
    pierced_wall(front_wall, first, FOOT, UPPER, WALL, [(0.7, 0), (first - 0.4, 0), *arc((first - 1.1) / 2, 10, 0, pi, (first + 0.3) / 2, 2.2)], GRANITE)
    below = [v - start for v in bays(BAYS)]
    above = [v - start for v in bays(BAYS * 2)]
    box(front_wall, (first, -0.08, FOOT), (length, WALL, low), GRANITE)
    colonnade(front_wall, below, low, UPPER - 0.25, WALL, 3.55, 0.4)
    box(front_wall, (0, -0.14, UPPER - 0.25), (length, WALL, UPPER), GRANITE_LIGHT, underside=True)
    box(front_wall, (first, 0.06, UPPER), (length, WALL - 0.08, UPPER + 0.95), GRANITE)
    colonnade(front_wall, above, UPPER + 0.95, eaves, WALL - 0.12, high, 0.24)
    box(front_wall, (first - 0.45, 0, UPPER), (first, WALL, eaves), GRANITE_LIGHT)
    box(front_wall, (0, 0, UPPER), (0.35, WALL, eaves), GRANITE_LIGHT)
    front_wall.face([(0.35, 0.25, UPPER), (first - 0.45, 0.25, UPPER), (first - 0.45, 0.25, eaves), (0.35, 0.25, eaves)], GLASS)
    for i in range(1, 4):
        panel(front_wall.at(0, 0.25), rectangle(0.05, eaves - UPPER, 0.35 + (first - 0.8) * i / 4, UPPER), OPENING, 0.02)
    guard_rail(front_wall, 0.35, first - 0.45, 0.1, UPPER, 0.95, 0.2)
    west, _ = along(plan, (WIDTH - 0.3, start), (GALLERY_FRONT, start))
    pierced_wall(west, back + 0.3, FOOT, UPPER, WALL, round_arch(2.2, 3.1, 1.75, 0, sides=8), GRANITE)
    west.face([(0, 0, UPPER), (back + 0.3, 0, UPPER), (back + 0.3, 0, eaves), (0, 0, eaves + 1.35)], GRANITE)
    opening(west, rectangle(0.85, 1.4, 1.9, UPPER + 1), GRANITE_LIGHT, GLASS, border=0.16, reach=0.06)
    for u, spread_out in ((0.3, 1.5), (first, 1.1)):
        battered_buttress(front_wall, u, spread_out)
    inside, _ = along(plan, (WIDTH + 0.02, start), (WIDTH + 0.02, end))
    inside.face([(0, 0, 0), (length, 0, 0), (length, 0, UPPER - 0.2), (0, 0, UPPER - 0.2)], GRANITE)
    inside.face([(0, 0, UPPER), (length, 0, UPPER), (length, 0, eaves + 1), (0, 0, eaves + 1)], GRANITE_LIGHT)
    for u in (7, 13, 24.5):
        panel(inside, rectangle(1.5, 2.6, u, 0), GRANITE_LIGHT, 0.04)
        panel(inside, rectangle(1.15, 2.4, u, 0), WOOD, 0.055)
    plan.face([(WIDTH, end, UPPER - 0.22), (GALLERY_FRONT, end, UPPER - 0.22), (GALLERY_FRONT, start, UPPER - 0.22), (WIDTH, start, UPPER - 0.22)], TIMBER)
    for i in range(12):
        v = start + 1.5 + i * 2.6
        box(plan, (WIDTH, v - 0.1, UPPER - 0.45), (GALLERY_FRONT - WALL, v + 0.1, UPPER - 0.22), TIMBER, underside=True)
    plan.face([(WIDTH, start, UPPER), (GALLERY_FRONT, start, UPPER), (GALLERY_FRONT, end, UPPER), (WIDTH, end, UPPER)], GRANITE)
    plan.face([(WIDTH, start, 0), (GALLERY_FRONT, start, 0), (GALLERY_FRONT, end, 0), (WIDTH, end, 0)], GRANITE_DARK)
    lean_to(front_wall, length, back, eaves)


def colonnade(wall, stops, bottom, top, thickness, crown, pier):
    """Round arches on slender columns with a square block above and below."""
    for left, right in zip(stops, stops[1:]):
        span = right - left - pier
        spring = crown - span / 2
        pierced_wall(wall.at(left), right - left, spring, top, thickness, round_arch(span, span / 2, (right - left) / 2, spring, sides=8), GRANITE)
    radius, half = pier * 0.42, pier * 0.62
    for u in stops:
        shaft = wall.at(u, thickness / 2)
        lathe(shaft, [(radius * 1.35, bottom + 0.15), (radius, bottom + 0.35), (radius * 0.92, spring - 0.4), (radius * 1.4, spring - 0.18)], 8, GRANITE_LIGHT)
        for low, high in ((bottom, bottom + 0.15), (spring - 0.18, spring)):
            box(shaft, (-half, -thickness / 2 - 0.05, low), (half, thickness / 2 + 0.05, high), GRANITE_LIGHT, underside=low > bottom)


def lean_to(wall, length, back, eaves):
    edge, slope = -0.5, 0.4
    low, high = eaves + 0.02 + edge * slope * 0.3, eaves + back * slope + 0.1
    strips = 14
    for i in range(strips):
        a, b = -0.3 + (length + 0.3) * i / strips, -0.3 + (length + 0.3) * (i + 1) / strips
        wall.face([(a, edge, low), (b, edge, low), (b, back, high), (a, back, high)], TILES if i % 2 else TILES_SHADE)
    wall.face([(-0.3, edge, low - 0.14), (length, edge, low - 0.14), (length, edge, low), (-0.3, edge, low)], TILES)
    wall.face([(-0.3, back, high - 0.14), (length, back, high - 0.14), (length, edge, low - 0.14), (-0.3, edge, low - 0.14)], TIMBER)
    wall.face([(-0.3, back, high - 0.14), (-0.3, edge, low - 0.14), (-0.3, edge, low), (-0.3, back, high)], TILES)


def battered_buttress(wall, u, reach):
    """A heavy pier that spreads towards the ground."""
    ground, top = -0.8, 4.4
    bottom = [(u - 0.95, -reach), (u + 0.95, -reach), (u + 0.95, 0.1), (u - 0.95, 0.1)]
    crown = [(u - 0.45, -0.3), (u + 0.45, -0.3), (u + 0.45, 0.1), (u - 0.45, 0.1)]
    for (a, b), (c, d) in zip(edges(bottom), edges(crown)):
        wall.face([(*a, ground), (*b, ground), (*d, top), (*c, top)], MOSSY)
    wall.face([(*p, top) for p in crown], MOSSY)


def monastery(plan):
    """The houses of the monks around the second court, and the roofless hall north of it."""
    tiled_range(plan, PRIORY, FOOT, 7.4, 0.35, overhang=0.35)
    tiled_range(plan, SOUTH_RANGE, FOOT - 4, 7, 0.35)
    tiled_range(plan, EAST_RANGE, FOOT - 4, 6.95, 0.35)
    south, length = along(plan, (19.6, 45.4), (19.6, 67.5))
    window_grid(south, spread(length, 6), (0.6, 4), 1.1, 1.7, (2, 3), FRAME, GLASS)
    west, length = along(plan, (8.4, 45.4), (19.6, 45.4))
    window_grid(west, (length - 1,), (4,), 1.1, 1.7, (2, 3), FRAME, GLASS)
    east, length = along(plan, (19.6, 67.5), (-9.4, 67.5))
    window_grid(east, spread(length, 8), (0.2, 3.8), 1.1, 1.6, (2, 3), FRAME, GLASS)
    court, length = along(plan, (8, 45.6), (8, 32.4))
    window_grid(court, spread(length, 4), (4.1,), 1.1, 1.6, (2, 3), FRAME, GLASS)
    cloister, length = along(plan, (-9.4, 55.7), (8.4, 55.7))
    window_grid(cloister, spread(length, 5), (0, 3.8), 1.1, 1.6, (2, 3), FRAME, GLASS)
    closing, _ = along(plan, (WIDTH, GALLERY_END), (GALLERY_FRONT, GALLERY_END))
    closing.face([(0, 0, 0), (3.4, 0, 0), (3.4, 0, 7.5), (0, 0, 8.9)], GRANITE)
    tiled_range(plan, [(WIDTH - 0.4, GALLERY_END), (GALLERY_FRONT, GALLERY_END), (GALLERY_FRONT, 45.6), (WIDTH - 0.4, 45.6)], FOOT, 7.3, 0.3, overhang=0.2)
    prism(plan, OLD_HALL, FOOT - 4, 3, GRANITE)
    hall, length = along(plan, (-17, 67.4), (-17, 38.2))
    ashlar(hall, 0, length, -1.5, 2.8, course=0.75, block=1.8)
    for u in spread(length, 8):
        opening(hall, rectangle(0.95, 1.2, u, 0.9), GRANITE_LIGHT, OPENING, border=0.15, reach=0.05)
    for wall, run in wall_frames(plan, OLD_HALL):
        for i in range(max(2, round(run / 4))):
            u = 0.6 + (run - 1.2) * i / max(2, round(run / 4))
            box(wall, (u - 0.6, 0.02, 3), (u + 0.6, 0.6, 3.5 + 0.5 * (i % 3)), GRANITE)


def gateway(wall):
    """The old door of the monastery in its mossy wall."""
    length, ground, u = GATE_END - GATE_START, -1.3, GATE_MIDDLE - GATE_START
    left, right = u - 2.3, u + 2.3
    for a, b, high_a, high_b in ((0, left, 2.6, 4.9), (right, length, 4.6, 2.4)):
        points = [(a, high_a), (a + (b - a) * 0.6, (high_a * 0.75 + high_b * 0.25) if a == 0 else (high_a * 0.3 + high_b * 0.7)), (b, high_b)]
        front_face = [(a, 0, ground - 2), (b, 0, ground - 2), *[(x, 0, z) for x, z in reversed(points)]]
        wall.face(front_face, MOSSY)
        wall.face([(x, 0.7, z) for x, _, z in reversed(front_face)], MOSSY)
        for (x0, z0), (x1, z1) in zip(points, points[1:]):
            wall.face([(x0, 0, z0), (x1, 0, z1), (x1, 0.7, z1), (x0, 0.7, z0)], GRANITE_DARK)
    box(wall, (left, -0.15, ground - 2), (right, 0.8, 3.6), GRANITE)
    face = wall.at(0, -0.15)
    block(face, round_arch(2.7, 3.85, u, ground, sides=8), GRANITE_LIGHT, 0.08)
    panel(face, round_arch(2.1, 3.5, u, ground, sides=8), srgb("23513f"), 0.095)
    panel(face, rectangle(0.05, 3.4, u, ground), srgb("142f25"), 0.11)
    for side in (-1, 1):
        box(face, (u + side * 2 - 0.25, -0.22, ground), (u + side * 2 + 0.25, 0, 3.3), GRANITE_LIGHT)
        box(wall, (u + side * 1.95 - 0.35, -0.1, 3.9), (u + side * 1.95 + 0.35, 0.75, 4.8), GRANITE)
        finial(wall, u + side * 1.95, 0.32, 4.8, 1)
    box(wall, (left - 0.2, -0.5, 3.6), (right + 0.2, 1.1, 3.95), GRANITE_LIGHT, underside=True)
    box(wall, (left, 0.05, 3.9), (right, 0.6, 4.7), GRANITE)
    box(wall, (u - 1.25, -0.1, 3.9), (u + 1.25, 0.75, 6), GRANITE)
    box(wall, (u - 1.5, -0.35, 6), (u + 1.5, 1, 6.25), GRANITE_LIGHT, underside=True)
    coat_of_arms(wall.at(0, -0.1), u, 4.9, 1.3)
    lathe(wall.at(u, 0.32, 6.25), [(0.35, 0), (0.2, 0.4), (0.3, 0.6), (0.12, 1), (0.28, 1.25), (0.2, 1.5), (0, 1.6)], 7, GRANITE_LIGHT)
