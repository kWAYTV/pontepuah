"""Pool House, Rúa dos Palamios 5: a café in front and a billiard hall behind.

The sign with the eight ball, the awning, the window over its marble sill, the slatted screen, the dark red walls over black
boards, the trophies, the cork board, the green lamps and the blackboard with the menu follow photos of the place. How the
rooms follow each other is a guess, and so is the number of tables.
"""
from math import cos, pi, sin

from venues.venue import Venue, box_plan
from venues.cafe_furniture import coffee_machine, dart_machine, square_table, television
from venues.club_furniture import high_stool
from venues.furniture import BLACK, STEEL, bottles, slot_machine
from venues.lamplight import Lights
from venues.pool_furniture import LENGTH as TABLE_LENGTH
from venues.pool_furniture import WIDTH as TABLE_WIDTH
from venues.pool_furniture import cue_rack, eight_ball, pool_table, table_lamps, trophy
from venues.room import beside, flat_ceiling, flat_floor, plain_wall, plan_box, wall_frames
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import circle, rectangle
from shapes.palette import WHITE, srgb
from shapes.printed import printed
from shapes.solids import beam, box, ellipsoid, prism
from shapes.walls import panel

WIDTH, CORNER, OVERHANG = 7.0, -0.6, -0.97
WINDOW = (0.3, 4.1, 0.95)
DOOR = (5.45, 6.6)
FOOT, FLOOR, LINTEL, CEILING, TOP = -2.0, 0.08, 2.75, 2.95, 4.0
BOARDED = 0.84
CAFE = [(0.1, 0.25), (6.85, 0.25), (6.85, 7.6), (0.35, 7.6)]
PASSAGE = [(0.35, 7.6), (3.0, 7.6), (3.0, 11.3), (0.7, 11.3)]
HALL = [(0.7, 11.3), (11.6, 11.3), (11.6, 18.5), (1.36, 18.5)]
ROOMS = (CAFE, PASSAGE, HALL)
SCREEN = (0.15, 2.75, 3.35)
COUNTER = (0.3, 4.6, 1.0, 1.6)
CAFE_TABLES = ((1.0, 1.15), (2.5, 1.15), (3.9, 1.15))
POOL_TABLES = ((1.75, 5.55), (3.5, 15.1), (6.5, 15.1), (9.5, 15.1))

MARBLE = srgb("cfc6b3")
MAROON = srgb("5d3038")
BOARDS = srgb("1c1a1c")
TILES = (srgb("8b867c"), srgb("847f75"))
OAK = srgb("b98a56")
SILVER = srgb("d4d6d9")
SIGN = srgb("121216")
WARM, DAY, GREEN = (1.0, 0.76, 0.46), (0.9, 0.95, 1.0), (0.75, 1.0, 0.8)

VENUE = Venue("Pool House", [], (-299.262, 245.86), (-302.547, 252.041), door=6.0)
RIGHT = beside(CAFE[2], CAFE[1])


def build():
    frame = VENUE.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    front(outside)
    lights = Lights(room, (0.16, 0.15, 0.16))
    shells(room, lights)
    cafe(room, glow, lights)
    passage(room, lights)
    hall(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "inside": painted}


def front(model):
    left, right, sill = WINDOW
    door, jamb = DOOR
    for a, b, low, high in ((CORNER, left, FOOT, TOP), (left, right, FOOT, sill), (right, door, FOOT, TOP), (jamb, WIDTH, FOOT, TOP), (left, right, LINTEL, TOP), (door, jamb, LINTEL, TOP), (door, jamb, FOOT, FLOOR)):
        panel(model, [(a, low), (b, low), (b, high), (a, high)], MARBLE, 0.03)
    for u in (CORNER + 0.45, right + 0.66, right + 1.2):
        panel(model, rectangle(0.012, LINTEL + 0.5, u, -0.5), srgb("a79e8c"), 0.034)
    for u, facing in ((left, 1), (right, -1), (door, 1), (jamb, -1)):
        low = sill if u in (left, right) else FLOOR
        side = [(u, -0.03, low), (u, 0.25, low), (u, 0.25, LINTEL), (u, -0.03, LINTEL)]
        model.face(side if facing > 0 else side[::-1], MARBLE)
    box(model, (left - 0.05, -0.1, sill - 0.05), (right + 0.05, 0.25, sill), srgb("d9d2c2"), underside=True)
    for u in (left, 2.2, right - 0.05):
        box(model, (u, 0.06, sill), (u + 0.05, 0.11, LINTEL), BLACK)
    for a, b in ((left, right), (door, jamb)):
        model.face([(a, -0.03, LINTEL), (a, 0.25, LINTEL), (b, 0.25, LINTEL), (b, -0.03, LINTEL)], BLACK)
    signs(model)
    awning(model)
    menu(model.at(4.78, 0))
    air_conditioning(model.at(WIDTH - 0.06, 0))
    under_the_flats(model)


def signs(model):
    low, high = 3.1, 3.9
    box(model, (0.05, -0.2, low), (6.35, 0, high), SIGN, underside=True)
    panel(model, [(0.05, low), (6.35, low), (6.35, low + 0.035), (0.05, low + 0.035)], srgb("3b3c42"), 0.205)
    eight_ball(model, 0.72, 3.5, 0.33, 0.205)
    end = printed(model, "POOL HOUSE", 1.3, 3.4, 0.33, SILVER, 0.21)
    panel(model, [(1.32, 3.27), (end, 3.27), (end, 3.3), (1.32, 3.3)], SILVER, 0.21)
    eight_ball(model, 5.85, 3.5, 0.28, 0.205)
    drum = model.at(4.95, -0.2)
    box(drum, (-0.03, -0.12, 3.45), (0.03, 0, 3.55), STEEL)
    for turn in (-90, 90):
        side = drum.at(0.1 * (1 if turn > 0 else -1), -0.5, 0, turn)
        panel(side, circle(0.42, 28, 0, 3.5), SIGN, 0)
        eight_ball(side, 0, 3.42, 0.27, 0.004)
        lettering(side, "POOL HOUSE", 0, 3.74, 0.075, SILVER, 0.008)
    for i in range(28):
        a, b = 2 * pi * i / 28, 2 * pi * (i + 1) / 28
        rim = [(x, -0.5 + 0.42 * cos(t), 3.5 + 0.42 * sin(t)) for x, t in ((-0.1, a), (0.1, a), (0.1, b), (-0.1, b))]
        drum.face(rim[::-1], srgb("26262c"))


def awning(model):
    cloth, under = srgb("1d1d22"), srgb("141418")
    a, b, out, low, high = 0.05, 6.95, -1.35, 2.72, 3.08
    model.face([(a, out, low), (b, out, low), (b, -0.04, high), (a, -0.04, high)], cloth)
    model.face([(b, out, low - 0.02), (a, out, low - 0.02), (a, -0.04, high - 0.03), (b, -0.04, high - 0.03)], under)
    beam(model, (a, out, low), (b, out, low), 0.07, srgb("c3c5c8"))
    model.face([(a, out, low - 0.42), (b, out, low - 0.42), (b, out, low), (a, out, low)], cloth)
    model.face([(b, out + 0.01, low - 0.42), (a, out + 0.01, low - 0.42), (a, out + 0.01, low), (b, out + 0.01, low)], under)
    printed(model.at(0, out), "POOL HOUSE", 2.75, low - 0.31, 0.19, WHITE, 0.012)
    for u in (a + 0.2, b - 0.2):
        beam(model, (u, out + 0.05, low - 0.03), (u, -0.05, low - 0.1), 0.04, srgb("8a8c90"))


def menu(wall):
    box(wall, (-0.32, -0.09, 1.35), (0.32, 0, 2.45), SIGN, underside=True)
    for i, width in enumerate((0.3, 0.36, 0.44, 0.26, 0.5, 0.42, 0.3)):
        panel(wall, rectangle(width, 0.028, 0, 2.3 - i * 0.095), srgb("b9bbbe"), 0.095)
    lettering(wall, "POOL HOUSE", 0, 1.44, 0.07, SILVER, 0.095)
    panel(wall.at(2.02, 0), rectangle(0.17, 0.22, 0, 1.5), srgb("d9c24a"), 0.04)


def air_conditioning(model):
    box(model, (-0.55, -0.42, 3.12), (0, -0.03, 3.92), srgb("dcd8cd"), underside=True)
    for v in (3.33, 3.71):
        panel(model, circle(0.17, 16, -0.28, v), srgb("8f8b82"), 0.424)
        panel(model, circle(0.05, 8, -0.28, v), srgb("5a5751"), 0.428)


def under_the_flats(model):
    """The storeys above stand out a metre over the pavement."""
    concrete = srgb("b5ada0")
    model.face([(CORNER, OVERHANG, TOP), (CORNER, 0, TOP), (WIDTH, 0, TOP), (WIDTH, OVERHANG, TOP)], concrete)
    model.face([(WIDTH, 0, FOOT), (WIDTH, OVERHANG, FOOT), (WIDTH, OVERHANG, TOP), (WIDTH, 0, TOP)], MARBLE)


def shells(room, lights):
    """Dark red walls over black boards, and holes where a room leads to the next."""
    left, right, sill = WINDOW
    door, jamb = DOOR
    high = 2.6
    edge = CAFE[1][0]
    holes = {
        (0, 0): ((edge - jamb, edge - door, FLOOR, LINTEL), (edge - right, edge - left, sill, LINTEL)),
        (0, 2): ((0, PASSAGE[1][0] - PASSAGE[0][0], FLOOR, high),),
        (2, 0): ((HALL[1][0] - PASSAGE[1][0], HALL[1][0] - HALL[0][0], FLOOR, high),),
    }
    for i, ring in enumerate(ROOMS):
        roof = high if ring is PASSAGE else CEILING
        flat_floor(room, ring, FLOOR, TILES[0])
        flat_ceiling(room, ring, roof, srgb("3a3638"))
        for k, (wall, length) in enumerate(wall_frames(room, ring)):
            if ring is PASSAGE and k in (0, 2):
                continue
            openings = holes.get((i, k), ())
            plain_wall(wall, length, FLOOR, roof, MAROON, openings)
            u = 0
            for a, b in [*((a, b) for a, b, low, _ in sorted(openings) if low < 0.5), (length, length)]:
                wainscot(wall, u, a)
                u = b
    flat_floor(room, [(door, -0.05), (jamb, -0.05), (jamb, 0.25), (door, 0.25)], FLOOR, MARBLE)
    lights.tube([(1.0, 0.1, 2.0), (4.0, 0.1, 2.0)], DAY, 0.9, 1.3)


def wainscot(wall, start, end):
    if end - start < 0.05:
        return
    box(wall, (start, -0.03, FLOOR), (end, 0, FLOOR + BOARDED), BOARDS)
    box(wall, (start, -0.06, FLOOR + BOARDED), (end, 0, FLOOR + BOARDED + 0.04), srgb("2b2729"), underside=True)
    for i in range(1, int((end - start) / 0.16)):
        u = start + i * 0.16
        panel(wall, rectangle(0.012, BOARDED - 0.08, u, FLOOR + 0.04), srgb("0f0e10"), 0.032)


def cafe(room, glow, lights):
    (_, _), (right_wall, length), _, (left_wall, _) = wall_frames(room, CAFE)
    for u, v in CAFE_TABLES:
        square_table(room.at(u, v, FLOOR), OAK, 0.32)
        for side in (-1, 1):
            bench_stool(room.at(u + side * 0.55, v, FLOOR))
        box(room, (u - 0.05, v - 0.04, FLOOR + 0.75), (u + 0.05, v + 0.04, FLOOR + 0.88), BLACK)
        lights.bulb((u, v, 2.4), WARM, 0.95, 1.2)
    screen(room, glow)
    table, lamps = POOL_TABLES[0], room.at(*POOL_TABLES[0])
    pool_table(room.at(*table, FLOOR), False, 1)
    table_lamps(lamps, glow.at(*table), CEILING)
    lights.tube([(table[0], table[1] - 0.6, 1.7), (table[0], table[1] + 0.6, 1.7)], GREEN, 1.15, 1.1)
    board = left_wall.at(4.6, 0, 1.45)
    box(board, (-0.9, -0.04, 0), (0.9, 0, 0.95), BLACK)
    panel(board, rectangle(1.7, 0.85, 0, 0.05), srgb("b28a58"), 0.045)
    for i in range(9):
        panel(board, rectangle(0.22, 0.28, -0.68 + (i % 5) * 0.33, 0.1 + (i // 5) * 0.4), (WHITE, srgb("dfe6ea"), srgb("8fb0cf"))[i % 3], 0.05)
    for z in (1.5, 2.0):
        shelf = left_wall.at(3.55, -0.12, z)
        box(shelf, (-0.16, -0.12, -0.04), (0.16, 0.12, 0), BLACK, underside=True)
        trophy(shelf)
    counter(room, glow, lights, right_wall)


def bench_stool(model):
    for x in (-0.13, 0.13):
        for y in (-0.13, 0.13):
            beam(model, (x, y, 0.43), (x * 1.15, y * 1.15, 0), 0.028, BLACK, sides=4, caps=False)
    box(model, (-0.18, -0.18, 0.43), (0.18, 0.18, 0.47), OAK, underside=True)


def screen(room, glow):
    """Black slats from floor to ceiling between the café and the first table, with the television on them."""
    start, end, v = SCREEN
    for i in range(20):
        u = start + (end - start) * (i + 0.5) / 20
        box(room, (u - 0.022, v - 0.03, FLOOR), (u + 0.022, v + 0.03, CEILING), srgb("242021"))
    box(room, (start, v - 0.045, FLOOR), (end, v + 0.045, FLOOR + 0.9), BOARDS)
    for z in (0.95, CEILING - 0.1):
        box(room, (start, v - 0.045, z), (end, v + 0.045, z + 0.06), srgb("242021"), underside=True)
    for side, turn in ((-0.05, 0), (0.05, 180)):
        television(room.at(1.45, v + side, 2.2, turn), glow.at(1.45, v + side, 2.2, turn), srgb("3f7fa8"))


def counter(room, glow, lights, wall):
    start, end, near, far = COUNTER
    box(wall, (start, -far, FLOOR), (end, -near, FLOOR + 1.06), BOARDS)
    for i in range(1, 26):
        panel(wall, rectangle(0.012, 0.98, start + i * (end - start) / 26, FLOOR + 0.04), srgb("0f0e10"), far + 0.004)
    box(wall, (start - 0.04, -far - 0.1, FLOOR + 1.06), (end + 0.04, -near + 0.05, FLOOR + 1.12), OAK, underside=True)
    box(wall, (start, -0.5, FLOOR), (end, 0, FLOOR + 0.9), srgb("262325"))
    for z in (1.4, 1.8, 2.2):
        box(wall, (start, -0.28, z), (end, 0, z + 0.035), OAK, underside=True)
        bottles(wall, start + 0.1, end - 0.1, -0.14, z + 0.035, int(z * 17))
        lights.tube([(*RIGHT(start, 0.4), z + 0.22), (*RIGHT(end, 0.4), z + 0.22)], WARM, 0.4, 0.5)
    coffee_machine(wall.at(end - 0.9, -0.28, FLOOR + 0.82))
    for i in range(4):
        high_stool(wall.at(start + 0.6 + i * 1.05, -far - 0.42, FLOOR), BLACK)
        beam(room, (*RIGHT(start + 0.6 + i * 1.05, far - 0.2), CEILING), (*RIGHT(start + 0.6 + i * 1.05, far - 0.2), 2.32), 0.012, BLACK, sides=3, caps=False)
        ellipsoid(glow, (*RIGHT(start + 0.6 + i * 1.05, far - 0.2), 2.26), (0.06, 0.06, 0.08), srgb("ffdc9a"), rings=5, sides=8)
        lights.bulb((*RIGHT(start + 0.6 + i * 1.05, far), 2.2), WARM, 0.75, 0.9)


def passage(room, lights):
    """The blackboard with today's menu hangs on the way to the hall, under a string of bulbs."""
    _, (right_wall, _), _, (left_wall, length) = wall_frames(room, PASSAGE)
    box(left_wall, (1.0, -0.04, 1.15), (2.1, 0, 2.45), OAK)
    panel(left_wall, rectangle(1.0, 1.2, 1.55, 1.2), srgb("20262a"), 0.045)
    lettering(left_wall, "MENU", 1.55, 2.2, 0.11, WHITE, 0.05)
    for i in range(7):
        panel(left_wall, rectangle((0.72, 0.5, 0.64, 0.78, 0.45, 0.6, 0.3)[i], 0.02, 1.5, 2.06 - i * 0.1), srgb("c9cfd2"), 0.05)
    for i in range(9):
        u, v = 2.9, 7.75 + i * 0.42
        ellipsoid(room, (u, v, 2.42 - 0.06 * sin(i * pi / 2) ** 2), (0.03, 0.03, 0.04), srgb("ffe2a0"), rings=4, sides=6)
    slot_machine(right_wall.at(1.9, -0.28, FLOOR), room.at(*beside(PASSAGE[2], PASSAGE[1])(1.9, 0.28), FLOOR, -90))
    lights.tube([(1.9, 8.0, 2.4), (1.9, 11.0, 2.4)], WARM, 0.95, 1.3)


def hall(room, glow, lights):
    (front_wall, _), (right_wall, _), (back_wall, length), _ = wall_frames(room, HALL)
    for i, (u, v) in enumerate(POOL_TABLES[1:]):
        pool_table(room.at(u, v, FLOOR), i == 1, i + 2)
        table_lamps(room.at(u, v), glow.at(u, v), CEILING)
        lights.tube([(u, v - 0.6, 1.7), (u, v + 0.6, 1.7)], GREEN, 1.3, 1.25)
        lights.bulb((u, v, 2.6), WARM, 0.5, 2.2)
    for s in (1.6, 4.9):
        cue_rack(back_wall.at(s, 0, FLOOR + 0.35))
    for s in (7.4, 8.4):
        dart_machine(back_wall.at(s, -0.25, FLOOR), Model(glow.faces, back_wall.at(s, -0.25, FLOOR).frame))
    eight_ball(front_wall, 3.6, 1.95, 0.5, 0.01)
    for s in (1.2, 3.4, 5.6):
        table = right_wall.at(s, -0.45, FLOOR)
        beam(table, (0, 0, 0), (0, 0, 1.02), 0.06, BLACK)
        prism(table, circle(0.26, 14), 1.02, 1.05, OAK, underside=True)
        high_stool(right_wall.at(s + 0.6, -0.4, FLOOR), BLACK)
    for u in (2.0, 5.0, 8.0, 10.8):
        lights.bulb((u, 12.0, 2.6), WARM, 0.7, 1.5)
        lights.bulb((u, 17.9, 2.6), WARM, 0.6, 1.4)


def walkable():
    left, right, sill = WINDOW
    door, jamb = DOOR
    VENUE.opening([(CORNER - 0.1, -1.2), (WIDTH, -1.2), (WIDTH, 0.15), (CORNER - 0.1, 0.15)], top=TOP)
    VENUE.dig([(-0.05, 0.3), (6.95, 0.3), (11.7, 11.2), (11.7, 18.6), (1.25, 18.6)])
    for ring, high in ((CAFE, CEILING), (PASSAGE, 2.6), (HALL, CEILING)):
        VENUE.room(ring, FLOOR, high, [1.0, 0.86, 0.72])
        VENUE.floor(*((*p, FLOOR) for p in ring))
    VENUE.floor((door, -0.5, 0), (jamb, -0.5, 0), (jamb, 0.0, FLOOR), (door, 0.0, FLOOR))
    VENUE.floor((door, 0.0, FLOOR), (jamb, 0.0, FLOOR), (jamb, 0.3, FLOOR), (door, 0.3, FLOOR))
    VENUE.partition((CORNER, 0.1), (left, 0.1), FOOT, TOP)
    VENUE.partition((left, 0.1), (right, 0.1), FOOT, TOP)
    VENUE.partition((right, 0.1), (door, 0.1), FOOT, TOP)
    VENUE.partition((jamb, 0.1), (WIDTH, 0.1), FOOT, TOP)
    VENUE.partition((WIDTH, OVERHANG), (WIDTH, 0.1), FOOT, TOP)
    for a, b in (
        (CAFE[1], CAFE[2]), (CAFE[2], PASSAGE[1]), (CAFE[3], CAFE[0]), (PASSAGE[1], PASSAGE[2]), (PASSAGE[3], PASSAGE[0]),
        (HALL[1], PASSAGE[2]), (HALL[1], HALL[2]), (HALL[2], HALL[3]), (HALL[3], HALL[0]),
    ):
        VENUE.partition(a, b, FOOT, CEILING)
    VENUE.partition((SCREEN[0], SCREEN[2]), (SCREEN[1], SCREEN[2]), FLOOR, CEILING)
    VENUE.obstacle(plan_box(RIGHT, *COUNTER), FLOOR, FLOOR + 1.12)
    VENUE.partition(RIGHT(COUNTER[1], 0), RIGHT(COUNTER[1], COUNTER[2]), FLOOR, FLOOR + 1.12)
    for u, v in CAFE_TABLES:
        VENUE.obstacle(box_plan(u, v, 0.62, 0.62), FLOOR, FLOOR + 0.75)
    for u, v in POOL_TABLES:
        VENUE.obstacle(box_plan(u, v, TABLE_WIDTH, TABLE_LENGTH), FLOOR, FLOOR + 0.85)
    people()


def people():
    VENUE.patron(*RIGHT(2.4, 0.7), FLOOR, RIGHT(2.4, 3))
    for s in (1.1, 3.2):
        VENUE.patron(*RIGHT(s, 2.1), FLOOR, RIGHT(s, 1))
    for u, v, towards in (
        (1.75, 7.15, (1.75, 5.5)), (3.0, 5.6, (1.75, 5.55)), (4.9, 14.6, (3.5, 15.1)), (2.3, 15.6, (3.5, 15.1)), (6.5, 13.3, (6.5, 15)),
        (8.0, 15.5, (6.5, 15.1)), (9.5, 16.9, (9.5, 15)), (10.9, 14.3, (9.5, 15.1)), (8.0, 12.2, (8.9, 12.5)), (8.9, 12.5, (8.0, 12.2)),
    ):
        VENUE.patron(u, v, FLOOR, towards)
    for u, v, towards in ((4.6, -1.9, (5.3, -1.6)), (5.3, -1.6, (4.6, -1.9))):
        VENUE.patron(u, v, 0.0, towards)
