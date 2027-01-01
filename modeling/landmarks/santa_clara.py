"""Convento de Santa Clara: the gothic church on its terrace over the street, and the convent wings around the garden behind."""
from math import atan2, cos, degrees, pi, sin

from shapes.corbels import corbel_table
from shapes.domes import dome
from shapes.facades import guard_rail, ledge, sash_window
from shapes.masonry import belfry, finial, iron_cross, stone_cross
from shapes.model import Model
from shapes.outlines import arc, circle, pointed_arch, rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, OPENING, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import ashlar, turned_balustrade
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, opening, panel, wall_frames
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, pillars, solid

# The plan runs from the north-west corner of the nave: u along the street towards the apse, v away from the street.
CORNER = (336.8, -167.9)
AHEAD = (0.957, 0.29)


def world(u, v):
    return CORNER[0] + AHEAD[0] * u - AHEAD[1] * v, CORNER[1] + AHEAD[1] * u + AHEAD[0] * v


NAVE = [(-1.4, 0), (32.7, 0), (32.7, 12.3), (-1.4, 12.3)]
APSE = [(32.6, 1.2), (36.3, 1.5), (39.3, 3.5), (40.7, 7), (39.3, 10.3), (36.4, 12), (32.6, 12)]
WEST_WING = [(-1.4, 9), (8.5, 9), (8.5, 67.2), (-1.4, 67.7)]
PAVILION = [(-24.9, 8.5), (-7.2, 8.8), (-7.2, 39.4), (-24.9, 39.6)]
LINK = [(-7.3, 8.8), (-1.3, 9.1), (-1.8, 23), (-7.3, 23)]
GATEHOUSE = [(-11.6, -9.7), (-2.7, -8.7), (0, 0), (-11.2, 0.7)]
EAST_WING = [(30.2, 16.3), (32.7, 12), (37.5, 11.5), (37, 49), (29.9, 48.6)]
STREET_HOUSE = [(37.6, 8), (48.8, 8.3), (47.3, 27.7), (37.4, 27.3)]
FAR_HOUSE = [(47, 21.2), (56, 21.5), (54.8, 34.6), (46.4, 34.4)]
TERRACE = [(5, -3.7), (34, -4), (41, -1.6), (45.6, 4), (47, 8.4), (40, 10), (33, 2), (5, 0.2)]
TERRACE_LEVEL = -0.12
TERRACE_STEPS, TREAD, RISER = 6, 0.4, 0.17
PILASTERS = (25.6, 21.1, 18.5, 14.6)
GALLERY = (8.5, 30.2, 12.3, 16.3)
GALLERY_FLOOR = 1.32
COLUMNS = 9


def gallery_columns():
    left, right, _, front = GALLERY
    return [(left + 1 + (right - left - 2) * i / (COLUMNS - 1), front - 0.3) for i in range(COLUMNS)]


SITE = Site(
    x=335,
    z=-143,
    references=["9780004NG2998S"],
    collision=[
        *[solid(world, ring) for ring in (NAVE, APSE, WEST_WING, PAVILION, LINK, GATEHOUSE, EAST_WING, STREET_HOUSE, FAR_HOUSE)],
        *pillars(world, [(u, -0.6) for u in PILASTERS], 0.8, 0.6),
        *pillars(world, gallery_columns(), 0.25, 0.25),
    ],
)
GROUND = Ground("santa-clara", SITE)

# Heights are measured from the floor of the church, given here above the sea.
FLOOR = 7.5
FOOT = -3.5
EAVES, APSE_EAVES = 10.3, 12.3
SLOPE = 0.42
DOOR = srgb("1d5a41")
FRAME = srgb("3f6b56")
GLASS = srgb("5f6d78")
LEAD = srgb("38414e")
WHITE = srgb("dedfd8")
MOSS = srgb("6d6b45")
GRASS = srgb("6f8a45")


def walkways():
    """The terrace along the church with its steps, and the gallery on the garden."""
    walkway = Walkway(SITE, world, FLOOR - GROUND.foot)
    level = TERRACE_LEVEL
    start, reach, drop = TERRACE[0][0], TERRACE_STEPS * TREAD, TERRACE_STEPS * RISER
    walkway.floor((start - reach, -3.6, level - drop), (start, -3.6, level), (start, 0, level), (start - reach, 0, level - drop))
    walkway.floor(*[(*p, level) for p in ((5, -3.7), (34, -4), (33, 2), (5, 0.2))])
    walkway.floor(*[(*p, level) for p in ((33, 2), *TERRACE[1:6])])
    walkway.rail((start - reach, -3.6, level - drop), *[(*p, level) for p in TERRACE[:5]])
    left, right, back, front = GALLERY
    walkway.floor(*[(u, v, GALLERY_FLOOR) for u, v in ((left, back), (right, back), (right, front), (left, front))])


walkways()


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*CORNER), SITE.local(*world(10, 0)), FLOOR - GROUND.foot)
    volume(plan, NAVE, EAVES, gables=(1, 3), overhang=0.35)
    street_side(plan)
    apse(plan)
    west_gable(plan)
    cloister_side(plan)
    convent(plan)
    pavilion(plan)
    bell_tower(plan.at(-4.6, -12.4))
    terrace(plan)
    return {"santa-clara": model}


def flat(ring):
    return [(u, -v) for u, v in reversed(ring)]


def wall_between(plan, start, end):
    return along(plan, (start[0], -start[1]), (end[0], -end[1]))


def volume(plan, ring, eaves, slope=SLOPE, gables=(), overhang=0.4):
    prism(plan, flat(ring), FOOT, eaves, GRANITE, lid=False)
    pitched_roof(plan, flat(ring), eaves, slope, overhang=overhang, gables=gables, row=1.6, wall=GRANITE)


def street_side(plan):
    """Two portals under round arches, tied together by tall pilasters."""
    end = NAVE[1][0]
    wall, length = wall_between(plan, NAVE[1], NAVE[0])
    corbel_table(wall, 0.3, length, EAVES - 0.05, 1.15)
    ashlar(wall, 0.4, length, 0.3, EAVES - 0.8, course=0.95, block=1.9)
    ledge(wall, 0.6, end - PILASTERS[-1], 5.85, 0.16, 0.18)
    for u in PILASTERS:
        pilaster(wall, end - u)
    portal(wall, end - 23.35, pointed_arch(1.65, 3.6, end - 23.35, 0.15, sides=5), 1.65, 3.6, carved=True)
    round_door = [(end - 17.55, 0.15), (end - 15.55, 0.15), *arc(1, 10, 0, pi, end - 16.55, 2.95)]
    portal(wall, end - 16.55, round_door, 2, 3.8, carved=False)
    for u in (29.4, 16.55):
        traceried_window(wall, end - u, 6.15, 2.75, 0.95)
    saint = end - 19.8
    box(wall, (saint - 0.5, -0.7, FOOT), (saint + 0.5, 0, 2.6), GRANITE)
    lathe(wall.at(saint, -0.4), [(0.26, 2.6), (0.2, 3.3), (0.24, 3.5), (0.12, 3.6), (0.14, 3.85), (0, 3.95)], 7, GRANITE_DARK)
    for u in (end - 10.6, end - 3.4):
        block(wall, rectangle(1.3, 1.4, u, 8.2), GRANITE_LIGHT, 0.06)
        panel(wall, rectangle(1, 1.15, u, 8.35), OPENING, 0.075)
        for x in (-0.25, 0, 0.25):
            panel(wall, rectangle(0.04, 1.15, u + x, 8.35), DOOR, 0.09)
    opening(wall, rectangle(0.55, 0.9, end - 8.6, 3.9), GRANITE_LIGHT, OPENING, border=0.14, reach=0.06)
    stepped_buttress(wall.at(0.7), 0.5, ((1.5, FOOT, 4.4), (1.1, 4.4, 6.9), (0.7, 6.9, 8.6)))


def pilaster(wall, u):
    box(wall, (u - 0.85, -1.25, FOOT), (u + 0.85, 0, 0.9), GRANITE_DARK)
    box(wall, (u - 0.76, -1.1, 0.9), (u + 0.76, 0, 2.95), GRANITE)
    box(wall, (u - 0.86, -1.25, 2.95), (u + 0.86, 0, 3.2), GRANITE_LIGHT, underside=True)
    box(wall, (u - 0.55, -0.62, 3.2), (u + 0.55, 0, 9.85), GRANITE)
    box(wall, (u - 0.63, -0.72, 9.05), (u + 0.63, 0, 9.25), GRANITE_LIGHT, underside=True)
    box(wall, (u - 0.78, -0.9, 9.85), (u + 0.78, 0, 10.25), GRANITE_LIGHT, underside=True)
    box(wall, (u - 0.85, -0.98, 10.25), (u + 0.85, 0, 10.42), srgb("a4644e"), underside=True)


def portal(wall, u, door, width, height, carved):
    """A deep round arch in front of the church wall, with the doorway at its back."""
    half, clear, spring, top, depth = 1.85, 1.6, 2.95, 5.35, 0.85
    arch = arc(clear, 10, 0, pi, u, spring)
    middle = len(arch) // 2
    face = wall.at(0, -depth)
    face.face([(x, 0, z) for x, z in [(u + half, FOOT), (u + half, top), (u, top), *arch[middle::-1], (u + clear, FOOT)]], GRANITE)
    face.face([(x, 0, z) for x, z in [(u - half, FOOT), (u - clear, FOOT), *arch[: middle - 1 : -1], (u, top), (u - half, top)]], GRANITE)
    lip = [(u + clear, 0), *arch, (u - clear, 0)]
    for (x0, z0), (x1, z1) in zip(lip, lip[1:]):
        wall.face([(x0, -depth, z0), (x1, -depth, z1), (x1, 0, z1), (x0, 0, z0)], GRANITE_LIGHT)
    outer = arc(clear + 0.35, 10, 0, pi, u, spring)
    for a, b, c, d in zip(outer, outer[1:], arch, arch[1:]):
        face.face([(x, -0.04, z) for x, z in (a, b, d, c)], GRANITE_LIGHT)
    box(wall, (u - half, -1.15, top), (u + half, 0, top + 0.25), GRANITE_LIGHT, underside=True)
    wall.face([(u - half, -1.15, top + 0.25), (u + half, -1.15, top + 0.25), (u + half, 0, top + 0.45), (u - half, 0, top + 0.45)], MOSS)
    if carved:
        for step, (r, color) in enumerate(((1.5, GRANITE_DARK), (1.3, GRANITE_LIGHT), (1.1, GRANITE))):
            order = [(u - r, 0), (u + r, 0), *arc(r, 10, 0, pi, u, spring - step * 0.05)]
            panel(wall, order, color, 0.05 + step * 0.03)
        for i in range(9):
            angle = pi * (i + 0.5) / 9
            panel(wall, circle(0.11, 5, u + 1.4 * cos(angle), spring + 1.4 * sin(angle)), GRANITE_LIGHT, 0.07)
        for i in range(8):
            angle = pi * (i + 0.5) / 8
            x, z = cos(angle), sin(angle)
            figure = [(1.13, -0.13), (1.27, -0.13), (1.27, 0.13), (1.13, 0.13)]
            panel(wall, [(u + r * x - s * z, spring + r * z + s * x) for r, s in figure], GRANITE, 0.1)
        for side in (-1, 1):
            for r in (1.18, 1.42):
                shaft = u + side * r
                beam(wall, (shaft, -0.2, 0.3), (shaft, -0.2, 2.65), 0.16, GRANITE_LIGHT, sides=5, caps=False)
                box(wall, (shaft - 0.12, -0.34, 2.65), (shaft + 0.12, 0, 2.95), GRANITE_LIGHT, underside=True)
                box(wall, (shaft - 0.12, -0.34, 0), (shaft + 0.12, 0, 0.3), GRANITE_LIGHT)
    else:
        panel(wall, [(u - 1.35, 0), (u + 1.35, 0), *arc(1.35, 10, 0, pi, u, spring)], GRANITE_LIGHT, 0.06)
    panel(wall, door, DOOR, 0.13)
    panel(wall, rectangle(0.05, height - 0.1, u, 0.15), srgb("0f3325"), 0.145)
    for x in (-0.25, 0.25):
        for z in (0.55, 1.3, 2.05):
            middle = u + x * width
            panel(wall, [(middle, z), (middle + 0.26, z + 0.33), (middle, z + 0.66), (middle - 0.26, z + 0.33)], srgb("2b7354"), 0.15)
    box(wall, (u - 1.55, -1, -0.4), (u + 1.55, 0, 0.13), GRANITE_LIGHT)


def traceried_window(wall, u, v, height, width):
    block(wall, pointed_arch(width + 0.9, height + 0.55, u, v - 0.2), GRANITE_LIGHT, 0.1)
    panel(wall, pointed_arch(width + 0.45, height + 0.3, u, v), GRANITE_DARK, 0.115)
    panel(wall, pointed_arch(width, height, u, v), LEAD, 0.13)
    panel(wall, rectangle(0.1, height * 0.68, u, v), GRANITE_LIGHT, 0.145)
    panel(wall, circle(width * 0.3, 8, u, v + height * 0.76), GRANITE_LIGHT, 0.15)
    panel(wall, circle(width * 0.17, 6, u, v + height * 0.76), LEAD, 0.165)


def stepped_buttress(wall, half, stages):
    """Each stage, given as (reach, bottom, top), ends in a sloping cap."""
    for reach, bottom, top in stages:
        box(wall, (-half, -reach, bottom), (half, 0.3, top), GRANITE)
        lip = half + 0.05
        edge = -reach - 0.08
        wall.face([(-lip, edge, top), (lip, edge, top), (lip, 0.1, top + 0.55), (-lip, 0.1, top + 0.55)], GRANITE_DARK)
        wall.face([(lip, edge, top), (lip, 0.1, top), (lip, 0.1, top + 0.55)], GRANITE)
        wall.face([(-lip, edge, top), (-lip, 0.1, top + 0.55), (-lip, 0.1, top)], GRANITE)


def apse(plan):
    prism(plan, flat(APSE), FOOT, APSE_EAVES, GRANITE, lid=False)
    pitched_roof(plan, flat(APSE), APSE_EAVES, 0.5, overhang=0.5, row=1.2)
    lathe(plan.at(36, -6.7, APSE_EAVES + 2.45), [(0.3, 0), (0.2, 0.3), (0.35, 0.6), (0, 0.9)], 6, GRANITE_LIGHT)
    middle = (35.4, 6.7)
    for start, end in list(zip(APSE, APSE[1:]))[:5]:
        wall, length = wall_between(plan, end, start)
        corbel_table(wall, 0, length, APSE_EAVES - 0.05, 0.7)
        ledge(wall, 0, length, 3.35, 0.2, 0.22)
        u = length / 2
        block(wall, pointed_arch(2.15, 7.9, u, 3.6), GRANITE_LIGHT, 0.12)
        panel(wall, pointed_arch(1.7, 7.45, u, 3.8), GRANITE_DARK, 0.135)
        panel(wall, pointed_arch(1.35, 7.1, u, 3.95), GRANITE_LIGHT, 0.15)
        panel(wall, pointed_arch(1.05, 6.8, u, 3.95), LEAD, 0.165)
        panel(wall, rectangle(0.12, 5.9, u, 3.95), GRANITE_LIGHT, 0.18)
        panel(wall, circle(0.3, 8, u, 10), GRANITE_LIGHT, 0.19)
        panel(wall, circle(0.17, 6, u, 10), LEAD, 0.205)
    for u, v in APSE[1:-1]:
        outward = degrees(atan2(-(v - middle[1]), u - middle[0]))
        stepped_buttress(plan.at(u, -v, 0, outward + 90), 0.42, ((1.35, FOOT, 3.4), (1.05, 3.4, 8), (0.7, 8, 10.6)))


def west_gable(plan):
    wall, _ = wall_between(plan, NAVE[0], NAVE[3])
    opening(wall, circle(1.05, 16, 6, 7.2), GRANITE_LIGHT, WHITE, border=0.3, reach=0.14)
    panel(wall, circle(0.95, 16, 6, 7.2), GLASS, 0.055)
    for turn in range(4):
        x, z = 0.95 * cos(turn * pi / 4), 0.95 * sin(turn * pi / 4)
        panel(wall, [(6 - x + 0.03 * z, 7.2 - z - 0.03 * x), (6 + x + 0.03 * z, 7.2 + z - 0.03 * x), (6 + x - 0.03 * z, 7.2 + z + 0.03 * x), (6 - x - 0.03 * z, 7.2 - z + 0.03 * x)], WHITE, 0.07)
    sash_window(wall, rectangle(1.9, 1.8, 6, 1.2), (5, 4), WHITE, GLASS, 0.06, 0.15)
    stone_cross(plan, NAVE[0][0], -6, EAVES + SLOPE * 6 + 0.1, 1.5, turn=90)


def cloister_side(plan):
    """An open gallery of columns under a storey of small windows, with a balustraded walk on top."""
    left, right, back, front = GALLERY
    low, top = 3.6, 7
    prism(plan, flat([(left, back - 0.3), (right, back - 0.3), (right, front), (left, front)]), low, top, GRANITE, underside=True)
    box(plan, (left, -front, FOOT), (right, -back, GALLERY_FLOOR), GRANITE_DARK)
    wall, length = wall_between(plan, (left, front), (right, front))
    ledge(wall, 0, length, top - 0.2, 0.3, 0.3)
    ledge(wall, 0, length, low - 0.12, 0.25, 0.08)
    ashlar(wall, 0, length, low + 0.3, top - 0.2, course=0.7, block=1.6)
    spots = [u - left for u, _ in gallery_columns()]
    for u in spots:
        lathe(wall.at(u, 0.3), [(0.26, GALLERY_FLOOR), (0.17, GALLERY_FLOOR + 0.2), (0.15, low - 0.35), (0.27, low - 0.1)], 7, GRANITE_LIGHT)
    for u in [(a + b) / 2 for a, b in zip(spots, spots[1:])]:
        pane(wall, 0.95, 1.05, u, 5.05, (2, 2))
        box(wall, (u - 0.65, -0.18, 6.18), (u + 0.65, 0, 6.35), GRANITE_LIGHT, underside=True)
    turned_balustrade(wall, (0, -0.05), (length, -0.05), top + 0.1, 0.95, 1)
    for i in range(6):
        u = 0.25 + (length - 0.5) * i / 5
        box(wall, (u - 0.2, -0.25, top + 0.1), (u + 0.2, 0.15, top + 1.15), GRANITE_LIGHT)
    cross = plan.at(23, -27)
    base = 1.45
    lathe(cross, [(0.7, FOOT), (0.7, base + 0.2), (0.4, base + 0.6), (0.2, base + 0.9), (0.15, base + 3), (0.3, base + 3.2), (0.3, base + 3.35)], 8, GRANITE_LIGHT)
    stone_cross(cross, 0, 0, base + 3.3, 1.1)


def pane(wall, width, height, u, v, panes=(2, 3), frame=FRAME):
    sash_window(wall, rectangle(width, height, u, v), panes, frame, GLASS, 0.07, 0.13)


def rows(plan, start, end, count, sills, width=0.95, height=1.35):
    wall, length = wall_between(plan, start, end)
    for i in range(count):
        for v in sills:
            pane(wall, width, height, length * (i + 0.5) / count, v)
    return wall, length


def convent(plan):
    volume(plan, WEST_WING, 9.6, gables=(0, 2))
    rows(plan, WEST_WING[2], (8.5, 16.3), 14, (4.1, 7.5))
    wall, length = rows(plan, WEST_WING[3], WEST_WING[2], 3, (5.2, 7.7))
    pane(wall, 0.8, 1, length / 2, 10)
    rows(plan, (-1.4, 40), WEST_WING[3], 8, (5.2, 7.7))
    volume(plan, LINK, 11.6, 0.35)
    volume(plan, GATEHOUSE, 10.4, 0.4)
    for start, end in ((GATEHOUSE[1], GATEHOUSE[0]), (GATEHOUSE[2], GATEHOUSE[1])):
        wall, length = rows(plan, start, end, 2, (3.8, 7.3), 1.1, 1.7)
        ledge(wall, 0, length, 2.8, 0.2, 0.1)
    opening(wall, rectangle(1.5, 2.7, length / 2, -0.5), GRANITE_LIGHT, srgb("4b3425"), border=0.25, reach=0.1)
    volume(plan, EAST_WING, 7.3, 0.35)
    rows(plan, EAST_WING[0], EAST_WING[4], 9, (5,))
    volume(plan, STREET_HOUSE, 8.4, 0.35)
    wall, length = wall_between(plan, STREET_HOUSE[1], STREET_HOUSE[0])
    for u in (length - 3.3, 2.2):
        pane(wall, 1.1, 1.7, u, 3.9, (3, 4), DOOR)
    opening(wall, rectangle(1.2, 1, length - 3.7, 6.7), GRANITE_LIGHT, OPENING, border=0.12, reach=0.05)
    volume(plan, FAR_HOUSE, 6.6, 0.35)
    rows(plan, FAR_HOUSE[2], FAR_HOUSE[1], 4, (1, 4.2))
    rows(plan, FAR_HOUSE[3], FAR_HOUSE[2], 3, (1, 4.2))


def pavilion(plan):
    """The big west block, whose windows look out through iron cages."""
    eaves = 13.2
    prism(plan, flat(PAVILION), FOOT, eaves, GRANITE, lid=False)
    pitched_roof(plan, flat(PAVILION), eaves + 0.25, 0.4, overhang=0.7, row=1.6)
    a, b, c, d = PAVILION
    for start, end, count, caged in ((b, a, 5, (1, 2, 3)), (a, d, 7, (1, 2, 3, 4, 5, 6)), (d, c, 5, ())):
        wall, length = wall_between(plan, start, end)
        ashlar(wall, 0, length, 4.8, eaves - 0.5, course=1.1, block=2.6)
        ledge(wall, 0, length, 4.35, 0.22, 0.12)
        ledge(wall, 0, length, eaves - 0.3, 0.5, 0.35)
        for i in range(count):
            u = length * (i + 0.5) / count
            pane(wall, 1.15, 1.8, u, 6.2, (3, 4), WHITE)
            pane(wall, 1.15, 1.9, u, 10, (3, 4), WHITE)
            if i in caged:
                cage(wall, u, 9.6)
            panel(wall, rectangle(0.7, 0.6, u, 2.6), OPENING, 0.03)


def cage(wall, u, z):
    box(wall, (u - 1, -0.85, z - 0.2), (u + 1, 0, z), GRANITE_LIGHT, underside=True)
    for v in (z, z + 1.25):
        guard_rail(wall, u - 0.95, u + 0.95, -0.8, v, 1.25, 0.27)
        guard_rail(wall.at(u - 0.95, 0, 0, -90), 0, 0.8, 0, v, 1.25, 0.27)
        guard_rail(wall.at(u + 0.95, -0.8, 0, 90), 0, 0.8, 0, v, 1.25, 0.27)


def bell_tower(middle):
    half = 1.75
    ring = [(-half, -half), (half, -half), (half, half), (-half, half)]
    prism(middle, ring, 9, 14.2, GRANITE, lid=False)
    for wall, length in wall_frames(middle, ring):
        ledge(wall, -0.2, length + 0.2, 14.1, 0.3, 0.25)
    belfry(middle, half - 0.1, 14.4, 3.4)
    top = middle.at(0, 0, 18.2)
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        finial(top, 1.65 * x, 1.65 * y, 0, 0.95, GRANITE)
    lathe(top, [(1.35, -0.1), (1.35, 1.3), (1.48, 1.36), (1.48, 1.5), (1.33, 1.55)], 12, GRANITE)
    dome(top.at(0, 0, 1.55), 1.33, 1.15, 12, GRANITE, steps=3)
    lathe(top.at(0, 0, 2.65), [(0.3, 0), (0.3, 0.3), (0.42, 0.55), (0.4, 0.7), (0.12, 1.2), (0, 1.25)], 7, GRANITE_LIGHT)
    iron_cross(top, 0, 0, 3.8, 1.8)


def terrace(plan):
    """The paved and planted strip that holds the church above the street."""
    prism(plan, flat(TERRACE), FOOT, TERRACE_LEVEL, GRANITE_DARK)
    lawn = [(27.5, -3.4), (34, -3.7), (40.8, -1.3), (45.2, 4.1), (46.4, 8), (40.8, 8), (39.6, 3), (36.5, 0.9), (27.5, 0)]
    plan.face([(u, -v, TERRACE_LEVEL + 0.04) for u, v in reversed(lawn)], GRASS)
    edge = TERRACE[:5]
    for start, end in zip(edge, edge[1:]):
        wall, length = wall_between(plan, end, start)
        box(wall, (0, -0.12, -0.25), (length, 0.4, 0.15), GRANITE_LIGHT, underside=True)
        ashlar(wall, 0, length, -2.4, -0.3, course=0.45, block=1.1)
    for i in range(TERRACE_STEPS):
        front = TERRACE[0][0] - TREAD * (i + 1)
        box(plan, (front, 0, FOOT), (front + TREAD, 3.6, TERRACE_LEVEL - RISER * (i + 1)), GRANITE_LIGHT if i % 2 else GRANITE)
