"""La Cueva, Rúa Mariscal Pardo de Cela 5: a café bar with its terrace half inside the building.

The lit sign, the awning, the slatted sides, the red chairs, the folding glass, the walls of large stones, the wooden bar,
the yellow lanterns, the stairs with their balusters and the nook with the pallet sofa follow photos of the place. How far
back each thing stands is a guess.
"""
from math import cos, pi, sin

from venues.venue import Venue, box_plan
from venues.cafe_furniture import coffee_machine, dart_machine, pallet_sofa, paper_lantern, plastic_chair, square_table, television, white_terrier
from venues.club_furniture import high_stool
from venues.furniture import BLACK, bottles, slot_machine
from venues.lamplight import Lights
from venues.room import beside, flat_ceiling, flat_floor, plain_wall, plan_box, wall_frames
from venues.stone_wall import stone_wall
from shapes.limbs import pipe
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import circle, rectangle
from shapes.palette import GRANITE, WHITE, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import ashlar
from shapes.walls import panel

WIDTH = 8.44
OPEN = (0.55, 5.95)
PORTAL = (6.8, 8.1, 2.45)
GLASS_LINE, ENTRY = 1.75, (2.45, 3.75)
INSIDE = [(0.5, GLASS_LINE), (6.35, GLASS_LINE), (9.0, 16.0), (3.1, 16.0)]
FOOT, FLOOR, CEILING, LINTEL, TOP = -1.5, 0.06, 2.95, 2.62, 3.55
MEZZANINE, STAIRS, LOFT = 1.38, (9.3, 11.5, 1.15), 11.5
COUNTER = (5.2, 11.0, 0.95, 1.6)

PLANKS = srgb("7d6450")
PLASTER = srgb("e9e7e3")
WOOD = srgb("6b3a22")
SLATS = srgb("c08a52")
SIGN = srgb("f3f4ec")
LEMON = srgb("ffd873")
RED = srgb("d9452a")
STONES = srgb("b9a88c")
DAY, WARM, BLUE = (0.95, 0.97, 1.0), (1.0, 0.8, 0.5), (0.2, 0.4, 1.0)

VENUE = Venue("La Cueva", [], (281.13, 337.4), (279.3, 345.64), door=3.1)
LEFT = beside(INSIDE[0], INSIDE[3])
RIGHT = beside(INSIDE[2], INSIDE[1])
BACK = beside(INSIDE[3], INSIDE[2])
LEFT_LENGTH, RIGHT_LENGTH, BACK_LENGTH = 14.48, 14.49, 5.9


def build():
    frame = VENUE.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    front(outside)
    terrace(outside)
    lights = Lights(room, (0.3, 0.29, 0.28))
    porch(room, glow, lights)
    inside(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "inside": painted}


def front(model):
    start, end = OPEN
    left, right, lintel = PORTAL
    for a, b, low, high in ((0, start, FOOT, TOP), (end, left, FOOT, TOP), (right, WIDTH, FOOT, TOP), (left, right, lintel, TOP), (start, end, LINTEL, TOP), (start, end, FOOT, FLOOR)):
        panel(model, [(a, low), (b, low), (b, high), (a, high)], GRANITE, 0.03)
    ashlar(model.at(0, -0.03), end + 0.1, WIDTH, -0.3, TOP, srgb("857a68"), 0.55, 0.9)
    for u, facing in ((start, 1), (end, -1)):
        side = [(u, -0.03, FLOOR), (u, 0.3, FLOOR), (u, 0.3, LINTEL), (u, -0.03, LINTEL)]
        model.face(side if facing > 0 else side[::-1], GRANITE)
    model.face([(start, -0.03, LINTEL), (start, 0.3, LINTEL), (end, 0.3, LINTEL), (end, -0.03, LINTEL)], BLACK)
    beam(model, (start, -0.1, LINTEL - 0.05), (end, -0.1, LINTEL - 0.05), 0.12, srgb("75777a"))
    slatted_sides(model)
    signs(model)
    awning(model)
    portal(model)


def slatted_sides(model):
    for start, end, ivy in ((0.04, 0.5, False), (6.0, 6.5, True)):
        for i in range(4):
            u = start + (end - start) * (i + 0.5) / 4
            box(model, (u - 0.035, -0.1, 0.02), (u + 0.035, -0.05, 2.5), SLATS)
        for z in (0.3, 1.3, 2.3):
            box(model, (start, -0.05, z), (end, -0.03, z + 0.07), SLATS)
        if ivy:
            for strand in range(2):
                for i in range(22):
                    u, z = start + 0.12 + strand * 0.24 + 0.04 * sin(i * 2.1), 2.48 - i * 0.05
                    panel(model, [(u - 0.045, z), (u + 0.01, z - 0.04), (u + 0.05, z + 0.01), (u, z + 0.04)], srgb(("2f6b35", "3f8242", "27592e")[i % 3]), 0.11 + 0.01 * (i % 3))
    box(model, (6.12, -0.07, 2.75), (6.45, -0.03, 3.1), srgb("c9302c"))


def signs(model):
    """White boxes lit from inside. The last letter of the name is a mountain."""
    start, end, low, high = 0.5, 6.0, LINTEL + 0.02, LINTEL + 0.76
    box(model, (start, -0.24, low), (end, -0.03, high), BLACK, underside=True)
    face = model.at(0, -0.24)
    panel(face, [(start + 0.04, low + 0.04), (end - 0.04, low + 0.04), (end - 0.04, high - 0.04), (start + 0.04, high - 0.04)], SIGN, 0.006)
    lettering(face, "CAFE", 1.18, low + 0.43, 0.2, BLACK, 0.014)
    panel(face, [(1.43, low + 0.655), (1.47, low + 0.645), (1.53, low + 0.7), (1.48, low + 0.705)], BLACK, 0.014)
    panel(face, rectangle(0.72, 0.014, 1.18, low + 0.365), BLACK, 0.014)
    lettering(face, "BAR", 1.18, low + 0.11, 0.2, BLACK, 0.014)
    lettering(face, "LA", 2.4, low + 0.13, 0.46, BLACK, 0.014)
    lettering(face, "CUEV", 4.05, low + 0.13, 0.46, BLACK, 0.014)
    mountain(face, 5.02, low + 0.13, 0.46)
    blade = model.at(0.22, 0)
    box(blade, (-0.07, -0.72, low - 0.2), (0.07, -0.05, low + 0.6), BLACK, underside=True)
    for turn in (-90, 90):
        side = blade.at(0.072 * (1 if turn > 0 else -1), -0.385, 0, turn)
        panel(side, rectangle(0.6, 0.73, 0, low - 0.165), SIGN, 0.004)
        mountain(side, 0, low + 0.2, 0.28)
        lettering(side, "LA", 0, low + 0.03, 0.11, BLACK, 0.01)
        lettering(side, "CUEVA", 0, low - 0.13, 0.11, BLACK, 0.01)


def mountain(wall, u, v, size):
    """An A cut out as a peak with its own ridge inside."""
    panel(wall, [(u - size * 0.48, v), (u + size * 0.48, v), (u + size * 0.06, v + size), (u - size * 0.06, v + size)], BLACK, 0.014)
    ridge = [(-0.28, 0), (0.28, 0), (0.15, 0.3), (0.07, 0.22), (0.0, 0.52), (-0.07, 0.26), (-0.14, 0.32)]
    panel(wall, [(u + x * size, v + y * size) for x, y in ridge], SIGN, 0.018)


def awning(model):
    cloth, under = srgb("23242c"), srgb("191a20")
    a, b, out = 0.3, 6.15, -1.35
    model.face([(a, out, 3.2), (b, out, 3.2), (b, -0.05, 3.53), (a, -0.05, 3.53)], cloth)
    model.face([(b, out, 3.18), (a, out, 3.18), (a, -0.05, 3.5), (b, -0.05, 3.5)], under)
    count = 22
    for i in range(count):
        u0, u1 = a + (b - a) * i / count, a + (b - a) * (i + 1) / count
        flap = [(u0, 3.2), (u0, 3.0), ((u0 + u1) / 2, 2.96), (u1, 3.0), (u1, 3.2)]
        model.face([(u, out, z) for u, z in flap], cloth)
        model.face([(u, out + 0.01, z) for u, z in reversed(flap)], under)
    for u in (a + 0.15, b - 0.15):
        beam(model, (u, out + 0.04, 3.17), (u, -0.05, 2.95), 0.04, srgb("8a8c90"))


def portal(model):
    left, right, lintel = PORTAL
    middle = (left + right) / 2
    panel(model, rectangle(right - left, lintel - FLOOR, middle, FLOOR), srgb("23211f"), 0.04)
    for i in range(7):
        panel(model, rectangle(0.045, lintel - 0.15, left + 0.08 + i * (right - left - 0.16) / 6, 0.1), WHITE, 0.07)
    for z in (0.1, 0.95, lintel - 0.12):
        panel(model, rectangle(right - left, 0.08, middle, z), WHITE, 0.075)
    for u in (left - 0.1, right + 0.1):
        box(model, (u - 0.1, -0.1, FOOT), (u + 0.1, 0, lintel + 0.2), srgb("a39a88"))


TABLES = ((1.65, 0.85), (4.75, 0.85), (1.75, -0.75), (4.7, -0.75))


def terrace(model):
    """A strip of pale tiles in front of the bar, with its first tables."""
    for i in range(12):
        a, b = 0.4 + i * 0.47, 0.4 + (i + 1) * 0.47
        for k in range(3):
            tone = ("d8cdb8", "d2c6b0", "dcd2bf")[(i * 2 + k) % 3]
            box(model, (a + 0.004, -1.4 + k * 0.46, -0.4), (b - 0.004, -0.944 + k * 0.46, 0.035), srgb(tone))
    for u, v in TABLES:
        outdoor_table(model.at(u, v, 0.035 if v < 0 else FLOOR))
    white_terrier(model.at(3.3, -0.55, 0.035, 200))


def outdoor_table(model):
    square_table(model, srgb("dfe6ec"), 0.33)
    for side in (-1, 1):
        plastic_chair(model.at(side * 0.62, 0, 0, side * -90), RED)


def porch(room, glow, lights):
    """The covered part of the terrace, and the glass that folds away behind it."""
    start, end = OPEN
    flat_floor(room, [(start, -0.05), (end, -0.05), (6.35, GLASS_LINE), (0.5, GLASS_LINE)], FLOOR, srgb("6b5a4a"))
    for i in range(1, 9):
        v = -0.05 + i * 0.2
        room.face([(start, v - 0.006, FLOOR + 0.004), (end, v - 0.006, FLOOR + 0.004), (end, v + 0.006, FLOOR + 0.004), (start, v + 0.006, FLOOR + 0.004)], srgb("43382e"))
    flat_ceiling(room, [(start, 0.2), (end, 0.2), (6.35, GLASS_LINE), (0.5, GLASS_LINE)], CEILING, PLASTER)
    (_, _), (right_wall, right_length), (back, back_length), (left_wall, left_length) = wall_frames(room, [(start, 0.2), (end + 0.05, 0.2), (6.35, GLASS_LINE), (0.5, GLASS_LINE)])
    stone_wall(left_wall, left_length, FLOOR, CEILING, (), 21, STONES)
    plain_wall(right_wall, right_length, FLOOR, CEILING, PLASTER)
    television(right_wall.at(0.8, -0.04, 2.1), glow.at(6.17, 0.95, 2.1, -75), srgb("3fb8c9"))
    frame = room.at(0, GLASS_LINE)
    for a, b in ((0.5, 1.45), (1.45, ENTRY[0]), (ENTRY[1], 4.75), (4.75, 6.35)):
        glass_leaf(frame, a, b)
    for u, turn in ((ENTRY[0], 80), (ENTRY[1] - 0.05, 80)):
        glass_leaf(room.at(u, GLASS_LINE, 0, turn), 0, 0.85)
    box(frame, (0.5, -0.05, LINTEL), (6.35, 0.05, CEILING), PLASTER, underside=True)
    for u, v in TABLES[:2]:
        lights.bulb((u, v, 2.5), DAY, 0.9, 1.6)
    for u, color in ((1.0, "e8dfc8"), (1.35, "b5482f"), (4.2, "f0efe9"), (5.3, "efe9dc")):
        panel(frame, rectangle(0.24, 0.33, u, 1.45), srgb(color), 0.03)


def glass_leaf(model, a, b):
    """White metal around two panes that one sees through."""
    for u in (a, b - 0.06):
        box(model, (u, -0.025, FLOOR), (u + 0.06, 0.025, LINTEL), WHITE)
    for z in (FLOOR, 0.95, LINTEL - 0.07):
        box(model, (a, -0.025, z), (b, 0.025, z + 0.07), WHITE, underside=True)


SEATS = ((1.35, 2.75), (4.95, 2.8), (1.75, 5.0), (3.0, 3.9), (2.35, 7.2), (3.75, 9.3))


def inside(room, glow, lights):
    walls = wall_frames(room, INSIDE)
    right_wall, back_wall, left_wall = walls[1][0], walls[2][0], walls[3][0]
    flat_floor(room, INSIDE, FLOOR, PLANKS)
    for i in range(46):
        v = GLASS_LINE + 0.3 * (i + 1)
        if v < 15.9:
            a, b = 0.5 + (v - GLASS_LINE) * 0.1825, 6.35 + (v - GLASS_LINE) * 0.186
            room.face([(a, v - 0.005, FLOOR + 0.003), (b, v - 0.005, FLOOR + 0.003), (b, v + 0.005, FLOOR + 0.003), (a, v + 0.005, FLOOR + 0.003)], srgb("58432f"))
    flat_ceiling(room, INSIDE, CEILING, srgb("f1efe9"))
    stone_wall(left_wall, LEFT_LENGTH, FLOOR, CEILING, (), 5, STONES)
    for s in (0.05, 3.9, 8.3):
        box(left_wall, (s, -0.16, FLOOR), (s + 0.75, 0, CEILING), PLASTER)
        panel(left_wall, rectangle(0.42, 0.55, s + 0.37, 1.35), srgb(("c4472b", "1d1d20", "3e7f86")[int(s) % 3]), 0.165)
    panel(left_wall.at(4.27, 0), circle(0.2, 14, 0, 2.2), BLACK, 0.17)
    plain_wall(right_wall, RIGHT_LENGTH, FLOOR, CEILING, PLASTER)
    plain_wall(back_wall, BACK_LENGTH, FLOOR, CEILING, srgb("b9764a"))
    counter(room, glow, lights, right_wall)
    stairs(room, glow, lights, left_wall)
    for u, v in SEATS:
        square_table(room.at(u, v, FLOOR), srgb("c9502f"))
        for side in (-1, 1):
            plastic_chair(room.at(u + side * 0.62, v, FLOOR, side * -90), WHITE)
        lights.bulb((u, v, 2.6), WARM, 0.75, 1.6)
    dart_machine(right_wall.at(3.6, -0.25, FLOOR), Model(glow.faces, right_wall.at(3.6, -0.25, FLOOR).frame))
    slot_machine(right_wall.at(4.5, -0.28, FLOOR), Model(glow.faces, right_wall.at(4.5, -0.28, FLOOR).frame))
    for i, (du, dv, z, radius) in enumerate(((0, 0, 2.45, 0.17), (0.35, 0.25, 2.3, 0.14), (0.1, 0.6, 2.5, 0.19), (-0.25, 0.4, 2.25, 0.13), (0.4, 0.8, 2.4, 0.15))):
        at = (4.5 + du, 4.4 + dv)
        paper_lantern(room.at(*at), glow.at(*at), CEILING, z, radius, LEMON)
    lights.bulb((4.6, 4.8, 2.2), WARM, 1.1, 1.3)
    lights.tube([(3.0, 2.2, 2.7), (4.5, 9.0, 2.7)], DAY, 0.55, 2.2)


def counter(room, glow, lights, wall):
    """Dark wood with pale panels, rounded at the end that looks to the street, under shelves with cornices."""
    start, end, near, far = COUNTER
    middle, half = (near + far) / 2, (far - near) / 2
    bend = [(end + 0.55 * sin(a * pi / 8), -middle - half * cos(a * pi / 8)) for a in range(9)]
    outline = [(start, -far), *bend, (start, -near)]
    prism(wall, outline, FLOOR, 1.06, WOOD)
    prism(wall, [(start - 0.05, -far - 0.08), *((x + 0.06 * sin(i * pi / 8), y - 0.08 * cos(i * pi / 8)) for i, (x, y) in enumerate(bend)), (start - 0.05, -near + 0.05)], 1.06, 1.12, srgb("4a2415"), underside=True)
    count = 7
    for i in range(count):
        u = start + (end - start) * (i + 0.5) / count
        panel(wall.at(u, -far), rectangle(0.66, 0.66, 0, 0.24), srgb("dfe2e4"), 0.012)
    box(wall, (start, -0.55, FLOOR), (end, 0, 0.95), srgb("57301d"))
    for z in (1.35, 1.75, 2.15):
        box(wall, (start, -0.32, z), (end, -0.02, z + 0.04), WOOD, underside=True)
        bottles(wall, start + 0.1, end - 0.1, -0.17, z + 0.04, int(z * 31))
        lights.tube([(*RIGHT(start, 0.45), z + 0.25), (*RIGHT(end, 0.45), z + 0.25)], WARM, 0.35, 0.5)
    panel(wall, [(start, 0.95), (end, 0.95), (end, 2.6), (start, 2.6)], srgb("8a5a3a"), 0.01)
    for i in range(6):
        s = start + (end - start) * i / 5
        box(wall, (s - 0.05, -0.36, 0.95), (s + 0.05, 0, 2.55), WOOD)
    box(wall, (start - 0.1, -0.44, 2.55), (end + 0.1, 0, 2.7), srgb("4a2415"), underside=True)
    coffee_machine(wall.at(start + 2.4, -0.3, 0.9))
    case = wall.at(end - 1.1, -middle, 1.12)
    box(case, (-0.45, -0.2, 0), (0.45, 0.2, 0.05), srgb("c9cdd0"))
    for z, tone in ((0.06, "d9a25a"), (0.22, "b5673a")):
        for i in range(5):
            lathe(case.at(-0.34 + i * 0.17, 0, z), [(0.06, 0), (0.05, 0.05), (0, 0.06)], 8, srgb(tone))
        box(case, (-0.45, -0.2, z + 0.13), (0.45, 0.2, z + 0.145), srgb("dfeaee"), underside=True)
    tap = wall.at(start + 3.9, -middle, 1.12)
    pipe(tap, [(0, 0, 0), (0, 0, 0.34)], 0.035, srgb("d9c27a"), sides=8)
    pipe(tap, [(0, 0, 0.32), (0, -0.1, 0.34), (0, -0.14, 0.24)], 0.016, srgb("d9c27a"), sides=6)
    for i in range(5):
        high_stool(wall.at(start + 0.5 + i * 1.0, -far - 0.42, FLOOR), srgb("57301d"))
    for s in (start + 1, start + 3, end - 0.5):
        lights.bulb((*RIGHT(s, far + 0.1), 2.5), WARM, 0.8, 1.2)
    television(room.at(6.55, 11.4, 2.3, 10), glow.at(6.55, 11.4, 2.3, 10), srgb("49b56a"))


def stairs(room, glow, lights, wall):
    """Red wood between turned balusters, up to a landing over the nook with the sofa."""
    start, end, wide = STAIRS
    steps = 7
    dark = srgb("45190f")
    for i in range(steps):
        a, z = start + (end - start) * i / steps, FLOOR + (MEZZANINE - FLOOR) * (i + 1) / steps
        box(wall, (a, -wide, FLOOR), (end, -0.02, z), srgb("8c4a2a"))
    rail = [(start, -wide, FLOOR + 1.0), (end, -wide, MEZZANINE + 0.95)]
    beam(wall, *rail, 0.07, dark)
    for i in range(steps * 2):
        t = (i + 0.5) / (steps * 2)
        baluster(wall.at(start + (end - start) * t, -wide, FLOOR + (MEZZANINE - FLOOR) * t + 0.08), 0.85, dark)
    lathe(wall.at(start - 0.05, -wide, FLOOR), [(0.07, 0), (0.07, 1.1), (0.1, 1.14), (0.06, 1.22), (0, 1.26)], 8, dark)
    edge = LOFT_RING[0], LOFT_RING[1]
    prism(room, LOFT_RING, MEZZANINE - 0.16, MEZZANINE, srgb("6b3a22"), underside=True)
    (ax, ay), (bx, by) = LEFT(LOFT, wide), edge[1]
    beam(room, (ax, ay, MEZZANINE + 0.95), (bx, by, MEZZANINE + 0.95), 0.07, dark)
    for i in range(24):
        t = (i + 0.5) / 24
        baluster(room.at(ax + (bx - ax) * t, ay + (by - ay) * t, MEZZANINE), 0.92, dark)
    pallet_sofa(room.at(5.6, 14.9, FLOOR))
    box(room, (5.0, 13.55, FLOOR), (6.1, 14.05, 0.34), srgb("4b2c1f"))
    (cx, cy), (dx, dy) = LOFT_RING[0], LOFT_RING[1]
    for i in range(26):
        t = (i + 0.5) / 26
        lathe(glow.at(cx + (dx - cx) * t, cy + (dy - cy) * t - 0.03, MEZZANINE - 0.22 - 0.05 * sin(i * 0.8) ** 2), [(0, 0), (0.012, 0.012), (0, 0.024)], 5, srgb("9fc4ff"))
    lights.tube([(4.2, 13.4, 1.0), (7.6, 13.6, 1.0)], BLUE, 1.3, 0.9)
    lights.bulb((5.6, 14.2, 2.7), WARM, 1.2, 2.0)
    back = Model(room.faces, room.at(0, 0).frame)
    for i in range(9):
        u = 3.9 + i * 0.55
        back.face([(u - 0.2, 15.93, 2.2), (u + 0.1, 15.93, 2.0), (u + 0.3, 15.93, 2.75), (u, 15.93, 2.85)], srgb(("2f6b35", "4f9a4c", "1f4f2a")[i % 3]))


def baluster(model, height, color):
    lathe(model, [(0.028, 0), (0.02, height * 0.2), (0.036, height * 0.4), (0.018, height * 0.62), (0.03, height * 0.85), (0.02, height)], 6, color)


# The landing over the back of the room.
LOFT_RING = [LEFT(LOFT, 0.0), RIGHT(RIGHT_LENGTH - LOFT - 0.05, 0.0), INSIDE[2], INSIDE[3]]


def walkable():
    start, end = OPEN
    left, right, lintel = PORTAL
    VENUE.opening([(-0.1, -0.3), (WIDTH + 0.1, -0.3), (WIDTH + 0.1, 0.25), (-0.1, 0.25)])
    VENUE.opening([(2.4, 13.4), (9.6, 13.4), (9.6, 14.6), (2.4, 14.6)])
    whole = [(0.4, 0.0), (6.3, 0.0), (9.0, 16.0), (3.1, 16.0)]
    VENUE.room(whole, FLOOR, CEILING, [1.0, 0.94, 0.85])
    VENUE.floor((start, -0.1, FLOOR), (end, -0.1, FLOOR), (6.35, GLASS_LINE, FLOOR), (0.5, GLASS_LINE, FLOOR))
    VENUE.floor(*((*p, FLOOR) for p in INSIDE))
    first, last, wide = STAIRS
    VENUE.floor((*LEFT(first, 0), FLOOR), (*LEFT(first, wide), FLOOR), (*LEFT(last, wide), MEZZANINE), (*LEFT(last, 0), MEZZANINE))
    VENUE.floor(*((*p, MEZZANINE) for p in LOFT_RING))
    VENUE.partition((0, 0.1), (start, 0.1), FOOT, TOP)
    VENUE.partition((end, 0.1), (WIDTH, 0.1), FOOT, TOP)
    VENUE.partition((start, 0), (0.5, GLASS_LINE), FOOT, TOP)
    VENUE.partition((end, 0), (6.35, GLASS_LINE), FOOT, TOP)
    VENUE.partition((0.5, GLASS_LINE), (ENTRY[0], GLASS_LINE), FOOT, LINTEL)
    VENUE.partition((ENTRY[1], GLASS_LINE), (6.35, GLASS_LINE), FOOT, LINTEL)
    for a, b in ((INSIDE[1], INSIDE[2]), (INSIDE[2], INSIDE[3]), (INSIDE[3], INSIDE[0])):
        VENUE.partition(a, b, FOOT, CEILING)
    VENUE.partition(LEFT(first, wide), LEFT(last, wide), FLOOR, MEZZANINE + 1)
    VENUE.partition(LEFT(LOFT, wide), LOFT_RING[1], FLOOR, MEZZANINE + 1)
    VENUE.obstacle(plan_box(RIGHT, COUNTER[0], COUNTER[1] + 0.55, COUNTER[2], COUNTER[3]), FLOOR, 1.12)
    VENUE.partition(RIGHT(COUNTER[0], 0), RIGHT(COUNTER[0], COUNTER[2]), FLOOR, 1.12)
    VENUE.obstacle(plan_box(RIGHT, 3.2, 4.9, 0, 0.55), FLOOR, 2)
    for u, v in SEATS:
        VENUE.obstacle(box_plan(u, v, 0.66, 0.66), FLOOR, 0.75)
    for u, v in TABLES:
        VENUE.obstacle(box_plan(u, v, 0.66, 0.66), -0.2, 0.75)
    VENUE.patron(*RIGHT(7.6, 0.72), FLOOR, RIGHT(7.6, 3))
    for s in (6.1, 8.2, 9.2):
        VENUE.patron(*RIGHT(s, 2.1), FLOOR, RIGHT(s, 1))
    for u, v, towards in ((3.0, 5.8, (3.7, 6.3)), (3.7, 6.3, (3.0, 5.8)), (5.4, 11.9, (6.8, 12.3)), (3.9, 3.0, (4.9, 2.8))):
        VENUE.patron(u, v, FLOOR, towards)
    for u, v, towards in ((3.0, -1.7, (3.3, -0.6)), (3.9, -1.9, (3.0, -1.7)), (0.3, -1.7, (1.1, -0.8))):
        VENUE.patron(u, v, 0.0, towards)
