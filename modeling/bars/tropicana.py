"""Discoteca Tropicana, Rúa Benito Corbal 14: a door on the street, and the club down the stairs.

The stairs with red lights, the long bar in green light with its red shelves, the dance floor edged in green, the sofas
with glowing tables, the mirror balls and the neon name follow the club's own photos. The front on the street, except for
its sign, and how the rooms join are a guess.
"""
from math import cos, pi, sin

from bars.bar import Bar
from bars.club_furniture import bench_sofa, decks, glowing_cube, high_stool, loudspeaker, mirror_ball, spotlight
from bars.furniture import BLACK, STEEL, bottles
from bars.lamplight import Lights
from bars.room import beside, flat_ceiling, flat_floor, plain_wall, plan_box, wall_frames
from bars.strokes import flat_letters, neon_letters, smooth, written
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import GRANITE_LIGHT, WHITE, srgb
from shapes.solids import beam, box
from shapes.walls import panel

WIDTH = 9.89
FRONT = (6.5, 9.89)
HALL = [(6.8, 0.35), (9.1, 0.35), (9.1, 6.6), (6.8, 6.6)]
CLUB = [(0.35, 6.6), (9.1, 6.6), (9.1, 22.2), (0.35, 22.2)]
FOOT, STREET, FLOOR, STAGE, CEILING, HALL_CEILING, TOP = -1.5, 0.1, -1.9, -1.6, 0.95, 2.9, 5.15
DOOR = (7.1, 8.8, 2.35)
STAIR = (3.0, 6.6, 11)
BACK_STAGE, SIDE_STAGE = 18.9, (7.0, 11.4)
COUNTER = (8.4, 16.8, 1.75, 2.35)

STONE = srgb("b2aca0")
BLACK_WALL = srgb("2a2a33")
BURGUNDY = srgb("8e2434")
PINK_NEON, GREEN_LED, CYAN_LED = srgb("ff8fc0"), srgb("4dffa0"), srgb("7df4ff")
GREEN, RED, PINK, CYAN, VIOLET = (0.1, 1.0, 0.42), (1.0, 0.1, 0.08), (1.0, 0.2, 0.55), (0.15, 0.8, 1.0), (0.5, 0.18, 1.0)

BAR = Bar("Discoteca Tropicana", [], (189.32, 52.26), (180.05, 48.8), door=(DOOR[0] + DOOR[1]) / 2)
LEFT = beside(CLUB[0], CLUB[3])
RIGHT = beside(CLUB[2], CLUB[1])
BACK = beside(CLUB[3], CLUB[2])


def build():
    frame = BAR.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    front(outside)
    lights = Lights(room, (0.06, 0.05, 0.09))
    hall(room, glow, lights)
    club(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "inside": painted}


def front(model):
    start, end = FRONT
    left, right, lintel = DOOR
    for a, b, low, high in ((start, left, FOOT, TOP), (right, end, FOOT, TOP), (left, right, lintel, TOP), (left, right, FOOT, STREET)):
        panel(model, [(a, low), (b, low), (b, high), (a, high)], STONE, 0.02)
    panel(model, rectangle(end - start - 0.5, 0.95, (start + end) / 2, lintel), BLACK, 0.04)
    for a, b in ((start + 0.25, left), (right, end - 0.25)):
        panel(model, [(a, STREET), (b, STREET), (b, lintel), (a, lintel)], BLACK, 0.04)
    for u, facing in ((left, 1), (right, -1)):
        jamb = [(u, -0.04, STREET), (u, 0.36, STREET), (u, 0.36, lintel), (u, -0.04, lintel)]
        model.face(jamb if facing > 0 else jamb[::-1], BLACK)
        hinge = HALL[0][0] + 0.02 if facing > 0 else HALL[1][0] - 0.07
        box(model, (hinge, 0.4, STREET), (hinge + 0.05, 1.2, lintel - 0.05), srgb("30303a"), underside=True)
    model.face([(left, -0.04, lintel), (left, 0.36, lintel), (right, 0.36, lintel), (right, -0.04, lintel)], BLACK)
    model.face([(left, -0.2, STREET), (right, -0.2, STREET), (right, 0.36, STREET), (left, 0.36, STREET)], GRANITE_LIGHT)
    model.face([(left, -0.2, FOOT), (right, -0.2, FOOT), (right, -0.2, STREET), (left, -0.2, STREET)], GRANITE_LIGHT)
    signboard(model, (start + end) / 2, 2.5)


def signboard(model, u, v):
    """Black, with the name in red, karaoke in white and a yellow palm tree."""
    wide, high = 2.9, 1.15
    box(model, (u - wide / 2, -0.24, v), (u + wide / 2, 0, v + high), BLACK, underside=True)
    face = model.at(0, -0.24)
    lettering(face, "TROPICANA", u - 0.22, v + 0.42, 0.3, srgb("e0243f"), 0.014)
    disco, _ = written("Disco")
    flat_letters(face, [smooth(line) for line in disco], u - 1.3, v + 0.83, 0.125, srgb("e0243f"), 0.014, 0.3)
    lettering(face, "KARAOKE", u - 0.1, v + 0.13, 0.15, WHITE, 0.014)
    palm(face, u + 1.14, v + 0.1, 0.92)


def palm(face, u, v, size):
    trunk = [(u - 0.06 * size, v), (u + 0.06 * size, v), (u + 0.1 * size, v + 0.62 * size), (u + 0.03 * size, v + 0.62 * size)]
    panel(face, trunk, srgb("e8c21f"), 0.01)
    x, z = u + 0.06 * size, v + 0.64 * size
    for angle in (-0.5, 0.15, 0.8, 1.5, 2.2, 2.9, 3.6):
        reach = 0.34 * size
        tip = (x + reach * cos(angle), z + reach * 0.75 * sin(angle) - 0.06 * size)
        middle = (x + reach * 0.55 * cos(angle), z + reach * 0.62 * sin(angle) + 0.07 * size)
        side = (x + reach * 0.5 * cos(angle), z + reach * 0.45 * sin(angle) - 0.01 * size)
        leaf = [(x, z), side, tip, middle]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(leaf, leaf[1:] + leaf[:1]))
        panel(face, leaf if area > 0 else leaf[::-1], srgb("f2d32a"), 0.014)


def hall(room, glow, lights):
    left, right, lintel = DOOR
    walls = wall_frames(room, HALL)
    edge = HALL[1][0]
    plain_wall(*walls[0], STREET, HALL_CEILING, BLACK_WALL, ((edge - right, edge - left, STREET, lintel),))
    for wall, length in (walls[1], walls[3]):
        plain_wall(wall, length, FLOOR, HALL_CEILING, srgb("3a3742"))
        for i in range(11):
            for k in range(4):
                z = -0.2 + k * 0.75 + (i % 2) * 0.37
                panel(wall, [(0.3 + i * 0.56, z), (0.5 + i * 0.56, z + 0.3), (0.3 + i * 0.56, z + 0.6), (0.1 + i * 0.56, z + 0.3)], srgb("4b4656"), 0.008)
    start, end, count = STAIR
    u, far = HALL[0][0], HALL[1][0]
    flat_floor(room, [(u, 0.35), (far, 0.35), (far, start), (u, start)], STREET, srgb("4a4950"))
    flat_ceiling(room, HALL, HALL_CEILING, srgb("26262d"))
    tread, rise = (end - start) / count, (STREET - FLOOR) / count
    for i in range(count):
        near, top = start + i * tread, STREET - (i + 1) * rise
        room.face([(u, near, top), (far, near, top), (far, near + tread, top), (u, near + tread, top)], srgb("3b3a41"))
        room.face([(far, near, top), (u, near, top), (u, near, top + rise), (far, near, top + rise)], srgb("2b2a30"))
        beam(room, (u, near - 0.01, top + rise + 0.004), (far, near - 0.01, top + rise + 0.004), 0.02, STEEL, caps=False)
        for x in (u + 0.45, far - 0.45):
            glow.face([(x + 0.03, near + 0.006, top + 0.07), (x - 0.03, near + 0.006, top + 0.07), (x - 0.03, near + 0.006, top + 0.12), (x + 0.03, near + 0.006, top + 0.12)], srgb("ff3b30"))
            if i % 2:
                lights.bulb((x, near + 0.15, top + 0.1), RED, 0.9, 0.25)
    for x in (u + 0.07, far - 0.07):
        beam(room, (x, start, STREET + 0.95), (x, end, FLOOR + 0.95), 0.05, STEEL, sides=8)
    sign, width = written("Tropicana", 0.25)
    unit = 0.21
    wall = walls[3][0]
    panel(wall, rectangle(width * unit + 0.5, 0.95, 1.75, 1.2), srgb("14141a"), 0.03)
    neon_letters(Model(glow.faces, wall.frame), sign, 1.75 - width * unit / 2, 1.55, unit, PINK_NEON, 0.09, 0.011)
    lights.tube([(u + 0.3, 1.0, 1.75), (u + 0.3, 2.5, 1.75)], PINK, 2.0, 0.9)
    lights.tube([((u + far) / 2, 1.0, 2.7), ((u + far) / 2, 6.0, 2.2)], (0.35, 0.45, 1.0), 0.9, 1.3)
    lights.tube([((u + far) / 2, 4.5, 0.8), ((u + far) / 2, 6.5, 0.0)], GREEN, 0.8, 1.1)
    room.face([(u, end, CEILING), (far, end, CEILING), (far, end, HALL_CEILING), (u, end, HALL_CEILING)], srgb("26262d"))


def club(room, glow, lights):
    walls = wall_frames(room, CLUB)
    opening = (CLUB[1][0] - HALL[1][0], CLUB[1][0] - HALL[0][0], FLOOR, CEILING)
    for i, (wall, length) in enumerate(walls):
        plain_wall(wall, length, FLOOR, CEILING, BLACK_WALL, (opening,) if i == 0 else ())
    flat_ceiling(room, CLUB, CEILING, srgb("24232b"))
    stage_left, stage_front = SIDE_STAGE
    near, far, v, back = CLUB[0][0], CLUB[1][0], CLUB[0][1], CLUB[2][1]
    boards(room, near, far, v, stage_front)
    flat_floor(room, [(near, stage_front), (stage_left, stage_front), (stage_left, BACK_STAGE), (near, BACK_STAGE)], FLOOR, srgb("47464f"))
    sparkle(glow)
    stages(room, glow, lights)
    bar(room, glow, lights, walls[3][0])
    sofas(room, glow, lights, walls)
    above(room, glow, lights, walls)
    # The pillar of light beside the dance floor.
    u, v = PILLAR
    box(room, (u - 0.22, v - 0.22, FLOOR), (u + 0.22, v + 0.22, CEILING), srgb("dfe6ff"))
    for turn in range(4):
        side = glow.at(u, v, 0, turn * 90)
        panel(side, rectangle(0.32, 2.3, 0, FLOOR + 0.25), srgb("7f9bff"), 0.225)
        panel(side, rectangle(0.2, 2.1, 0, FLOOR + 0.35), srgb("dfe8ff"), 0.23)
    lights.tube([(u - 0.5, v, -1.4), (u - 0.5, v, 0.5)], (0.35, 0.5, 1.0), 1.3, 0.8)
    lights.tube([(u + 0.5, v, -1.4), (u + 0.5, v, 0.5)], (0.35, 0.5, 1.0), 1.0, 0.8)


PILLAR = (3.9, 18.0)


def boards(room, left, right, low, high):
    count = round((high - low) / 0.17)
    for i in range(count):
        a, b = low + (high - low) * i / count, low + (high - low) * (i + 1) / count
        tone = 0.75 + 0.1 * ((i * 7) % 5)
        room.face([(left, a, FLOOR), (right, a, FLOOR), (right, b, FLOOR), (left, b, FLOOR)], tuple(c * tone for c in srgb("5f4a3c")))


def sparkle(glow):
    """What the mirror balls leave on the floor."""
    colors = [srgb(code) for code in ("c8ff5a", "ff5aa8", "5ad0ff", "ffd45a", "9a6aff")]
    for i in range(90):
        u = 2.7 + (i * 0.618 % 1) * 4.1
        v = 11.0 + (i * 0.381966 * 1.7 % 1) * 7.6
        size = 0.035 + 0.012 * (i % 4)
        glow.face([(u + size * 1.5 * cos(a * pi / 3 + i), v + size * sin(a * pi / 3 + i), FLOOR + 0.006) for a in range(6)], tuple(c * 0.7 for c in colors[i % 5]))


def stages(room, glow, lights):
    """Two low platforms around the dance floor, with a green light along their edge."""
    left, front = SIDE_STAGE
    near, far, back = CLUB[0][0], CLUB[1][0], CLUB[2][1]
    color = srgb("4d3a33")
    flat_floor(room, [(left, front), (far, front), (far, BACK_STAGE), (left, BACK_STAGE)], STAGE, color)
    flat_floor(room, [(near, BACK_STAGE), (far, BACK_STAGE), (far, back), (near, back)], STAGE, color)
    for a, b in (((near, BACK_STAGE), (left, BACK_STAGE)), ((left, BACK_STAGE), (left, front)), ((left, front), (far, front))):
        room.face([(*a, FLOOR), (*b, FLOOR), (*b, STAGE), (*a, STAGE)], srgb("1d1d22"))
        beam(glow, (*a, STAGE - 0.05), (*b, STAGE - 0.05), 0.06, GREEN_LED)
        lights.tube([(*a, STAGE + 0.05), (*b, STAGE + 0.05)], GREEN, 1.5, 0.6)


def bar(room, glow, lights, wall):
    start, end, near, far = (COUNTER[0] - CLUB[0][1], COUNTER[1] - CLUB[0][1], COUNTER[2], COUNTER[3])
    lit = Model(glow.faces, wall.frame)
    box(wall, (start, -far, FLOOR), (end, -near, FLOOR + 1.02), srgb("26262c"))
    box(wall, (start - 0.1, -far - 0.16, FLOOR + 1.02), (end + 0.1, -near, FLOOR + 1.1), srgb("3c3d45"), underside=True)
    beam(lit, (start, -far - 0.06, FLOOR + 0.98), (end, -far - 0.06, FLOOR + 0.98), 0.045, GREEN_LED)
    lights.tube([(*LEFT(start, far + 0.35), FLOOR + 0.95), (*LEFT(end, far + 0.35), FLOOR + 0.95)], GREEN, 1.5, 0.65)
    box(wall, (start, -0.5, FLOOR), (end, 0, FLOOR + 0.95), srgb("1b1b20"))
    bays = 5
    for i in range(bays):
        a, b = start + (end - start) * i / bays + 0.08, start + (end - start) * (i + 1) / bays - 0.08
        panel(lit, [(a, FLOOR + 1.0), (b, FLOOR + 1.0), (b, FLOOR + 1.07), (a, FLOOR + 1.07)], srgb("ff5a3a"), 0.02)
        for k, z in enumerate((FLOOR + 1.42, FLOOR + 1.88)):
            box(wall, (a, -0.3, z), (b, 0, z + 0.04), srgb("5a1f1f"), underside=True)
            beam(lit, (a, -0.03, z + 0.07), (b, -0.03, z + 0.07), 0.03, srgb("ff5a3a"))
            bottles(wall, a + 0.08, b - 0.08, -0.17, z + 0.04, i * 7 + k)
        for s in (a, b):
            box(wall, (s - 0.03, -0.3, FLOOR + 0.95), (s + 0.03, 0, FLOOR + 2.3), srgb("3a1516"))
        bottles(wall, a + 0.08, b - 0.08, -0.2, FLOOR + 0.95, i * 5 + 40)
    for z, strength in ((FLOOR + 1.2, 1.2), (FLOOR + 1.75, 1.3), (FLOOR + 2.3, 1.0)):
        lights.tube([(*LEFT(start, 0.4), z), (*LEFT(end, 0.4), z)], RED, strength, 0.5)
    box(wall, (start - 0.1, -far - 0.2, CEILING - 0.42), (end + 0.1, -near + 0.3, CEILING), srgb("2c2d34"), underside=True)
    beam(lit, (start - 0.1, -far - 0.23, CEILING - 0.38), (end + 0.1, -far - 0.23, CEILING - 0.38), 0.04, GREEN_LED)
    lights.tube([(*LEFT(start, far + 0.5), 0.45), (*LEFT(end, far + 0.5), 0.45)], GREEN, 0.9, 0.9)
    for i in range(8):
        high_stool(wall.at(start + 0.6 + i * 1.02, -far - 0.5, FLOOR), srgb("25252b"))


def sofas(room, glow, lights, walls):
    """Burgundy benches along two walls, with glowing tables in front of them."""
    back_wall, right_wall = walls[2][0], walls[1][0]
    bench_sofa(back_wall.at(3.9, 0, STAGE), 4.1, BURGUNDY)
    bench_sofa(right_wall.at(0, 0, STAGE), 10.3, BURGUNDY)
    for s in (5.0, 5.8, 7.0):
        glowing_cube(glow.at(*BACK(s, 1.35), STAGE), srgb("ff3f8c"))
        lights.bulb((*BACK(s, 1.35), STAGE + 0.5), PINK, 1.8, 0.7)
    for i, s in enumerate((3.3, 4.1, 6.6, 7.4, 9.5)):
        color, light = ((srgb("ff3f8c"), PINK), (srgb("5f6dff"), (0.3, 0.35, 1.0)))[i // 2 % 2]
        glowing_cube(glow.at(*RIGHT(s, 1.25), STAGE), color)
        lights.bulb((*RIGHT(s, 1.25), STAGE + 0.5), light, 1.8, 0.7)


def above(room, glow, lights, walls):
    """The neon name over the sofas, the DJ beside it, and the lights over the dance floor."""
    wall, length = walls[2]
    lit = Model(glow.faces, wall.frame)
    words, width = written("Discoteca Tropicana", 0.28)
    unit = 0.23
    box(wall, (3.6, -0.16, 0.02), (length, 0, 0.82), srgb("141318"), underside=True)
    neon_letters(lit, words, 6.15 - width * unit / 2, 0.3, unit, PINK_NEON, 0.22, 0.012)
    lights.tube([(*BACK(4.2, 0.5), 0.35), (*BACK(8.2, 0.5), 0.35)], PINK, 2.2, 1.1)
    panel(wall, rectangle(4.2, 0.72, 6.1, STAGE + 1.0), srgb("56536a"), 0.03)
    start, end = 0.5, 3.1
    box(wall, (start, -1.75, STAGE), (end, -1.2, STAGE + 1.02), srgb("202026"))
    decks(wall.at((start + end) / 2, -1.48, STAGE + 1.02), lit.at((start + end) / 2, -1.48, STAGE + 1.02))
    small, width = written("Tropicana", 0.28)
    neon_letters(lit, small, (start + end) / 2 - width * 0.13 / 2, STAGE + 0.4, 0.13, srgb("ffd0a0"), 1.79, 0.007)
    lights.bulb((*BACK(1.8, 0.9), 0.3), CYAN, 1.6, 0.9)
    for s in (0.35, 3.4):
        loudspeaker(wall.at(s, -1.45, STAGE), 0.44, 1.5, 0.42)
    # A line of light that zigzags along the walls under the ceiling.
    for (side, span), place, color, light in ((walls[1], RIGHT, GREEN_LED, GREEN), (walls[2], BACK, CYAN_LED, CYAN)):
        strip = Model(glow.faces, side.frame)
        points = [(span * i / 8, -0.19 if place is BACK else -0.04, (0.9 if i % 2 else 0.84) if place is BACK else (0.5 if i % 2 else 0.25)) for i in range(9)]
        for a, b in zip(points, points[1:]):
            beam(strip, a, b, 0.035, color)
        lights.tube([(*place(0.2, 0.25), 0.5), (*place(span - 0.2, 0.25), 0.5)], light, 1.0, 0.8)
    for (u, v), radius in (((4.9, 13.2), 0.27), ((4.6, 16.4), 0.2)):
        mirror_ball(room.at(u, v), CEILING, CEILING - 0.45, radius, (srgb("ff5aa8"), srgb("8dff9a"), srgb("6fb0ff")))
        lights.bulb((u, v - 0.6, 0.5), (0.9, 0.9, 1.0), 1.2, 0.6)
    for x in (3.3, 6.6):
        beam(room, (x, 11.5, CEILING - 0.14), (x, 18.5, CEILING - 0.14), 0.05, STEEL, sides=6)
        for i in range(5):
            v = 11.9 + i * 1.5
            code, light = (("ff4f8f", PINK), ("5ce0ff", CYAN), ("8a5aff", VIOLET), ("6dff8a", GREEN), ("ffd24a", (1.0, 0.75, 0.2)))[(i + int(x)) % 5]
            spotlight(room.at(x, v, CEILING - 0.14), glow.at(x, v, CEILING - 0.14), srgb(code), 90 if x < 5 else 270)
            lights.bulb((x + (0.8 if x < 5 else -0.8), v, -0.9), light, 1.25, 0.75)
    lights.tube([(3.0, 7.6, 0.7), (8.0, 7.6, 0.7)], VIOLET, 1.1, 1.2)
    lights.tube([(7.0, 9.0, 0.5), (8.6, 10.5, 0.5)], PINK, 0.8, 1.2)


def walkable():
    left, right, lintel = DOOR
    BAR.opening([(FRONT[0], -0.3), (FRONT[1] + 0.1, -0.3), (FRONT[1] + 0.1, 0.3), (FRONT[0], 0.3)])
    BAR.opening(HALL)
    BAR.opening(CLUB)
    BAR.dig([(CLUB[0][0], STAIR[0]), (CLUB[1][0], STAIR[0]), CLUB[2], CLUB[3]])
    BAR.room(HALL, FLOOR, HALL_CEILING, [0.75, 0.6, 0.85])
    BAR.room(CLUB, FLOOR, CEILING, [0.85, 0.65, 0.95])
    start, end, _ = STAIR
    (u, _), (far, _) = HALL[0], HALL[1]
    BAR.floor((left, -0.7, 0.02), (right, -0.7, 0.02), (right, 0.36, STREET), (left, 0.36, STREET))
    BAR.floor((u, 0.35, STREET), (far, 0.35, STREET), (far, start, STREET), (u, start, STREET))
    BAR.floor((u, start, STREET), (far, start, STREET), (far, end, FLOOR), (u, end, FLOOR))
    BAR.floor(*((*p, FLOOR) for p in CLUB))
    side, near_edge = SIDE_STAGE
    BAR.floor((side, near_edge, STAGE), (CLUB[1][0], near_edge, STAGE), (CLUB[1][0], CLUB[2][1], STAGE), (side, CLUB[2][1], STAGE))
    BAR.floor((CLUB[0][0], BACK_STAGE, STAGE), (side, BACK_STAGE, STAGE), (side, CLUB[2][1], STAGE), (CLUB[0][0], CLUB[2][1], STAGE))
    middle = 0.2
    BAR.partition((FRONT[0], middle), (left, middle), FOOT, TOP)
    BAR.partition((right, middle), (FRONT[1], middle), FOOT, TOP)
    BAR.partition((left, middle), (right, middle), lintel, TOP)
    BAR.partition(HALL[1], HALL[2], FLOOR - 0.5, HALL_CEILING)
    BAR.partition(HALL[3], HALL[0], FLOOR - 0.5, HALL_CEILING)
    BAR.partition(CLUB[0], HALL[3], FLOOR - 0.5, CEILING)
    for a, b in zip(CLUB[1:], [*CLUB[2:], CLUB[0]]):
        BAR.partition(a, b, FLOOR - 0.5, CEILING)
    v = CLUB[0][1]
    BAR.obstacle(plan_box(LEFT, COUNTER[0] - v, COUNTER[1] - v, COUNTER[2], COUNTER[3]), FLOOR, FLOOR + 1.1)
    for s in (COUNTER[0] - v, COUNTER[1] - v):
        BAR.partition(LEFT(s, 0), LEFT(s, COUNTER[2]), FLOOR, FLOOR + 1.1)
    BAR.obstacle(plan_box(BACK, 0.5, 3.1, 1.2, 1.75), FLOOR, STAGE + 1.02)
    BAR.partition(BACK(3.9, 0), BACK(3.9, 0.75), FLOOR, STAGE + 0.9)
    BAR.partition(BACK(3.9, 0.75), BACK(8.0, 0.75), FLOOR, STAGE + 0.9)
    BAR.partition(RIGHT(0, 0.75), RIGHT(10.3, 0.75), FLOOR, STAGE + 0.9)
    BAR.partition(RIGHT(10.3, 0), RIGHT(10.3, 0.75), FLOOR, STAGE + 0.9)
    BAR.obstacle([(PILLAR[0] - 0.22, PILLAR[1] - 0.22), (PILLAR[0] + 0.22, PILLAR[1] - 0.22), (PILLAR[0] + 0.22, PILLAR[1] + 0.22), (PILLAR[0] - 0.22, PILLAR[1] + 0.22)], FLOOR, CEILING)
    BAR.patron(*LEFT(4.2, 1.1), FLOOR, LEFT(4.2, 3))
    BAR.patron(*LEFT(8.0, 1.1), FLOOR, LEFT(8.0, 3))
    BAR.patron(*BACK(1.8, 0.75), STAGE, BACK(1.8, 3))
    for s in (2.7, 4.7, 5.6, 8.9):
        BAR.patron(*LEFT(s, 3.1), FLOOR, LEFT(s, 1))
    for u, v, towards in ((4.6, 12.6, (5.4, 13.4)), (5.5, 13.5, (4.6, 12.6)), (4.2, 14.0, (5.5, 13.5)), (5.8, 15.0, (5.0, 15.8)), (4.8, 15.9, (5.8, 15.0)), (6.1, 16.6, (4.8, 15.9)), (5.2, 17.5, (6.1, 16.6)), (3.9, 15.2, (4.8, 15.9))):
        BAR.patron(u, v, FLOOR, towards)
    for u, v, towards in ((6.2, 19.7, (6.9, 20.3)), (7.0, 20.5, (6.2, 19.7)), (7.5, 14.0, (8.2, 14.0))):
        BAR.patron(u, v, STAGE, towards)
    for u, v, towards in ((9.4, -1.0, (8.4, -1.5)), (8.3, -1.9, (9.4, -1.0)), (6.5, -1.5, (7.2, -2.3)), (7.1, -2.4, (6.5, -1.5))):
        BAR.patron(u, v, 0.0, towards)
