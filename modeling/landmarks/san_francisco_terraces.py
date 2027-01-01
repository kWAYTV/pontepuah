"""Terraces, stairs and railed walls between San Francisco and the garden below it."""
from math import ceil, cos, hypot, pi, sin

from shapes.palette import GRANITE_LIGHT, GRASS, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import ashlar
from shapes.walls import along

FOOT = -7.5
GARDEN, UPPER = -5.2, -1.6
WALL = srgb("7f7664")
WALL_JOINT = srgb("645c4d")
PAVING = srgb("978d7c")
STEP = srgb("a2977f")
STEP_SHADE = srgb("8a806c")
RAIL_GREEN = srgb("2f5c49")

# In the church's plan: u to the south along its front, v towards the apses.
EDGE = 5.5
MAIN_STAIR = (-26, -14.6)
CHURCH_STAIR = 3.2
RAMP = (12.6, 48.6)
RAMP_SIDES = (-6, -1.2)
OLD_WALL = 4.1
TERRACE_END = -42
RAIL_LINE = -5.75
STAIR_WALL = CHURCH_STAIR + 0.2
FLIGHTS, RISERS, TREAD = 8, 4, 0.42
STAIR_REACH = 9
FLARE = (2 + STAIR_REACH - EDGE) * 0.75
CHURCH_STAIR_FOOT = -10.4


def terraces(church, ground):
    """`ground` tells the height of the land at a point of the plan."""
    upper_terrace(church)
    main_stair(church)
    church_terrace(church)
    long_stair(church, ground)


def walkways(walkway, ground):
    """The same terraces and stairs as people walk them: each flight is one slope."""
    first, last = MAIN_STAIR
    top, bottom = 2, 2 + STAIR_REACH
    at_edge = UPPER + (GARDEN - UPPER) * (EDGE - top) / STAIR_REACH
    flat = lambda level, *ring: walkway.floor(*[(*point, level) for point in ring])
    flat(UPPER, (-4.3, TERRACE_END), (0.5, TERRACE_END + 0.5), (EDGE, -36.6), (EDGE, first), (-4.3, first))
    flat(UPPER, (-4.3, first), (top, first), (top, last), (-4.3, last))
    flat(UPPER, (-4.3, last), (EDGE, last), (EDGE, CHURCH_STAIR_FOOT), (-4.3, CHURCH_STAIR_FOOT))
    flat(UPPER, (STAIR_WALL, CHURCH_STAIR_FOOT), (EDGE, CHURCH_STAIR_FOOT), (EDGE, RAIL_LINE), (STAIR_WALL, RAIL_LINE))
    walkway.floor((top, first, UPPER), (bottom, first, GARDEN), (bottom, last, GARDEN), (top, last, UPPER))
    for side, away in ((first, -1), (last, 1)):
        spread = [(EDGE - 0.4, side + away * FLARE), *[(u, side + away * v) for u, v in reversed(rounded_corner(bottom))]]
        walkway.floor((EDGE, side, at_edge), *[(*point, GARDEN) for point in spread])
    walkway.floor((-4.3, CHURCH_STAIR_FOOT, UPPER), (STAIR_WALL, CHURCH_STAIR_FOOT, UPPER), (STAIR_WALL, -5, 0), (-4.3, -5, 0))
    flat(0, (-4.3, -5), (STAIR_WALL, -5), (STAIR_WALL, RAIL_LINE), (RAMP[0], RAIL_LINE), (RAMP[0], OLD_WALL), (-4.3, OLD_WALL))
    line = slope_line()
    for (u, high), (w, low) in zip(line, line[1:]):
        walkway.floor((u, RAIL_LINE, high), (w, RAIL_LINE, low), (w, RAMP_SIDES[1], low), (u, RAMP_SIDES[1], high))
    for quad in bank_faces(ground):
        walkway.floor(*quad)
    walkway.rail(*[(*point, UPPER) for point in ((-4.3, TERRACE_END), (0.5, TERRACE_END + 0.5), (EDGE, -36.6), (EDGE, first), (top, first))])
    walkway.rail(*[(*point, UPPER) for point in ((top, last), (EDGE, last), (EDGE, RAIL_LINE))])
    walkway.rail((STAIR_WALL, CHURCH_STAIR_FOOT, UPPER), (STAIR_WALL, -5, 0), (STAIR_WALL, RAIL_LINE, 0), (RAMP[0], RAIL_LINE, 0), *[(u, RAIL_LINE, level) for u, level in line[1:]])


def slope_line():
    """How the long stair falls: a slope over each group of steps, then its landing."""
    pitch, drop = (RAMP[1] - RAMP[0]) / FLIGHTS, GARDEN / FLIGHTS
    line = [(RAMP[0], 0)]
    for flight in range(FLIGHTS):
        start = RAMP[0] + flight * pitch
        line += [(start + TREAD * RISERS, drop * (flight + 1)), (start + pitch, drop * (flight + 1))]
    return line


def rounded_corner(edge):
    """The round end of a step whose straight front is at `edge`, for the side where v grows."""
    flare = max(0, edge - EDGE) * 0.75
    return [(edge - flare + flare * sin(a * pi / 6), flare * cos(a * pi / 6)) for a in range(4)]


def upper_terrace(church):
    first, last = MAIN_STAIR
    for ring in (
        [(-4.3, -42), (0.5, -41.5), (EDGE, -36.6), (EDGE, first), (-4.3, first)],
        [(-4.3, first), (2, first), (2, last), (-4.3, last)],
        [(-4.3, last), (EDGE, last), (EDGE, -5.9), (-4.3, -5.9)],
    ):
        prism(church, ring, FOOT, UPPER, WALL, lid=False)
        church.face([(*p, UPPER) for p in ring], PAVING)
    faced_wall(church, (EDGE, first), (EDGE, -36.6), UPPER)
    faced_wall(church, (EDGE, -5.9), (EDGE, last), UPPER)
    inset = EDGE - 0.25
    railing(church, [(-4, -41.6), (0.4, -41.2), (inset, -36.4), (inset, -33), (inset, -29.6), (inset, first - 0.3)], UPPER, urns=(5,))
    railing(church, [(inset, last + 0.3), (inset, -11.8), (inset, -9), (inset, -6.3)], UPPER, urns=(0, 1, 2))


def faced_wall(church, start, end, top):
    wall, length = along(church, start, end)
    ashlar(wall, 0.05, length, GARDEN - 0.3, top - 0.2, WALL_JOINT, 0.6, 1.4)
    box(wall, (0, -0.1, top - 0.2), (length, 0.45, top + 0.06), GRANITE_LIGHT, underside=True)


def main_stair(church):
    """Down from the convent's door to the garden, spreading in round steps at its foot."""
    first, last = MAIN_STAIR
    count = 20
    rise = (UPPER - GARDEN) / count
    for i in range(count):
        edge = 2 + STAIR_REACH / count * (i + 1)
        level = UPPER - rise * (i + 1)
        corner = rounded_corner(edge) if edge > EDGE else [(edge, 0)]
        nose = [*[(u, first - v) for u, v in corner], *[(u, last + v) for u, v in reversed(corner)]]
        back = (EDGE - 0.4 if edge > EDGE else 1.9, max(0, edge - EDGE) * 0.75)
        color = STEP if i % 2 else STEP_SHADE
        church.face([(back[0], first - back[1], level), *[(*p, level) for p in nose], (back[0], last + back[1], level)], color)
        bottom = level - rise if i < count - 1 else FOOT
        for a, b in zip(nose, nose[1:]):
            church.face([(*a, bottom), (*b, bottom), (*b, level), (*a, level)], color)


def church_terrace(church):
    ring = [(-4.1, -5), (CHURCH_STAIR, -5), (CHURCH_STAIR, -6), (RAMP[0], -6), (RAMP[0], OLD_WALL), (-4.1, OLD_WALL)]
    prism(church, ring, FOOT, 0, WALL, lid=False)
    church.face([(*p, 0) for p in ring], PAVING)
    faced_wall(church, (CHURCH_STAIR, -6), (RAMP[0], -6), 0)
    count = 11
    for i in range(count):
        box(church, (-4.1, -5.4 - 0.5 * i, FOOT), (CHURCH_STAIR, -4.9, UPPER * (i + 1) / count), STEP if i % 2 else STEP_SHADE)
    side = [(CHURCH_STAIR + 0.2, -10.8, UPPER), (CHURCH_STAIR + 0.2, -8, -0.95), (CHURCH_STAIR + 0.2, -5.7, 0)]
    for (u, near, low), (_, far, high) in zip(side, side[1:]):
        slanted_wall(church, (u, near, low + 0.15), (u, far, high + 0.15), 0.4)
    railing(church, side, None, balusters=False)
    railing(church, [(u, -5.75) for u in (CHURCH_STAIR + 0.3, 6.3, 9.4, RAMP[0])], 0)


def slanted_wall(church, start, end, thickness):
    half = thickness / 2
    for side in (-1, 1):
        face = [(start[0] + side * half, start[1], FOOT), (end[0] + side * half, end[1], FOOT), (end[0] + side * half, *end[1:]), (start[0] + side * half, *start[1:])]
        church.face(face if side > 0 else face[::-1], WALL)
    church.face([(start[0] - half, *start[1:]), (start[0] + half, *start[1:]), (end[0] + half, *end[1:]), (end[0] - half, *end[1:])], GRANITE_LIGHT)
    church.face([(start[0] - half, start[1], FOOT), (start[0] + half, start[1], FOOT), (start[0] + half, *start[1:]), (start[0] - half, *start[1:])], WALL)


def long_stair(church, ground):
    """The railed stair along the south side, in short flights with long landings."""
    near, far = RAMP_SIDES
    pitch = (RAMP[1] - RAMP[0]) / FLIGHTS
    rise = -GARDEN / (FLIGHTS * RISERS)
    levels = []
    for flight in range(FLIGHTS):
        start = RAMP[0] + flight * pitch
        for i in range(RISERS):
            top = -rise * (flight * RISERS + i + 1)
            end = start + TREAD * (i + 1) if i < RISERS - 1 else start + pitch
            levels.append((start + TREAD * i, end, top))
    for i, (left, right, top) in enumerate(levels):
        ring = [(left, near + 0.4), (right, near + 0.4), (right, far), (left, far)]
        above = 0 if i == 0 else levels[i - 1][2]
        color = STEP if i % 2 else STEP_SHADE
        church.face([(*p, top) for p in ring], color)
        church.face([(left, near + 0.4, top), (left, far, top), (left, far, above), (left, near + 0.4, above)], color)
    for flight in range(FLIGHTS):
        left = RAMP[0] + flight * pitch
        high, low = -rise * RISERS * flight, -rise * RISERS * (flight + 1)
        church.face([(left, near, FOOT), (left + pitch, near, FOOT), (left + pitch, near, low + 0.15), (left, near, high + 0.15)], WALL)
        if low - 0.1 > GARDEN + 0.4:
            ashlar(church.at(0, near), left, left + pitch, GARDEN - 0.3, low - 0.1, WALL_JOINT, 0.6, 1.4)
        church.face([(left, near, high + 0.15), (left + pitch, near, low + 0.15), (left + pitch, near + 0.45, low + 0.15), (left, near + 0.45, high + 0.15)], GRANITE_LIGHT)
        church.face([(left + pitch, near + 0.45, FOOT), (left, near + 0.45, FOOT), (left, near + 0.45, high + 0.15), (left + pitch, near + 0.45, low + 0.15)], WALL)
    railing(church, [(RAMP[0] + pitch * i, near + 0.22, -rise * RISERS * i + 0.12) for i in range(FLIGHTS + 1)], None)
    for quad in bank_faces(ground):
        church.face(quad, GRASS)


def bank_faces(ground):
    """Grass between the long stair and the old wall of the churchyard, level with the stair along its edge."""
    near, far = RAMP_SIDES[1], OLD_WALL
    middle = (near + far) / 2
    sections = []
    line = slope_line()
    for u, level in line:
        clear = 0.03 if u == line[-1][0] else 0.25
        outer = max(level, ground(u, far) + clear)
        sections.append(((u, near, level), (u, middle, max((level + outer) / 2, ground(u, middle) + clear)), (u, far, outer)))
    return [(a, c, d, b) for before, after in zip(sections, sections[1:]) for a, b, c, d in ((before[0], before[1], after[0], after[1]), (before[1], before[2], after[1], after[2]))]


def railing(church, points, level, urns=(), balusters=True):
    """Green ironwork between stone piers. Points carry their own height when `level` is None."""
    points = [(*p, level) for p in points] if level is not None else points
    for i, (u, v, z) in enumerate(points):
        pier = church.at(u, v, z)
        box(pier, (-0.24, -0.24, 0), (0.24, 0.24, 1.15), GRANITE_LIGHT)
        box(pier, (-0.32, -0.32, 1.15), (0.32, 0.32, 1.32), GRANITE_LIGHT, underside=True)
        if i in urns:
            lathe(pier, [(0.2, 1.32), (0.08, 1.5), (0.1, 1.6), (0.3, 1.85), (0.27, 2), (0.36, 2.1), (0, 2.02)], 8, RAIL_GREEN)
        else:
            lathe(pier, [(0.28, 1.32), (0, 1.62)], 6, GRANITE_LIGHT)
    if not balusters:
        return
    for start, end in zip(points, points[1:]):
        for height, thickness in ((0.18, 0.05), (1, 0.07)):
            beam(church, (*start[:2], start[2] + height), (*end[:2], end[2] + height), thickness, RAIL_GREEN, sides=3, caps=False)
        count = ceil(hypot(end[0] - start[0], end[1] - start[1]) / 0.5)
        for i in range(1, count):
            u, v, z = (a + (b - a) * i / count for a, b in zip(start, end))
            beam(church, (u, v, z + 0.18), (u, v, z + 1), 0.04, RAIL_GREEN, sides=3, caps=False)
