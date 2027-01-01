"""Hospital Provincial: white wings framed in granite around a clock tower, with the later wards behind."""
from math import cos, pi, sin

from mathutils import Vector

from shapes.facades import quoins, segmental_arch, toothed_window
from shapes.lawn import lawn
from shapes.model import Model
from shapes.outlines import circle, edges, grow, rectangle, round_arch
from shapes.palette import CONCRETE, GLASS, GRANITE, GRANITE_DARK, GRANITE_LIGHT, IRON, PLASTER, WHITE, WOOD, srgb
from shapes.solids import beam, box, ellipsoid, lathe, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import FOUNDATION, along, block, opening, panel, wall_frames
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway

# The whole plan is square to the entrance, so it is written from there: u to the right, v towards the back.
DOOR = (558.55, 219.7)
RIGHT = (0.93743, 0.34816)


def exact(u, v):
    return DOOR[0] + u * RIGHT[0] - v * RIGHT[1], DOOR[1] + u * RIGHT[1] + v * RIGHT[0]


def world(u, v):
    x, z = exact(u, v)
    return round(x, 1), round(z, 1)


def rect(left, front, right, back):
    return [(left, front), (right, front), (right, back), (left, back)]


WARDS = [(-14.5, 77.4), (-10.3, 73.7), (-5.9, 73.4), (-5.9, 23.2), (6.6, 23.2), (6.6, 73.4), (9.9, 73.6), (14.2, 78.1), (14.3, 86.2), (9.7, 91), (1.6, 90.9), (-1.7, 87.6), (-11.1, 87.8), (-14.5, 84.5)]
FRONT = [(-5.4, 0), (5.5, 0), (5.5, 7.1), (24.6, 7.1), (24.6, -14.4), (35.8, -14.4), (35.8, 54.6), (24.9, 54.6), (24.9, 23.2), (-24.6, 23.2), (-24.6, 55.6), (-35.5, 55.6), (-35.5, -14.4), (-24.6, -14.4), (-24.6, 7.1), (-5.4, 7.1)]
SOUTH_WEST = rect(-35.4, 65.4, -24.4, 98.2)
SOUTH_EAST = [(24.2, 64.6), (35.5, 64.5), (35.8, 59.9), (43.1, 59.9), (43.1, 72.7), (67.2, 72.7), (67.2, 91.7), (75, 91.8), (73.9, 113), (63.5, 113), (61.3, 110.5), (45.5, 110.7), (43.3, 108.1), (28, 108.2), (22.6, 102.7), (22.6, 97.5), (24.2, 97.5)]
EAST = [(35.8, -14.6), (44, -14.6), (44.3, -3.5), (47.2, 17), (50, 36.2), (53.2, 65.5), (43.1, 65.5), (35.8, 59.9)]
STATUE = rect(-0.7, -22.4, 0.7, -21)

SITE = Site(
    x=world(0, 0)[0],
    z=world(0, 0)[1],
    references=["9976901NG3907N"],
    collision=[[world(*p) for p in ring] for ring in (FRONT, WARDS, SOUTH_WEST, SOUTH_EAST, EAST, STATUE)],
)
GROUND = Ground("hospital-provincial", SITE)

ENTRANCE = 0.05
# The way up to the door: platform, steps, landing and lower steps, as (v, height, half width).
PLATFORM = 6.2
APPROACH = ((-13.5, ENTRANCE, 5.5), (-20.5, -2.2, 6.1), (-23, -2.2, 6.2), (-26.5, -3.3, 6.8))
BAND, CORNICE, ATTIC = 4.5, 9.4, 12.2
WINDOW = srgb("6b808c")
BLIND = srgb("d9d6cc")
COPPER = srgb("6f9c86")
GLASS_ROOF = srgb("b4d3c6")
MODERN = srgb("d5cfc0")
STAIR = srgb("9a917f")
PAVING = srgb("8f8a80")
CALM_TILES = (srgb("a4664f"), srgb("9e614c"))


def walkways():
    """The rails end where the platform is level with the ground beside it."""
    walkway = Walkway(SITE, exact, 0)
    walkway.floor(*[(u, v, ENTRANCE) for u, v in rect(-PLATFORM, APPROACH[0][0], PLATFORM, 0)])
    for (v, high, half), (w, low, wide) in zip(APPROACH, APPROACH[1:]):
        walkway.floor((-wide, w, low), (wide, w, low), (half, v, high), (-half, v, high))
    for side, open_from in ((-1, -9), (1, -5)):
        walkway.rail((side * PLATFORM, open_from, ENTRANCE), (side * PLATFORM, APPROACH[0][0], ENTRANCE), *[(side * half, v, height) for v, height, half in APPROACH])


walkways()


def build():
    hospital = Model()
    # The model's own axes: x along u, y towards the entrance and beyond.
    plan = Model(hospital.faces, hospital.at(0, 0, 0, -20.375).frame)
    for left, front, right, back in ((-35.5, -14.4, -24.6, 7.1), (24.6, -14.4, 35.8, 7.1)):
        wing(plan, left, front, right, back, hidden=("back",))
    wing(plan, -35.5, 7.1, 35.8, 23.2, hidden=(), center=True)
    wing(plan, -35.5, 23.2, -24.6, 55.6, hidden=("front",))
    wing(plan, 24.9, 23.2, 35.8, 54.6, hidden=("front",))
    wing(plan, *SOUTH_WEST[0], *SOUTH_WEST[2], hidden=())
    for left in (-35.5, 25):
        stairwell(plan, left)
    pavilion(plan)
    tower(plan)
    canopy(plan)
    forecourt(hospital, plan)
    later_wards(plan)
    return {"hospital-provincial": hospital}


def flip(ring):
    """From the plan's v, which grows towards the back, to the model's y."""
    return [(u, -v) for u, v in ring]


def depth_under(ring):
    return min(GROUND.at(*world(*p)) for p in ring) + FOUNDATION


def wing(plan, left, front, right, back, hidden, center=False):
    ring = rect(left, front, right, back)
    base = depth_under(ring)
    prism(plan, flip(ring), base, -0.35, GRANITE, lid=False)
    prism(plan, flip(ring), -0.35, CORNICE, PLASTER, lid=False)
    names = ("back", "right", "front", "left")
    for name, (wall, length) in zip(names, wall_frames(plan, flip(ring))):
        if name in hidden:
            continue
        for z, height, reach in ((-0.5, 0.35, 0.14), (BAND - 0.3, 0.5, 0.12), (CORNICE - 0.75, 0.75, 0.16)):
            block(wall, rectangle(length, height, length / 2, z), GRANITE, reach)
        for u, towards in ((0, 1), (length, -1)):
            quoins(wall, u, -0.15, CORNICE - 0.75, GRANITE, towards, course=0.75)
        spots = center_windows(length) if center and name == "front" else evenly(length, 3.9 if front < 0 else 4.7)
        if center and name == "back":
            spots = [u for u in spots if 12.5 < u < 28 or 43.5 < u < 58.5]
        if center and name in ("left", "right"):
            spots = [length / 2 - 3.4, length / 2, length / 2 + 3.4]
        ward_windows(wall, spots, base)
    lower_roof = flip(rect(left + 2.2, front + 2.2, right - 2.2, back - 2.2))
    pitched_roof(plan, flip(ring), CORNICE, 0.32, overhang=0.5, soffit=GRANITE, height=0.75, colors=CALM_TILES, row=2.4)
    prism(plan, lower_roof, CORNICE, ATTIC, PLASTER, lid=False)
    for name, (wall, length) in zip(names, wall_frames(plan, lower_roof)):
        if name not in hidden:
            for u in evenly(length, 3.5):
                panel(wall, rectangle(1.6, 1.25, u, ATTIC - 1.5), GRANITE, 0.03)
                panel(wall, rectangle(1.35, 1, u, ATTIC - 1.38), WINDOW, 0.045)
                panel(wall, rectangle(0.08, 1, u, ATTIC - 1.38), WHITE, 0.06)
    pitched_roof(plan, lower_roof, ATTIC, 0.36, overhang=0.55, soffit=PLASTER, colors=CALM_TILES, row=2.4)


def evenly(length, spacing):
    count = max(1, round((length - 1.6) / spacing))
    return [0.8 + (length - 1.6) * (i + 0.5) / count for i in range(count)]


def center_windows(length):
    middle = 35.5
    return [u for reach in (7.3, 10.1, 14.4, 18.7, 21.6, 23.3) for u in (middle - reach, middle + reach)]


def ward_windows(wall, spots, base):
    for i, u in enumerate(spots):
        toothed_window(wall, 1.15, 2.2, u, 0.75, 0.3, GRANITE, WINDOW, course=0.75)
        toothed_window(wall, 1.15, 2.85, u, BAND + 0.62, 0.32, GRANITE, WINDOW if i % 3 else BLIND, course=0.75)
        x, y, _ = wall.frame @ Vector((u, -0.6, 0))
        if GROUND.under((x, y)) < -1.7:
            panel(wall, segmental_arch(1.1, 0.75, 0.2, u, -1.35, sides=3), IRON)


def stairwell(plan, left):
    """The taller corner blocks, where the wings meet."""
    ring = flip(rect(left + 0.05, 16.4, left + 10.75, 23.4))
    prism(plan, ring, CORNICE, 15.4, PLASTER, lid=False)
    for wall, length in wall_frames(plan, ring):
        for u, towards in ((0, 1), (length, -1)):
            quoins(wall, u, CORNICE, 15.4, GRANITE, towards, course=0.75)
        toothed_window(wall, 1.1, 2.4, length / 2, CORNICE + 1.2, 0.3, GRANITE, WINDOW, course=0.75)
        panel(wall, rectangle(1.2, 0.5, length / 2, 14.3), GRANITE_DARK)
    pitched_roof(plan, ring, 15.4, 0.36, overhang=0.8, soffit=PLASTER, row=2.4)


def pavilion(plan):
    """The granite entrance under a curved pediment."""
    half, eaves, back = 5.45, 10.3, 11
    ring = flip(rect(-half, 0, half, back))
    prism(plan, ring, FOUNDATION, eaves, PLASTER, lid=False)
    shoulder = [(-half, eaves), (-half, FOUNDATION), (half, FOUNDATION), (half, eaves), (3.05, eaves + 1.35), (3.05, eaves + 1.75)]
    curve = [(3.05 * cos(pi * i / 12) , eaves + 1.75 + 1.35 * sin(pi * i / 12)) for i in range(1, 12)]
    outline = [*shoulder, *curve, (-3.05, eaves + 1.75), (-3.05, eaves + 1.35)]
    front = plan.at(0, 0.12, 0, 180)
    front.face([(u, 0, z) for u, z in outline[1:] + outline[:1]], PLASTER)
    front.face([(u, 0.9, z) for u, z in reversed(outline)], GRANITE)
    coping(front, outline[3:] + outline[:1])
    middle = [(-3.05, -0.4), (3.05, -0.4), (3.05, eaves + 1.7), *curve, (-3.05, eaves + 1.7)]
    block(front, middle, GRANITE, 0.28)
    for side in (-1, 1):
        for u in (side * half, side * 3.05):
            quoins(front, u, -0.2, eaves + 0.2 if u == side * half else eaves + 1, GRANITE, -side if u == side * half else side, reach=0.09)
        opening(front, rectangle(1.05, 2.5, side * 4.05, ENTRANCE), GRANITE, GLASS, border=0.2, reach=0.12)
        block(front, rectangle(0.55, eaves + 1.2, side * 2.72, 0), GRANITE_LIGHT, 0.42)
    face = front.at(0, -0.28)
    opening(face, round_arch(2.2, 4.1, 0, ENTRANCE), GRANITE_LIGHT, WOOD, border=0.4, reach=0.18)
    opening(face, round_arch(2, 3.3, 0, 6.6), GRANITE_LIGHT, WINDOW, border=0.38, reach=0.2)
    panel(face, round_arch(1.9, 1.5, 0, 8.35), BLIND, 0.07)
    for z in (5.0, 8.4):
        for side in (-1, 1):
            block(face, rectangle(1.05, 0.28, side * 1.95, z), GRANITE_LIGHT, 0.26)
    block(face, rectangle(6.1, 0.35, 0, 5.35), GRANITE_LIGHT, 0.24)
    for x, z, r in ((0, 10.8, 0.3), (-0.33, 10.45, 0.2), (0.33, 10.45, 0.2)):
        block(face, circle(r, 8, x, z), GRANITE_LIGHT, 0.24)
    for wall, length in wall_frames(plan, ring)[1::2]:
        block(wall, rectangle(length, 0.6, length / 2, eaves - 0.6), GRANITE, 0.16)
        spot = 3.4 if wall.frame.translation.x * wall.frame[0][0] >= 0 else length - 3.4
        toothed_window(wall, 1.15, 2.85, spot, BAND + 0.62, 0.32, GRANITE, WINDOW, course=0.75)
        toothed_window(wall, 1.15, 2.2, spot, 0.75, 0.3, GRANITE, WINDOW, course=0.75)
    pitched_roof(plan.at(0, -0.6), flip(rect(-half, 0, half, back)), eaves, 0.3, overhang=0.45, gables=(0, 2), soffit=GRANITE)


def coping(front, line):
    """The dark moulding that follows the top of the pediment."""
    for (a, b) in zip(line, line[1:]):
        lift = 0.3
        front.face([(a[0], -0.5, a[1]), (b[0], -0.5, b[1]), (b[0], -0.5, b[1] + lift), (a[0], -0.5, a[1] + lift)][::-1], GRANITE_DARK)
        front.face([(a[0], -0.5, a[1] + lift), (b[0], -0.5, b[1] + lift), (b[0], 0.9, b[1] + lift), (a[0], 0.9, a[1] + lift)][::-1], GRANITE_DARK)
        front.face([(a[0], -0.5, a[1]), (b[0], -0.5, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], GRANITE_DARK)
        front.face([(a[0], 0.9, a[1]), (b[0], 0.9, b[1]), (b[0], 0.9, b[1] + lift), (a[0], 0.9, a[1] + lift)], GRANITE_DARK)


def tower(plan):
    at = plan.at(0, -17.6)
    square = lambda half: [(-half, -half), (half, -half), (half, half), (-half, half)]
    prism(at, square(5.4), CORNICE, 14.6, PLASTER, lid=False)
    pitched_roof(at, square(5.4), 14.6, 0.42, overhang=0.6, soffit=GRANITE)
    half, top = 3.95, 21.7
    prism(at, square(half), 14, top, PLASTER)
    for wall, length in wall_frames(at, square(half)):
        middle = length / 2
        for u, towards in ((0, 1), (length, -1)):
            quoins(wall, u, 15.6, top, GRANITE, towards, long=1.15, short=0.75, reach=0.06)
        block(wall, round_arch(2.7, 3.2, middle, 17.9), GRANITE, 0.12)
        opening(wall.at(0, -0.12), circle(0.85, 16, middle, 19.65), GRANITE_LIGHT, WHITE, border=0.2, reach=0.12)
        for i in range(12):
            a = i * pi / 6
            panel(wall, circle(0.06, 4, middle + 0.68 * cos(a), 19.65 + 0.68 * sin(a)), IRON, 0.18)
        for angle, reach in ((-0.95, 0.62), (-0.25, 0.42)):
            beam(wall, (middle, -0.19, 19.65), (middle + reach * cos(angle), -0.19, 19.65 + reach * sin(angle)), 0.08, IRON)
        for side in (-1, 1):
            block(wall, rectangle(0.8, 0.22, middle + side * 1.6, 19.5), GRANITE, 0.2)
        opening(wall, rectangle(1.5, 0.8, middle, 16.5), GRANITE, IRON, border=0.2, reach=0.1)
    prism(at, square(half + 0.25), top, top + 0.3, GRANITE, underside=True)
    prism(at, square(half + 0.5), top + 0.3, top + 0.65, GRANITE, underside=True)
    for x in (-half, half):
        for y in (-half, half):
            lathe(at.at(x, y, top + 0.65), [(0.3, 0), (0.3, 0.9), (0.38, 1), (0.1, 1.9), (0, 2)], 4, GRANITE, start=pi / 4)
    spire(at, top + 0.65)


def spire(at, z):
    """A steep pyramid of green copper with raised seams."""
    half, height = 2.95, 9.6
    corners = [(-half, -half), (half, -half), (half, half), (-half, half)]
    prism(at, grow(corners, 0.15), z, z + 0.25, COPPER)
    for a, b in edges(corners):
        at.face([(*a, z + 0.25), (*b, z + 0.25), (0, 0, z + height)], COPPER)
        for i in range(1, 9):
            share = i / 9
            foot = (a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share, z + 0.25)
            rise = 1 - abs(2 * share - 1)
            peak = (foot[0] * (1 - rise), foot[1] * (1 - rise), z + 0.25 + (height - 0.25) * rise)
            beam(at, foot, peak, 0.09, srgb("5b8874"), sides=3, caps=False)
    lathe(at.at(0, 0, z + height - 0.6), [(0.22, 0), (0.3, 0.4), (0.12, 0.8), (0.2, 1), (0.04, 1.3), (0, 2.1)], 6, srgb("4c5f55"))


def canopy(plan):
    """Green steel and glass over the door."""
    plan = plan.at(turn=180)
    half, reach = 6.1, 8
    green = srgb("6d8f82")
    low, high = 4.95, 5.6
    slope = lambda y: low + (high - low) * -y / reach
    for y in (-0.7, -reach):
        beam(plan, (-half, y + 0.05, slope(y)), (half, y + 0.05, slope(y)), 0.16, green)
    for i in range(1, 6):
        y = -reach * i / 6
        beam(plan, (-half, y, slope(y) + 0.05), (half, y, slope(y) + 0.05), 0.1, green, caps=False)
    for i in range(9):
        x = -half + 2 * half * i / 8
        beam(plan, (x, -0.3, slope(0) - 0.05), (x, -reach, slope(-reach) - 0.05), 0.12, green)
    sheet = [(-half, -reach - 0.15), (half, -reach - 0.15), (half, -0.45), (-half, -0.45)]
    plan.face([(x, y, slope(y) + 0.14) for x, y in sheet], GLASS_ROOF)
    plan.face([(x, y, slope(y) + 0.1) for x, y in reversed(sheet)], GLASS_ROOF)
    for x in (-3.4, 3.4):
        beam(plan, (x, -5.4, -0.6), (x, -5.4, slope(-5.4)), 0.2, green, sides=8)
        beam(plan, (x, -0.3, slope(0) - 0.7), (x, -reach, slope(-reach) - 0.15), 0.22, green)


def forecourt(hospital, plan):
    platform = flip(rect(-6.2, -13.5, 6.2, 0))
    prism(plan, platform, -3, ENTRANCE, PAVING)
    steps(plan, -13.5, ENTRANCE, -20.5, -2.2, 14, 5.4, 6)
    prism(plan, flip(rect(-6.2, -23, 6.2, -20.5)), -5, -2.2, STAIR)
    steps(plan, -23, -2.2, -26.5, -3.3, 7, 6.2, 6.8)
    for side in (-1, 1):
        line = [(5.6, -13.4, ENTRANCE + 0.55), (6.3, -20.5, -1.75), (6.5, -23, -1.75), (7.2, -26.6, -2.75)]
        for (u0, v0, z0), (u1, v1, z1) in zip(line, line[1:]):
            thick_wall(plan, (side * u0, -v0), (side * u1, -v1), z0, z1, -5, 0.45)
    statue(plan.at(0, 21.7, -2.2, 180))
    ramp(hospital, plan)
    kiosk(plan.at(-9.6, 25.6, under(-9.6, -25.6)))
    sign = plan.at(-7.3, 24.6, 0)
    box(sign, (-0.6, -0.25, -5), (0.6, 0.25, 1.3), WHITE)
    for turn, y in ((180, 0.25), (0, -0.25)):
        face = sign.at(0, y, 0, turn)
        panel(face, rectangle(0.7, 0.24, 0, 0.25), srgb("2f4a78"))
        panel(face, rectangle(0.24, 0.7, 0, 0.02), srgb("2f4a78"), 0.055)
    boundary(plan)
    lawns = (
        [(-15, -26.8), (-8, -27.8), (-7.4, -26.8), (-6.4, -20.5), (-6, -13.6), (-11.2, -14.8), (-14.6, -20)],
        [(-24.3, -22), (-24.3, 6.8), (-14, 6.8), (-14, -7.8), (-19.6, -15.5)],
        [(7.5, -27.2), (24, -27.2), (24, -9), (6.4, -13.4), (6.6, -20.5)],
        [(6.4, -13.4), (24, -9), (24.3, 6.8), (12, 6.8), (12, -3)],
    )
    for ring in lawns:
        lawn(hospital, GROUND, [world(*p) for p in ring])


def under(u, v):
    return GROUND.at(*world(u, v))


def steps(plan, start, top, end, bottom, count, narrow, wide):
    for i in range(count):
        a, b = start + (end - start) * i / count, start + (end - start) * (i + 1) / count
        half = narrow + (wide - narrow) * (i + 1) / count
        level = top + (bottom - top) * (i + 0.5) / count
        prism(plan, flip([(-half, b), (half, b), (half, a), (-half, a)]), -5, level, STAIR if i % 2 else GRANITE)


def thick_wall(plan, a, b, top_a, top_b, bottom, width, color=GRANITE_DARK):
    wall, length = along(plan, a, b)
    half = width / 2
    wall.face([(0, -half, bottom), (length, -half, bottom), (length, -half, top_b), (0, -half, top_a)], color)
    wall.face([(length, half, bottom), (0, half, bottom), (0, half, top_a), (length, half, top_b)], color)
    wall.face([(0, -half, top_a), (length, -half, top_b), (length, half, top_b), (0, half, top_a)], GRANITE)
    wall.face([(0, half, bottom), (0, -half, bottom), (0, -half, top_a), (0, half, top_a)], color)
    wall.face([(length, -half, bottom), (length, half, bottom), (length, half, top_b), (length, -half, top_b)], color)


def statue(at):
    """The bound figure by Asorey, on the pedestal of doctor Barreiro Cabanelas."""
    lathe(at, [(1, 0), (1, 0.25), (0.75, 0.35), (0.68, 2.1), (0.85, 2.2), (0.85, 2.4), (0, 2.4)], 4, GRANITE_LIGHT, start=pi / 4)
    stone = srgb("c9bda3")
    lathe(at.at(0, 0, 2.4), [(0.55, 0), (0.5, 0.35), (0.36, 0.7), (0.4, 1.1), (0.27, 1.45), (0.36, 1.85), (0.3, 2.05), (0.1, 2.15), (0, 2.15)], 8, stone)
    ellipsoid(at, (0, 0, 4.72), (0.16, 0.18, 0.22), stone, rings=5, sides=8)
    beam(at, (-0.32, 0, 4.3), (0.15, 0.36, 3.75), 0.18, stone, sides=6)
    beam(at, (0.32, 0, 4.3), (-0.15, 0.36, 3.6), 0.18, stone, sides=6)


def ramp(hospital, plan):
    """The curved way up to the door, between low walls."""
    line = [(-21.3, -27.5, 6.6), (-20, -23.5, 6.2), (-18.4, -19, 5.6), (-16.6, -14.8, 5), (-14.2, -11, 4.6), (-11, -8, 4.3), (-7, -6, 4.2), (-5.5, -5.6, 4.2)]
    sides = {-1: [], 1: []}
    for i, (u, v, width) in enumerate(line):
        before, after = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        du, dv = after[0] - before[0], after[1] - before[1]
        length = (du * du + dv * dv) ** 0.5
        for side in sides:
            sides[side].append((u - side * dv / length * width / 2, v + side * du / length * width / 2))
    for i in range(len(line) - 1):
        a, b, c, d = sides[1][i], sides[1][i + 1], sides[-1][i + 1], sides[-1][i]
        lawn(hospital, GROUND, [world(*p) for p in (a, b, c, d)], PAVING, lift=0.1)
        for ring in ((a, b), (c, d)):
            if i < len(line) - 2:
                thick_wall(plan, (ring[0][0], -ring[0][1]), (ring[1][0], -ring[1][1]), under(*ring[0]) + 0.6, under(*ring[1]) + 0.6, -5, 0.35)


def kiosk(at):
    """The newspaper stand beside the steps."""
    body = circle(1.9, 6)
    prism(at, body, -0.8, 0.8, srgb("7d8487"))
    prism(at, body, 0.8, 2.3, GLASS)
    for a, b in edges(body):
        beam(at, (*a, 0.7), (*a, 2.4), 0.12, WHITE)
    prism(at, circle(2.5, 6), 2.3, 2.7, srgb("a3372c"), underside=True)
    lathe(at.at(0, 0, 2.7), [(2.6, 0), (0.6, 0.95), (0, 1.15)], 6, srgb("8b9094"))


def boundary(plan):
    """The low wall towards the street, with granite posts and railings."""
    for start, end in (((-17.6, -28.2), (-12.6, -28.2)), ((8, -27.6), (24, -27.6))):
        a, b = under(*start), under(*end)
        thick_wall(plan, (start[0], -start[1]), (end[0], -end[1]), a + 0.7, b + 0.7, -5, 0.4)
        wall, length = along(plan, (start[0], -start[1]), (end[0], -end[1]))
        count = round(length / 0.42)
        for i in range(count):
            u = (i + 0.5) * length / count
            z = a + (b - a) * u / length + 0.7
            beam(wall, (u, 0, z), (u, 0, z + 1.1), 0.04, IRON, sides=3, caps=False)
        beam(wall, (0, 0, a + 1.75), (length, 0, b + 1.75), 0.06, IRON)
        for u, z in ((0, a), (length, b)):
            box(wall, (u - 0.35, -0.35, -5), (u + 0.35, 0.35, z + 2), GRANITE)


def later_wards(plan):
    """The buildings added behind, with the outline and height of the survey."""
    tiled(plan, [(-5.9, 23.4), (6.6, 23.4), (6.6, 76), (-5.9, 76)], 17.4, 5)
    tiled(plan, [(-14.5, 77.4), (-10.3, 73.7), (9.9, 73.7), (14.2, 78.1), (14.3, 86.2), (9.7, 91), (1.6, 90.9), (-8, 90), (-14.5, 84.5)], 17.6, 5)
    tiled(plan, rect(-24.8, 24, -19.6, 65.7), 4.5, 2)
    tiled(plan, rect(-35.1, 55.4, -24.5, 65.6), 4.6, 2)
    tiled(plan, rect(20.8, 23.4, 25, 64.6), 6, 2)
    tiled(plan, rect(25.3, 54.5, 35.4, 64.7), 8, 2)
    tiled(plan, rect(24.2, 64.6, 35.5, 97.6), 20.2, 6)
    flat(plan, [(28, 108.2), (22.6, 102.7), (22.6, 97.5), (31, 93.3), (57.3, 93.4), (57.5, 91.7), (75, 91.8), (73.9, 113), (63.5, 113), (61.3, 110.5), (45.5, 110.7), (43.3, 108.1)], 18.8, 5)
    flat(plan, rect(35.5, 60, 67.2, 91.7), 7, 2)
    flat(plan, rect(43.1, 72.7, 48.6, 84.2), 11, 3)
    flat(plan, rect(48.4, 76, 67.2, 83.1), 11.4, 3)
    flat(plan, rect(67.2, 67, 76, 91.7), 6, 1)
    tiled(plan, [(35.6, -14.6), (44, -14.6), (44.3, -3.5), (47.2, 17), (50, 36.2), (53.2, 65.5), (43.1, 65.5), (35.6, 60)], 5.2, 2, low=True)


def tiled(plan, ring, top, floors, low=False):
    volume(plan, ring, top, floors, PLASTER, lid=False)
    pitched_roof(plan, flip(ring), top, 0.16 if low else 0.34, overhang=0.5, soffit=PLASTER, colors=CALM_TILES, row=1.8)


def flat(plan, ring, top, floors):
    volume(plan, ring, top, floors, MODERN, lid=True)
    prism(plan, grow(flip(ring)[::-1], 0.08), top - 0.35, top + 0.35, CONCRETE)


def volume(plan, ring, top, floors, color, lid):
    base = depth_under(ring)
    prism(plan, flip(ring), base, top, color, lid=lid)
    foot = base - FOUNDATION
    storey = (top - foot) / floors
    for wall, length in wall_frames(plan, flip(ring)):
        if length < 3.5:
            continue
        count = max(1, round(length / 5.2))
        for i in range(count):
            u = length * (i + 0.5) / count
            low, high = foot + 1, foot + storey * (floors - 1) + storey - 0.75
            panel(wall, rectangle(2.6, high - low, u, low), WINDOW, 0.03)
            panel(wall, rectangle(0.1, high - low, u, low), WHITE, 0.042)
            for floor in range(1, floors):
                panel(wall, rectangle(2.7, 1.75, u, foot + storey * floor - 0.75), color, 0.054)
