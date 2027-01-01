"""Cherry Club, Rúa Don Gonzalo 4, where Fifty Club used to be.

The tall black bay between stone pilasters with its burning letters, drawings, grille and steps, and inside the long
counter in blue light, the lamps made of skateboards, the ducts and the striped pillar follow photos of Fifty Club.
Nobody has published how it looks since it is Cherry Club, so the name, the red and the drawings are a guess.
"""
from math import cos, pi, sin

from venues.venue import Venue
from venues.club_furniture import decks, high_stool, loudspeaker, mirror_ball, spotlight
from venues.furniture import BLACK, STEEL, bottles
from venues.lamplight import Lights
from venues.mural import Mural
from venues.room import beside, flat_ceiling, flat_floor, plain_wall, plan_box, wall_frames
from shapes.limbs import pipe, torus
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import circle, rectangle
from shapes.palette import GRANITE_LIGHT, WHITE, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.walls import block, panel

WIDTH = 4.4
BAY = (0.375, 4.025, 5.35)
DOOR = (2.2, 4.0, 3.15)
STEPS, TREAD, RISE = 4, 0.31, 0.18
FLOOR = STEPS * RISE
FOOT, CEILING, TOP = -1.5, 4.3, 5.42
HALL = [(2.2, 0.0), (4.0, 0.0), (4.0, 2.6), (2.2, 2.6)]
ROOM = [(-0.4, 2.6), (4.7, 2.6), (4.7, 15.0), (-0.4, 15.0)]
LENGTH = 12.4
COUNTER = (0.9, 7.6, 1.05, 1.75)
PILLAR = (2.1, 11.2)

WALL = srgb("2b2a33")
ASHLAR, SHADOW = srgb("b9a88a"), srgb("8d7e66")
CHERRY = srgb("e0344c")
BLUE_LED, VIOLET_LED = srgb("4a7bff"), srgb("c65bff")
BLUE, RED, VIOLET, WARM = (0.12, 0.28, 1.0), (1.0, 0.1, 0.12), (0.7, 0.2, 1.0), (1.0, 0.66, 0.34)

VENUE = Venue("Cherry Club", [], (-26.654, -134.271), (-28.196, -130.150), door=(DOOR[0] + DOOR[1]) / 2)
LEFT = beside(ROOM[0], ROOM[3])
RIGHT = beside(ROOM[2], ROOM[1])


def build():
    frame = VENUE.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    mural = front(outside)
    lights = Lights(room, (0.05, 0.05, 0.08))
    hall(room, lights)
    painting = club(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "mural": mural, "inside": painted, "painting": painting}


def front(model):
    start, end, top = BAY
    left, right, lintel = DOOR
    for a, b, low, high in ((0, start, FOOT, TOP), (end, WIDTH, FOOT, TOP), (start, end, top, TOP)):
        box(model, (a, -0.14, low), (b, 0.1, high), ASHLAR, underside=True)
    for a, b in ((0, start), (end, WIDTH)):
        pilaster(model.at(0, -0.14), a, b)
    box(model, (-0.05, -0.3, TOP - 0.2), (WIDTH + 0.05, 0, TOP + 0.12), ASHLAR, underside=True)
    mural = Mural(model.at(start, 0), "cherry-club.webp", 3.65, 5.25)
    mural.patch(0, left - start, 0, lintel - 0.1, 0.01, wall=model.at(start, 0, 0.1))
    mural.patch(0, 3.65, lintel - 0.1, 5.25, 0.01, wall=model.at(start, 0, 0.1))
    panel(model, [(start, FOOT), (left, FOOT), (left, 0.1), (start, 0.1)], BLACK, 0.01)
    panel(model, [(right, FLOOR), (end, FLOOR), (end, lintel), (right, lintel)], BLACK, 0.01)
    grille(model, 3.48, 3.72)
    box(model, (start + 0.03, -0.13, 3.42), (start + 0.31, 0, 3.62), srgb("3f6ea8"), underside=True)
    panel(model, rectangle(0.22, 0.12, start + 0.17, 3.46), srgb("e9c13a"), 0.135)
    for i in range(STEPS):
        box(model, (left if i else start - 0.02, -TREAD * 0.8 + TREAD * i, FOOT), (right if i else end + 0.02, 1.2, RISE * (i + 1)), GRANITE_LIGHT)
    box(model, (left, 0.02, lintel - 0.34), (right, 0.14, lintel), srgb("6d6f73"), underside=True)
    for i in range(18):
        u = left + 0.05 + i * 0.1
        for lean in (-0.05, 0.05):
            beam(model, (u - lean, -0.012, lintel - 0.32), (u + lean, -0.012, lintel - 0.03), 0.012, STEEL, sides=3, caps=False)
    return mural


def pilaster(wall, a, b):
    """Dressed stone with a sunk panel, an eight-sided rosette and a small capital."""
    middle, wide = (a + b) / 2, b - a
    for z in (0.95, 1.85, 2.75, 3.65):
        panel(wall, rectangle(wide, 0.018, middle, z), SHADOW, 0.004)
    for i in range(4):
        panel(wall, rectangle(0.022, 1.45, a + wide * (i + 1) / 5, 2.95), SHADOW, 0.006)
    block(wall, rectangle(wide + 0.02, 0.5, middle, 4.45), ASHLAR, 0.05)
    block(wall, circle(0.13, 8, middle, 4.7), SHADOW, 0.07)
    block(wall, circle(0.075, 8, middle, 4.7), ASHLAR, 0.1)
    for z, out in ((5.0, 0.07), (5.08, 0.11)):
        block(wall, rectangle(wide + 0.04, 0.07, middle, z), ASHLAR, out)
    block(wall, rectangle(wide + 0.03, 0.75, middle, 0.0), ASHLAR, 0.05)


def grille(model, u, v):
    """The fan of the air conditioning behind white slats."""
    half, tall = 0.44, 0.86
    box(model, (u - half, -0.1, v), (u + half, 0, v + tall), WHITE, underside=True)
    panel(model, rectangle(half * 2 - 0.1, tall - 0.1, u, v + 0.05), srgb("5d574c"), 0.105)
    for i in range(18):
        box(model, (u - half + 0.06, -0.125, v + 0.07 + i * 0.041), (u + half - 0.06, -0.105, v + 0.088 + i * 0.041), srgb("c9bfa6"), underside=True)


def hall(room, lights):
    left, right, lintel = DOOR
    flat_floor(room, [(left, TREAD * (STEPS - 1)), (right, TREAD * (STEPS - 1)), (right, 2.6), (left, 2.6)], FLOOR + 0.002, srgb("59544f"))
    flat_ceiling(room, HALL, lintel, srgb("3a2a2a"))
    for u, facing in ((left, 1), (right, -1)):
        side = [(u, 0, 0), (u, 2.6, 0), (u, 2.6, lintel), (u, 0, lintel)]
        room.face(side if facing > 0 else side[::-1], srgb("403c44"))
    plant(room.at(left + 0.32, 1.15, FLOOR))
    board = room.at(0, 2.6)
    panel(board, rectangle(right - left, CEILING - lintel, (left + right) / 2, lintel), WALL, 0)
    lights.bulb((3.1, 1.5, 2.7), WARM, 1.3, 1.1)
    lights.bulb((3.7, 0.5, 2.5), (1.0, 0.25, 0.5), 1.0, 0.8)


def plant(model):
    """A tall dracaena in a white pot."""
    lathe(model, [(0.15, 0), (0.22, 0.36), (0.19, 0.36), (0, 0.33)], 14, WHITE)
    for k, (x, y, height) in enumerate(((0.03, 0, 1.55), (-0.06, 0.04, 1.15), (0.05, -0.05, 0.8))):
        beam(model, (x, y, 0.3), (x * 1.6, y * 1.6, height), 0.035, srgb("7a6547"), sides=6)
        for i in range(13):
            a, lift = i * 2.4 + k, 0.1 + 0.3 * ((i * 7) % 5) / 5
            reach = 0.36 + 0.1 * (i % 3)
            tip = (x * 1.6 + reach * cos(a), y * 1.6 + reach * sin(a) * 0.7, height + lift - 0.12)
            middle = (x * 1.6 + reach * 0.5 * cos(a), y * 1.6 + reach * 0.35 * sin(a), height + lift)
            across = (-sin(a) * 0.035, cos(a) * 0.035)
            leaf = [(x * 1.6, y * 1.6, height - 0.03), (middle[0] + across[0], middle[1] + across[1], middle[2]), tip, (middle[0] - across[0], middle[1] - across[1], middle[2])]
            model.face(leaf, srgb(("3f7a3c", "2f6332", "5b9350")[i % 3]))
            model.face(leaf[::-1], srgb("2b5a2d"))


def club(room, glow, lights):
    walls = wall_frames(room, ROOM)
    (front_wall, front_length), (right_wall, _), (back_wall, _), (left_wall, _) = walls
    edge = ROOM[1][0]
    plain_wall(front_wall, front_length, FLOOR, CEILING, WALL, ((edge - DOOR[1], edge - DOOR[0], FLOOR, DOOR[2]),))
    plain_wall(left_wall, LENGTH, FLOOR, CEILING, WALL)
    plain_wall(right_wall, LENGTH, FLOOR, CEILING, WALL)
    flat_floor(room, ROOM, FLOOR, srgb("4b4650"))
    flat_ceiling(room, ROOM, CEILING, srgb("4a4748"))
    painting = Mural(back_wall, "cherry-club-inside.webp", 5.1, 3.6)
    painting.patch(0, 5.1, 0, CEILING - FLOOR, 0, wall=back_wall.at(0, 0, FLOOR))
    counter(room, glow, lights, left_wall)
    for i in range(4):
        skateboard_lamp(room.at(1.35, 4.3 + i * 1.95), glow.at(1.35, 4.3 + i * 1.95), i)
        for dv in (-0.3, 0.3):
            lights.bulb((1.35, 4.3 + i * 1.95 + dv, 3.0), WARM, 0.75, 0.7)
    for u, v_end in ((0.35, 12.5), (4.3, 11.0)):
        pipe(room, [(u, 2.65, 3.85), (u, v_end, 3.85)], 0.19, srgb("a9adb3"), sides=12)
        for i in range(int((v_end - 2.9) / 1.1)):
            torus(room, (u, 3.2 + i * 1.1, 3.85), 0.19, 0.016, srgb("7c8087"), axis="y", sides=12, tube=4)
    seats(room, glow, lights, right_wall)
    pillar(room)
    dance_floor(room, glow, lights)
    return painting


def counter(room, glow, lights, wall):
    start, end, near, far = COUNTER
    box(wall, (start, -far, FLOOR), (end, -near, FLOOR + 1.06), srgb("1b1b22"))
    box(wall, (start - 0.05, -far - 0.08, FLOOR + 1.06), (end + 0.05, -near + 0.05, FLOOR + 1.12), srgb("7d8494"), underside=True)
    box(wall, (start, -0.45, FLOOR), (end, 0, FLOOR + 0.92), srgb("19191f"))
    lit = Model(glow.faces, wall.frame)
    for i, z in enumerate((1.3, 1.72, 2.14)):
        height = FLOOR + z
        for k in range(4):
            a = start + 0.1 + k * (end - start) / 4
            b = a + (end - start) / 4 - 0.35
            box(wall, (a, -0.3, height), (b, 0, height + 0.035), srgb("8d8f96"), underside=True)
            panel(lit, [(a, height - 0.02), (b, height - 0.02), (b, height - 0.005), (a, height - 0.005)], srgb("fff0c8"), 0.29)
            bottles(wall, a + 0.07, b - 0.03, -0.15, height + 0.035, i * 7 + k)
        lights.tube([(*LEFT(start, 0.4), height + 0.2), (*LEFT(end, 0.4), height + 0.2)], WARM, 0.42, 0.45)
    bottles(wall, start + 0.1, end - 0.1, -0.25, FLOOR + 0.92, 91)
    sign = wall.at(start + 2.0, 0, FLOOR + 2.85)
    beam(sign, (0, 0, 0), (0, -0.1, 0), 0.68, BLACK, sides=20)
    shining = Model(glow.faces, sign.frame)
    panel(shining, circle(0.3, 24), srgb("ff2b3a"), 0.11)
    panel(shining, circle(0.23, 24), srgb("fff1ee"), 0.115)
    lettering(shining, "C", 0, -0.13, 0.26, srgb("ff2b3a"), 0.12)
    lights.bulb((*LEFT(start + 2.0, 0.6), FLOOR + 2.8), RED, 1.9, 0.8)
    lights.tube([(*LEFT(start, 1.5), 2.9), (*LEFT(end, 1.5), 2.9)], BLUE, 1.35, 0.85)
    lights.tube([(*LEFT(start, 2.2), 1.0), (*LEFT(end, 2.2), 1.0)], BLUE, 0.7, 0.6)
    tap = wall.at(start + 3.6, -(near + far) / 2, FLOOR + 1.12)
    pipe(tap, [(0, 0, 0), (0, 0, 0.36)], 0.035, STEEL, sides=8)
    for i in range(7):
        high_stool(wall.at(start + 0.5 + i * 0.95, -far - 0.42, FLOOR), (BLACK, CHERRY)[i % 2])


def skateboard_lamp(room, glow, i):
    """A board hanging level, with two bulbs under its trucks."""
    z, half = 3.3, 0.42
    outline = [*((0.1 * sin(a * pi / 6), half - 0.1 + 0.1 * cos(a * pi / 6)) for a in range(-3, 4)), *((-0.1 * sin(a * pi / 6), -half + 0.1 - 0.1 * cos(a * pi / 6)) for a in range(-3, 4))]
    prism(room, outline[::-1], z, z + 0.018, (srgb("c9a26a"), CHERRY, srgb("7ed0a8"), srgb("d9cfc0"))[i], underside=True)
    for v in (-0.26, 0.26):
        beam(room, (0, v, z + 0.02), (0, v * 0.5, CEILING), 0.012, BLACK, sides=3, caps=False)
        beam(room, (-0.09, v, z - 0.05), (0.09, v, z - 0.05), 0.03, STEEL)
        for u in (-0.09, 0.09):
            beam(room, (u - 0.018, v, z - 0.06), (u + 0.018, v, z - 0.06), 0.055, WHITE, sides=8)
        beam(room, (0, v, z - 0.04), (0, v, z - 0.16), 0.04, BLACK, sides=6)
        lathe(glow.at(0, v, z - 0.34), [(0, 0), (0.045, 0.04), (0.05, 0.1), (0.02, 0.18), (0, 0.18)], 8, srgb("ffd48a"))


def seats(room, glow, lights, wall):
    """A bench along the right wall, under corrugated sheet with a violet line."""
    start, end = 4.9, 11.4
    box(wall, (start, -0.5, FLOOR), (end, 0, FLOOR + 0.45), srgb("55202c"))
    box(wall, (start, -0.1, FLOOR + 0.5), (end, 0, FLOOR + 0.95), srgb("6a2634"))
    for i in range(3):
        at = wall.at(start + 1.1 + i * 2.1, -0.95, FLOOR)
        lathe(at, [(0.2, 0), (0.03, 0.04), (0.03, 0.7), (0.27, 0.71), (0.27, 0.74), (0, 0.74)], 12, srgb("24242b"))
    ridges = 46
    for i in range(ridges):
        z = 2.75 + i * (CEILING - 2.75) / ridges
        step = (CEILING - 2.75) / ridges
        y0, y1 = (-0.02, -0.07) if i % 2 else (-0.07, -0.02)
        wall.face([(0.2, y0, z), (LENGTH - 0.1, y0, z), (LENGTH - 0.1, y1, z + step), (0.2, y1, z + step)], srgb("70747f"))
    lit = Model(glow.faces, wall.frame)
    beam(lit, (start, -0.09, 2.7), (end, -0.09, 2.7), 0.035, VIOLET_LED, sides=6)
    lights.tube([(*RIGHT(start, 0.35), 2.65), (*RIGHT(end, 0.35), 2.65)], VIOLET, 1.1, 0.7)
    lights.tube([(*RIGHT(1, 0.7), 3.6), (*RIGHT(11, 0.7), 3.6)], BLUE, 0.9, 0.8)


def pillar(room):
    """Painted with pink and white zigzags."""
    u, v = PILLAR
    half = 0.19
    box(room, (u - half, v - half, FLOOR), (u + half, v + half, CEILING), srgb("17171c"))
    for turn in range(4):
        side = room.at(u, v, 0, turn * 90)
        for i in range(17):
            z = FLOOR + 0.1 + i * 0.2
            points = [(-half, z), (-half / 3, z + 0.13), (half / 3, z), (half, z + 0.13)]
            for (a, low), (b, high) in zip(points, points[1:]):
                side.face([(a, -half - 0.004, low), (b, -half - 0.004, high), (b, -half - 0.004, high + 0.07), (a, -half - 0.004, low + 0.07)], (srgb("f07aa0"), WHITE)[i % 2])


def dance_floor(room, glow, lights):
    beam(glow, (-0.35, 10.4, 3.3), (4.65, 10.4, 3.3), 0.045, BLUE_LED, sides=6)
    for i in range(20):
        u = -0.3 + i * 0.25
        for a, b in ((3.02, 3.26), (3.26, 3.02)):
            beam(room, (u, 10.4, a), (u + 0.25, 10.4, b), 0.016, STEEL, sides=3, caps=False)
    lights.tube([(-0.2, 10.4, 3.1), (4.5, 10.4, 3.1)], BLUE, 1.9, 1.1)
    table = room.at(2.3, 14.1, FLOOR)
    box(table, (-0.95, -0.35, 0), (0.95, 0.35, 0.95), srgb("20202a"))
    panel(table.at(0, -0.35), rectangle(1.8, 0.05, 0, 0.84), CHERRY, 0.01)
    decks(table.at(0, 0, 0.95), glow.at(2.3, 14.1, FLOOR + 0.95))
    for u in (0.25, 4.3):
        loudspeaker(room.at(u, 14.5, FLOOR, 20 if u < 1 else -20), 0.55, 1.5, 0.5)
    mirror_ball(room.at(2.9, 12.6), CEILING, 3.5, 0.24, (CHERRY, srgb("5a7bff")))
    for i, (u, v) in enumerate(((0.8, 11.8), (3.8, 11.9), (1.4, 13.3), (3.6, 13.3))):
        spotlight(room.at(u, v, CEILING), glow.at(u, v, CEILING), (CHERRY, BLUE_LED)[i % 2], i * 80)
        lights.bulb((u, v, 2.4), (RED, BLUE, VIOLET, RED)[i], 1.15, 1.1)
    lights.bulb((2.4, 13.4, 2.6), (1.0, 0.8, 0.8), 0.6, 1.3)
    hoop(room.at(4.68, 12.7, 3.0, 90))


def hoop(model):
    """A basketball board on the wall. Faces -y."""
    box(model, (-0.45, -0.05, 0), (0.45, 0, 0.62), WHITE, underside=True)
    for outline in (rectangle(0.3, 0.025, 0, 0.14), rectangle(0.3, 0.025, 0, 0.36), rectangle(0.025, 0.24, -0.14, 0.14), rectangle(0.025, 0.24, 0.14, 0.14)):
        panel(model, outline, CHERRY, 0.055)
    torus(model, (0, -0.28, 0.1), 0.2, 0.012, srgb("f07a2a"), sides=14, tube=4)
    for i in range(10):
        a = 2 * pi * i / 10
        beam(model, (0.2 * cos(a), -0.28 + 0.2 * sin(a), 0.1), (0.12 * cos(a + 0.4), -0.28 + 0.12 * sin(a + 0.4), -0.25), 0.01, WHITE, sides=3, caps=False)


def walkable():
    start, end, _ = BAY
    left, right, lintel = DOOR
    VENUE.opening([(-0.05, -0.3), (WIDTH + 0.05, -0.3), (WIDTH + 0.05, 0.25), (-0.05, 0.25)], top=5.3)
    VENUE.opening([(-0.5, 0.6), (4.8, 0.6), (4.8, 15.1), (-0.5, 15.1)], top=CEILING + 0.3)
    VENUE.dig([(-0.5, 0.3), (4.8, 0.3), (4.8, 15.1), (-0.5, 15.1)])
    VENUE.room(ROOM, FLOOR, CEILING, [0.5, 0.45, 0.95])
    VENUE.room(HALL, FLOOR, lintel, [0.9, 0.7, 0.65])
    climb = TREAD * (STEPS - 1)
    VENUE.floor((left, -TREAD * 1.5, 0), (right, -TREAD * 1.5, 0), (right, climb - TREAD * 0.5, FLOOR), (left, climb - TREAD * 0.5, FLOOR))
    VENUE.floor((left, climb - TREAD * 0.5, FLOOR), (right, climb - TREAD * 0.5, FLOOR), (right, 2.6, FLOOR), (left, 2.6, FLOOR))
    VENUE.floor(*((*p, FLOOR) for p in ROOM))
    VENUE.partition((0, 0), (left, 0), FOOT, TOP)
    VENUE.partition((right, 0), (WIDTH, 0), FOOT, TOP)
    VENUE.partition((left, 0), (left, 2.6), FOOT, CEILING)
    VENUE.partition((right, 0), (right, 2.6), FOOT, CEILING)
    VENUE.partition((left, 0), (right, 0), lintel, TOP)
    VENUE.partition(ROOM[0], (left, 2.6), FOOT, CEILING)
    VENUE.partition((right, 2.6), ROOM[1], FOOT, CEILING)
    for a, b in ((ROOM[1], ROOM[2]), (ROOM[2], ROOM[3]), (ROOM[3], ROOM[0])):
        VENUE.partition(a, b, FOOT, CEILING)
    VENUE.obstacle(plan_box(LEFT, *COUNTER), FLOOR, FLOOR + 1.12)
    for s in COUNTER[:2]:
        VENUE.partition(LEFT(s, 0), LEFT(s, COUNTER[2]), FLOOR, FLOOR + 1.12)
    VENUE.obstacle(plan_box(RIGHT, 4.9, 11.4, 0, 0.5), FLOOR, FLOOR + 0.95)
    for i in range(3):
        VENUE.obstacle(plan_box(RIGHT, 5.8 + i * 2.1, 6.2 + i * 2.1, 0.75, 1.15), FLOOR, FLOOR + 0.74)
    u, v = PILLAR
    VENUE.obstacle([(u - 0.2, v - 0.2), (u + 0.2, v - 0.2), (u + 0.2, v + 0.2), (u - 0.2, v + 0.2)], FLOOR, CEILING)
    VENUE.obstacle([(1.3, 13.7), (3.3, 13.7), (3.3, 14.5), (1.3, 14.5)], FLOOR, FLOOR + 1)
    VENUE.patron(2.3, 14.72, FLOOR, (2.3, 12))
    for s in (2.6, 5.4):
        VENUE.patron(*LEFT(s, 0.75), FLOOR, LEFT(s, 3))
    for s in (1.8, 2.8, 4.7, 6.6):
        VENUE.patron(*LEFT(s, COUNTER[3] + 0.45), FLOOR, LEFT(s + 0.1, 1))
    for u, v, towards in ((3.0, 6.2, (3.5, 6.9)), (3.3, 9.9, (2.8, 10.6)), (3.0, 11.9, (3.7, 12.3)), (3.8, 12.3, (3.0, 11.9)), (1.2, 12.0, (1.6, 12.7)), (1.7, 12.9, (1.2, 12.0)), (2.5, 12.8, (2.3, 14)), (0.5, 12.9, (1.7, 12.9)), (3.3, 13.1, (2.3, 14))):
        VENUE.patron(u, v, FLOOR, towards)
    for u, v, towards in ((1.1, -0.9, (1.9, -1.2)), (1.9, -1.2, (1.1, -0.9)), (4.3, -1.3, (3.2, 0))):
        VENUE.patron(u, v, 0.0, towards)
