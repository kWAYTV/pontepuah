"""Igrexa de San Francisco: a gothic front with a rose window over the terraces of the Xardíns de Casto Sampedro."""
from math import atan2, cos, degrees, pi, sin

from landmarks.san_francisco_convent import convent
from landmarks.san_francisco_terraces import terraces, walkways
from shapes.corbels import corbel_table
from shapes.domes import dome
from shapes.masonry import belfry, buttress, cornice, finial, iron_cross, stone_cross
from shapes.model import Model
from shapes.outlines import arc, circle, edges, pointed_arch, rectangle
from shapes.palette import GLASS, GRANITE, GRANITE_DARK, GRANITE_LIGHT, OPENING, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import ashlar
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, opening, panel, wall_frames
from sites.ground import Ground
from sites.site import Site, footprint
from sites.walkway import Walkway

# The plan is written from the north corner of the front: u towards the south along it, v towards the apses.
CORNER = (87.2, -49.9)
OTHER_CORNER = (79.8, -39.9)


def exact(u, v):
    return CORNER[0] - 0.595 * u + 0.804 * v, CORNER[1] + 0.804 * u + 0.595 * v


def world(u, v):
    x, z = exact(u, v)
    return round(x, 1), round(z, 1)


TAX_OFFICE = [(-4.2, -42.1), (-3.7, 4), (-28.7, 8), (-38.6, 22.6), (-37.6, -41.6)]
SITE = Site(
    x=117,
    z=-37,
    references=["9479602NG2997N", "9479601NG2997N"],
    collision=[*footprint("san-francisco"), [world(*p) for p in TAX_OFFICE]],
)
GROUND = Ground("san-francisco", SITE)

# Heights are measured from the threshold of the west door, given here above the sea.
THRESHOLD = 22.7
FOOT = -4.5
WIDTH = 12.4
EAVES, RIDGE = 12.9, 16.2
SOUTH_ARM, NORTH_ARM, CROSSING = 20.6, -9.4, (36, 46.8)
ARM_EAVES, LANTERN_EAVES, APSE_EAVES = 15.4, 18.2, 15.6
DOOR = srgb("22303f")
STAINED_GLASS = srgb("2b2f55")
MOSS = srgb("6d6b45")


def land(u, v):
    return GROUND.at(*exact(u, v)) + GROUND.foot - THRESHOLD


walkways(Walkway(SITE, exact, THRESHOLD - GROUND.foot), land)


def build():
    model = Model()
    church, _ = along(model, SITE.local(*CORNER), SITE.local(*OTHER_CORNER), THRESHOLD - GROUND.foot)
    front(church)
    nave(church)
    chapels(church)
    annex(church)
    tower(church.at(-1.4, 2.8))
    crossing(church)
    main_apse(church.at(5.6, CROSSING[1]))
    for middle in (-3, 14):
        side_apse(church.at(middle, CROSSING[1]))
    convent(church)
    terraces(church, land)
    return {"san-francisco": model}


def front(church):
    middle, corner, peak = WIDTH / 2, 13.3, 16.4
    gable = [(-0.1, FOOT), (WIDTH + 0.1, FOOT), (WIDTH + 0.1, corner), (middle, peak), (-0.1, corner)]
    block(church.at(0, 0.7), gable, GRANITE, 0.7)
    church.face([(u, 0.7, v) for u, v in reversed(gable)], GRANITE)
    ashlar(church, 0.95, WIDTH - 0.95, 0, 12.8, course=0.55, block=1.2)
    for side in (-1, 1):
        beam(church, (middle + side * 6.5, 0.3, corner - 0.1), (middle, 0.3, peak + 0.05), 0.75, GRANITE_DARK)
        u = middle + side * 5.75
        buttress(church, u, 1, 0.75, 10)
    ornate_cross(church, middle, peak + 0.25)
    block(church, rectangle(0.8, 0.95, middle, 13), GRANITE_LIGHT, 0.06)
    panel(church, circle(0.27, 8, middle, 13.47), GRANITE_DARK, 0.08)
    rose(church.at(middle, 0, 9.35))
    portal(church.at(middle))
    for u in (1.55, WIDTH - 1.55):
        opening(church, pointed_arch(0.5, 1.35, u, 3.05, sides=3), GRANITE_LIGHT, reach=0.06, border=0.16)


def ornate_cross(church, u, z):
    box(church, (u - 0.28, 0.02, z - 0.2), (u + 0.28, 0.58, z + 0.25), GRANITE_LIGHT)
    stone_cross(church, u, 0.3, z + 0.2, 1.35)
    for x, y in ((0, 1.45), (-0.45, 0.88), (0.45, 0.88)):
        lathe(church.at(u + x, 0.3, z + 0.1 + y), [(0, -0.14), (0.15, 0), (0, 0.14)], 6, GRANITE_LIGHT)


def rose(wall):
    """Twelve petals around an eye, inside a deep moulded ring."""
    glass = 1.75
    panel(wall, circle(glass, 24), STAINED_GLASS, 0.03)
    for inner, outer, reach, color in ((glass, 1.98, 0.12, GRANITE_LIGHT), (1.98, 2.24, 0.17, GRANITE_LIGHT), (2.24, 2.48, 0.26, GRANITE_DARK)):
        hoop(wall, inner, outer, reach, color, 24)
    hoop(wall, 0.17, 0.36, 0.13, GRANITE_LIGHT, 12)
    for i in range(12):
        turn = 2 * pi * i / 12
        spoke = (cos(turn), sin(turn))
        across = (-spoke[1], spoke[0])
        place = lambda r, side: (spoke[0] * r + across[0] * side, spoke[1] * r + across[1] * side)
        panel(wall, [place(0.34, -0.055), place(1.12, -0.055), place(1.12, 0.055), place(0.34, 0.055)], GRANITE_LIGHT, 0.1)
        petal = [place(1.1, -0.1), place(1.24, -0.3), place(1.5, -0.24), place(glass, 0), place(1.5, 0.24), place(1.24, 0.3), place(1.1, 0.1)]
        panel(wall, petal, GRANITE_LIGHT, 0.1)
        panel(wall, [place(1.24, 0), place(1.38, -0.13), place(1.52, 0), place(1.38, 0.13)], STAINED_GLASS, 0.11)
        stud = 2 * pi * (i + 0.5) / 12
        for angle in (turn, stud):
            panel(wall, circle(0.07, 5, 2.11 * cos(angle), 2.11 * sin(angle)), GRANITE_DARK, 0.18)


def hoop(wall, inner, outer, reach, color, sides):
    for (a, b), (c, d) in zip(edges(circle(inner, sides)), edges(circle(outer, sides))):
        wall.face([(x, -reach, z) for x, z in (c, d, b, a)], color)
        wall.face([(c[0], -reach, c[1]), (c[0], 0, c[1]), (d[0], 0, d[1]), (d[0], -reach, d[1])], color)


def portal(wall):
    """Three round-shouldered orders on slender columns."""
    for half, reach, color in ((1.62, 0.18, GRANITE_DARK), (1.4, 0.3, GRANITE_LIGHT)):
        block(wall, [(-half, 0), (half, 0), *low_point(half, 2.45)], color, reach)
    block(wall, [(-1.18, 0), (1.18, 0), *low_point(1.18, 2.45)], GRANITE, 0.34)
    panel(wall, [(-0.95, 0), (0.95, 0), *low_point(0.95, 2.45)], DOOR, 0.37)
    panel(wall, rectangle(0.05, 3.2, 0, 0), OPENING, 0.38)
    for side in (-1, 1):
        for u in (1.08, 1.4):
            lathe(wall.at(side * u, -0.4), [(0.16, 0), (0.16, 0.2), (0.085, 0.3), (0.085, 2.1), (0.17, 2.4), (0.17, 2.5), (0, 2.5)], 7, GRANITE_LIGHT)


def low_point(half, spring):
    """A barely pointed arch, from its right foot to its left one."""
    radius = half * 1.12
    reach = radius - half
    end = atan2((radius * radius - reach * reach) ** 0.5, reach)
    right = arc(radius, 6, 0, end, -reach, spring)
    return [*right, *[(-u, v) for u, v in reversed(right[:-1])]]


def nave(church):
    ring = [(0, 0.7), (WIDTH, 0.7), (WIDTH, CROSSING[0] + 1), (0, CROSSING[0] + 1)]
    prism(church, ring, FOOT, EAVES, GRANITE, lid=False)
    pitched_roof(church, ring, EAVES, (RIDGE - EAVES) / (WIDTH / 2), overhang=0.45, gables=(0, 2), row=2, wall=GRANITE)
    south = church.at(WIDTH, 0.7, 0, 90)
    corbel_table(south, 0, CROSSING[0] - 0.8, EAVES - 0.08)
    ashlar(south, 0.2, 3.2, 1, 12)


def chapels(church):
    """The lean-to chapels along the south side; the first shows two walled-up arches to the square."""
    for (near, near_edge), (far, far_edge), low, high in (
        ((3.9, 18.5), (9.2, 18.5), 5.9, 9),
        ((9.2, 18.5), (15.4, 18.4), 6.3, 9.4),
        ((15.4, 18.3), (22.1, 18.2), 6.1, 9.1),
        ((22.1, 17.4), (29.7, 17.2), 5.9, 8.8),
    ):
        ring = [(WIDTH, near), (near_edge, near), (far_edge, far), (WIDTH, far)]
        prism(church, ring, FOOT, low, GRANITE, lid=False)
        for v, turned in ((near, False), (far, True)):
            side = [(WIDTH, v, low), (near_edge, v, low), (WIDTH, v, high)]
            church.face(side[::-1] if turned else side, GRANITE)
        pitched_roof(church, ring, low, (high - low) / (near_edge - WIDTH), overhang=0.3, gables=(0, 2, 3), row=2, wall=GRANITE)
    for v in (9.2, 15.4, 22.1):
        parapet = [(WIDTH, v - 0.25, 5), (18.6, v - 0.25, 5), (18.6, v - 0.25, 6.7), (WIDTH, v - 0.25, 9.9)]
        church.face(parapet, GRANITE)
        church.face([(u, v + 0.25, z) for u, _, z in reversed(parapet)], GRANITE)
        church.face([(18.6, v - 0.25, 6.7), (18.6, v + 0.25, 6.7), (WIDTH, v + 0.25, 9.9), (WIDTH, v - 0.25, 9.9)], GRANITE_DARK)
        church.face([(18.6, v - 0.25, 5), (18.6, v + 0.25, 5), (18.6, v + 0.25, 6.7), (18.6, v - 0.25, 6.7)], GRANITE)
    west = church.at(WIDTH, 3.9)
    box(west, (0, -0.35, 5.75), (6.3, 0, 6.15), GRANITE_DARK, underside=True)
    west.face([(0, -0.3, 6.15), (6.25, -0.3, 6.15), (6.1, 0, 6.3), (0, 0, 6.3)], MOSS)
    for u, width in ((1.75, 2.7), (4.85, 2.3)):
        blind = [(u - width / 2, 0), (u + width / 2, 0), *arc(width / 2, 8, 0, pi, u, 5.05 - width / 2)]
        opening(west, blind, GRANITE_LIGHT, GRANITE, border=0.24, reach=0.14)
    block(west, rectangle(0.42, 5.7, 3.4, 0), GRANITE_LIGHT, 0.26)
    ashlar(west, 0.5, 5.8, 0, 5, block=1.1)
    south = church.at(18.5, 3.9, 0, 90)
    opening(south, rectangle(1, 1.35, 2.6, 3.3), GRANITE_LIGHT, srgb("3c5a4c"), border=0.18, reach=0.06)
    opening(south, pointed_arch(1, 2.6, 8.6, 2.2, sides=3), GRANITE_LIGHT, GLASS, reach=0.1)
    opening(south, pointed_arch(1, 2.6, 15, 2.2, sides=3), GRANITE_LIGHT, GLASS, reach=0.24)
    for u in (5.4, 11.5, 18):
        buttress(south, u, 0.95, 1.1, 5.4)


def annex(church):
    """The low entrance squeezed between the front and the convent, under the tower."""
    ring = [(-4, 0.25), (0.1, 0.25), (0.1, 4.6), (-4, 4.6)]
    prism(church, ring, FOOT, 8.4, GRANITE, lid=False)
    face = church.at(-3.75, 0.25)
    box(face, (0, -0.22, 8.15), (3.75, 0, 8.5), GRANITE_LIGHT, underside=True)
    box(face, (0, -0.16, 4.75), (3.75, 0, 4.98), GRANITE_LIGHT, underside=True)
    church.face([(-3.75, 0, 8.5), (0, 0, 8.5), (0, 0.9, 9.3), (-3.75, 0.9, 9.3)], MOSS)
    ashlar(face, 0.05, 2.9, 0.1, 4.7, block=1.1)
    block(face, rectangle(2.5, 1.75, 1.55, 5.75), GRANITE_LIGHT, 0.06)
    opening(face, rectangle(1, 0.95, 1.65, 6.1), GRANITE_LIGHT, OPENING, border=0.16, reach=0.14)
    opening(face, rectangle(1.25, 2.4, 2.1, 0.45), GRANITE_LIGHT, DOOR, border=0.16, reach=0.08)
    for i in range(3):
        box(face, (0.9, -0.35 - 0.33 * i, -0.2), (3.1, 0, 0.45 - 0.15 * i), GRANITE_LIGHT)


def tower(middle):
    half = 1.95
    ring = [(-half, -half), (half, -half), (half, half), (-half, half)]
    prism(middle, ring, FOOT, 15.2, GRANITE, lid=False)
    for wall, length in wall_frames(middle, ring):
        ashlar(wall, 0, length, 9.4, 15.1, course=0.62, block=1.3)
    cornice(middle, ring, 15.1, 0.4, 0.3)
    belfry(middle, half - 0.12, 15.5, 4.3)
    top = middle.at(0, 0, 20.2)
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        box(top, (1.75 * x - 0.24, 1.75 * y - 0.24, 0), (1.75 * x + 0.24, 1.75 * y + 0.24, 0.6), GRANITE)
        finial(top, 1.75 * x, 1.75 * y, 0.6, 1, GRANITE)
    lathe(top, [(1.5, 0), (1.5, 1.2), (1.62, 1.25), (1.62, 1.4), (1.45, 1.45)], 12, GRANITE)
    dome(top.at(0, 0, 1.45), 1.45, 1.75, 12, GRANITE, steps=4)
    lathe(top.at(0, 0, 3.05), [(0.45, 0), (0.3, 0.3), (0.3, 0.55), (0.14, 0.65), (0.27, 0.85), (0.14, 1.08), (0, 1.12)], 8, GRANITE_LIGHT)
    iron_cross(top, 0, 0, 4.1, 1.7)


def crossing(church):
    start, end = CROSSING
    slope = 0.5
    for left, right in ((WIDTH - 1, SOUTH_ARM), (NORTH_ARM, 1)):
        ring = [(left, start), (right, start), (right, end), (left, end)]
        prism(church, ring, FOOT, ARM_EAVES, GRANITE, lid=False)
        pitched_roof(church, ring, ARM_EAVES, slope, overhang=0.45, gables=(1, 3), row=2, wall=GRANITE)
        for wall, length in wall_frames(church, ring):
            if length < 10.5 and left > 0:
                corbel_table(wall, 0, length, ARM_EAVES - 0.03)
    south = church.at(SOUTH_ARM, (start + end) / 2, 0, 90)
    ridge = ARM_EAVES + slope * (end - start) / 2
    for side in (-1, 1):
        beam(south, (side * 5.6, 0.1, ARM_EAVES - 0.05), (0, 0.1, ridge + 0.15), 0.6, GRANITE_DARK)
        buttress(south, side * 4.8, 1.2, 1.1, 12.5)
    stone_cross(south, 0, 0.1, ridge + 0.3, 1.2)
    opening(south, pointed_arch(1.8, 6, 0, 5), GRANITE_LIGHT, GLASS, border=0.35)
    lantern = [(-0.3, start), (WIDTH + 0.3, start), (WIDTH + 0.3, end), (-0.3, end)]
    prism(church, lantern, FOOT, LANTERN_EAVES, GRANITE, lid=False)
    pitched_roof(church, lantern, LANTERN_EAVES, 0.42, overhang=0.5, row=2)
    for wall, length in wall_frames(church, lantern):
        corbel_table(wall, 0, length, LANTERN_EAVES - 0.18)
    west = church.at(0, start)
    opening(west, pointed_arch(0.8, 1.5, WIDTH - 1.8, 15.7, sides=3), GRANITE_LIGHT, OPENING, border=0.14, reach=0.06)


def main_apse(base):
    """Tall traceried lancets between stepped buttresses."""
    ring = [(-6.2, -0.5), (6.2, -0.5), (6.2, 3.6), (4.7, 6.8), (1.9, 8.8), (-1.9, 8.8), (-4.7, 6.8), (-6.2, 3.6)]
    prism(base, ring, FOOT, APSE_EAVES, GRANITE, lid=False)
    pitched_roof(base, ring, APSE_EAVES, 0.42, overhang=0.55, gables=(0,), row=2, wall=GRANITE)
    for wall, length in wall_frames(base, ring)[1:]:
        corbel_table(wall, 0, length, APSE_EAVES - 0.18, 0.8)
        middle = length / 2
        block(wall, pointed_arch(2.5, 12.6, middle, 1.8, sides=3), GRANITE_LIGHT, 0.06)
        panel(wall, pointed_arch(2.1, 12.2, middle, 2, sides=3), GRANITE, 0.075)
        opening(wall.at(0, -0.05), pointed_arch(1.45, 11.4, middle, 2.2, sides=3), GRANITE_LIGHT, GLASS, border=0.16, reach=0.12)
        for u in (-0.72, 0, 0.72):
            beam(wall, (middle + u, -0.1, 2.2), (middle + u, -0.1, 12.2), 0.12, GRANITE_LIGHT, caps=False)
        hoop(wall.at(middle, 0, 12.35), 0.26, 0.42, 0.13, GRANITE_LIGHT, 10)
    for x, y in ring[2:]:
        outward = degrees(atan2(y - 1.5, x))
        buttress(base.at(x * 0.98, y * 0.98, 0, outward + 90), 0, 1, 1.5, APSE_EAVES - 1)


def side_apse(base):
    ring = [(-2, -0.5), (2, -0.5), (2, 2.3), (1, 3.9), (-1, 3.9), (-2, 2.3)]
    prism(base, ring, FOOT, 7.4, GRANITE, lid=False)
    pitched_roof(base, ring, 7.4, 0.5, overhang=0.4, gables=(0,), row=2, wall=GRANITE)
    for wall, length in wall_frames(base, ring)[1:]:
        corbel_table(wall, 0, length, 7.22, 0.8)
        block(wall, pointed_arch(1.2, 4, length / 2, 2.4, sides=2), GRANITE_LIGHT, 0.12)
        panel(wall, pointed_arch(0.8, 3.6, length / 2, 2.6, sides=2), GLASS, 0.14)
