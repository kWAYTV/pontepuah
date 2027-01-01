"""Bar Celos, Praza de Barcelos 2: a café by day on the south side of the square.

The front follows a photo: the white sign like a strip of film, its thin letters with a flame for the O, the black box below it, the glass
that slides open, the dark warm bar and the terrace between green glass. How the inside is arranged beyond the door is a guess.
"""
from math import cos, pi, sin

from mathutils import Vector

from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box
from shapes.walls import panel
from venues.cafe_furniture import coffee_machine, plastic_chair, square_table
from venues.club_furniture import high_stool
from venues.furniture import BLACK, STEEL, bottles, pendant_lamp
from venues.lamplight import Lights
from venues.room import beside, flat_ceiling, flat_floor, plain_wall, plan_box, wall_frames
from venues.strokes import flat_letters
from venues.venue import Venue, box_plan

# Seen from the square, the front runs from the corner of the side street to the next door.
WIDTH = 8.81
LEFT, RIGHT = 1.0, 7.8
DOOR = (3.0, 5.7)
FLOOR, CEILING, HEAD, TOP = 0.03, 2.9, 2.28, 3.62
FOOT = -1.5
ROOM = [(LEFT, 0.3), (RIGHT, 0.3), (RIGHT, 10.6), (LEFT, 10.6)]
COUNTER = (1.9, 8.3, 1.35, 1.95)
TABLES_LEFT = (2.0, 4.1, 6.2, 8.3)
TERRACE = [(1.9, -2.6), (3.6, -4.6), (1.9, -5.0), (5.7, -2.7), (7.2, -4.5)]

STONE, FRAME, GLASS_EDGE = srgb("b8ae9b"), srgb("1a1a1c"), srgb("7fa69a")
SIGN, INK, FLAME, EMBER = srgb("f6f5f0"), srgb("1d1b1b"), srgb("d8372a"), srgb("f0a03c")
ROSE = srgb("a3517e")
WARM_WOOD, DARK_WOOD, PARQUET = srgb("7a4526"), srgb("3c2318"), srgb("6b3c22")
OCHRE, WINE = srgb("a8662f"), srgb("4c1f20")
PEBBLES, GREEN_GLASS = srgb("b4b0a6"), srgb("6fa08c")
GREY_PLASTIC = srgb("4a5158")
WARM, AMBER = (1.0, 0.78, 0.52), (1.0, 0.62, 0.32)

# Thin letters of the thirties, one unit high, with the width each one takes.
LETTERS = {
    "B": (0.62, [[(0, 0), (0, 1), (0.34, 1), (0.42, 0.9), (0.42, 0.72), (0.32, 0.62), (0, 0.62)], [(0.32, 0.62), (0.5, 0.5), (0.5, 0.12), (0.4, 0), (0, 0)]]),
    "A": (0.6, [[(0, 0), (0, 0.84), (0.12, 1), (0.48, 1), (0.48, 0)], [(0, 0.34), (0.48, 0.34)]]),
    "R": (0.95, [[(0, 0), (0, 1), (0.34, 1), (0.46, 0.88), (0.46, 0.56), (0.34, 0.44), (0, 0.44)], [(0.24, 0.44), (0.5, 0)]]),
    "C": (0.52, [[(0.36, 1), (0.16, 0.86), (0.04, 0.66), (0, 0.5), (0.04, 0.34), (0.16, 0.14), (0.36, 0)]]),
    "E": (0.5, [[(0.36, 1), (0, 1), (0, 0), (0.36, 0)], [(0, 0.34), (0.32, 0.34)]]),
    "L": (0.46, [[(0, 1), (0, 0), (0.34, 0)]]),
    "O": (0.54, []),
    "S": (0.4, [[(0.34, 0.9), (0.22, 1), (0.06, 0.88), (0.06, 0.7), (0.3, 0.36), (0.3, 0.14), (0.16, 0), (0, 0.1)]]),
    "I": (0.16, [[(0, 0), (0, 1)]]),
    "Ñ": (0.6, [[(0, 0), (0, 0.85), (0.46, 0), (0.46, 0.85)], [(0.08, 1.0), (0.2, 1.08), (0.28, 1.0), (0.4, 1.08)]]),
    "P": (0.56, [[(0, 0), (0, 1), (0.34, 1), (0.46, 0.88), (0.46, 0.56), (0.34, 0.44), (0, 0.44)]]),
    "T": (0.5, [[(0, 1), (0.44, 1)], [(0.22, 1), (0.22, 0)]]),
    "V": (0.56, [[(0, 1), (0.24, 0), (0.48, 1)]]),
}

VENUE = Venue("Bar Celos", [], (295.73, 57.15), (287.49, 54.05), door=(DOOR[0] + DOOR[1]) / 2)
WEST = beside(ROOM[2], ROOM[1])


def build():
    frame = VENUE.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    front(outside)
    terrace(outside)
    lights = Lights(room, (0.2, 0.17, 0.15))
    shells(room)
    bar(room, glow, lights)
    tables(room, glow, lights)
    back(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "inside": painted}


def front(model):
    for a, b in ((0, LEFT), (RIGHT, WIDTH)):
        panel(model, [(a, FOOT), (b, FOOT), (b, TOP), (a, TOP)], STONE, 0.05)
    panel(model, [(LEFT, FOOT), (RIGHT, FOOT), (RIGHT, FLOOR), (LEFT, FLOOR)], STONE, 0.05)
    sign(model)
    # The black box of the awning, with the lamps of the terrace under it.
    box(model, (LEFT - 0.1, -1.05, HEAD + 0.1), (RIGHT + 0.1, 0, 2.52), FRAME, underside=True)
    for u in (2.2, 4.4, 6.6):
        model.face([(u - 0.45, -0.5, HEAD + 0.09), (u - 0.45, -0.38, HEAD + 0.09), (u + 0.45, -0.38, HEAD + 0.09), (u + 0.45, -0.5, HEAD + 0.09)], WHITE)
    box(model, (LEFT, -0.05, HEAD), (RIGHT, 0.06, HEAD + 0.12), STEEL, underside=True)
    # Sheets of glass without frames: two at each side, pushed back from the door.
    for u in (LEFT + 0.02, 1.95, DOOR[0], DOOR[1], 6.75, RIGHT - 0.02):
        box(model, (u - 0.012, 0.0, FLOOR), (u + 0.012, 0.03, HEAD), GLASS_EDGE)
    for a, b in ((LEFT, DOOR[0]), (DOOR[1], RIGHT)):
        for v in (FLOOR, HEAD - 0.06):
            box(model, (a, -0.01, v), (b, 0.04, v + 0.06), STEEL, underside=True)
    for v, color in ((1.25, OCHRE), (1.62, WHITE)):
        panel(model, rectangle(0.42, 0.3, 7.3, v), color, 0.015)


def sign(model):
    """A strip of film with the name between two frames of small words."""
    low, high = 2.53, 3.3
    left, right = LEFT - 0.35, RIGHT + 0.35
    box(model, (left, -0.3, low), (right, 0, high), SIGN, underside=True)
    face = model.at(0, -0.3)
    for v in (low + 0.03, high - 0.11):
        for a, b in ((left + 0.05, 2.35), (6.45, right - 0.05)):
            panel(face, [(a, v), (b, v), (b, v + 0.08), (a, v + 0.08)], INK, 0.01)
            count = round((b - a) / 0.13)
            for i in range(count):
                panel(face, rectangle(0.06, 0.04, a + (b - a) * (i + 0.5) / count, v + 0.02), SIGN, 0.014)
    for a in (2.35, 6.45):
        panel(face, rectangle(0.025, high - low - 0.12, a, low + 0.06), INK, 0.01)
    size, u, v = 0.56, 3.15, low + 0.1
    for letter in "BAR":
        u = write(face, letter, u, v, size)
    u += 0.16
    for letter in "CELOS":
        u = write(face, letter, u, v, size)
    for left_edge in (0.95, 6.7):
        for row, word in enumerate(("VIÑOS", "TES", "TAPAS")):
            at = left_edge + 0.12 * (row % 2)
            for letter in word:
                at = write(face, letter, at, low + 0.47 - row * 0.15, 0.12, INK if row else ROSE)


def write(face, letter, u, v, size, color=INK):
    width, strokes = LETTERS[letter]
    flat_letters(face, strokes, u, v, size, color, 0.012, thickness=0.075)
    if letter == "O":
        flame(face, u + 0.2 * size, v + 0.5 * size, size)
    return u + width * size


def flame(face, u, v, size):
    """A pointed ellipse, red around a warmer heart."""
    for reach, wide, tall, color in ((0.012, 0.19, 0.53, INK), (0.016, 0.14, 0.44, FLAME), (0.02, 0.05, 0.28, EMBER)):
        half = [(wide * sin(pi * i / 10) ** 1.3, tall * cos(pi * i / 10)) for i in range(11)]
        outline = [(-x, y) for x, y in half] + [(x, y) for x, y in reversed(half[1:-1])]
        panel(face, [(u + x * size, v + y * size) for x, y in outline], color, reach)


def terrace(model):
    for u, v in TERRACE:
        spot = model.at(u, v, FLOOR - 0.02)
        square_table(spot, BLACK, 0.36)
        for turn in (0, 180) if u < 5 else (90, 270):
            plastic_chair(spot.at(0, 0, 0, turn).at(0, 0.62), GREY_PLASTIC)
    for u in (0.55, 8.35):
        for a, b in ((-1.3, -3.2), (-3.3, -5.3)):
            for v in (a, b):
                beam(model, (u, v, -0.3), (u, v, 1.5), 0.05, STEEL)
            for side in (-1, 1):
                sheet = [(u, a, 0.25), (u, b, 0.25), (u, b, 1.45), (u, a, 1.45)]
                model.face(sheet if side > 0 else sheet[::-1], GREEN_GLASS)


def shells(room):
    (front_wall, width), (right_wall, side), (back_wall, across), (left_wall, far) = wall_frames(room, ROOM)
    plain_wall(front_wall, width, FLOOR, CEILING, DARK_WOOD, ((0.02, width - 0.02, FLOOR, HEAD),))
    for wall, length, color in ((right_wall, side, DARK_WOOD), (back_wall, across, WINE), (left_wall, far, OCHRE)):
        plain_wall(wall, length, FLOOR, CEILING, color)
        panel(wall, [(0, FLOOR), (length, FLOOR), (length, 1.05), (0, 1.05)], WARM_WOOD, 0.02)
        box(wall, (0, -0.05, 1.05), (length, 0, 1.1), DARK_WOOD)
    flat_floor(room, [(LEFT, -0.05), (RIGHT, -0.05), (RIGHT, 0.3), (LEFT, 0.3)], FLOOR, PEBBLES)
    flat_floor(room, ROOM, FLOOR, PARQUET)
    for i in range(1, 17):
        u = LEFT + (RIGHT - LEFT) * i / 17
        room.face([(u - 0.008, 0.3, FLOOR + 0.003), (u + 0.008, 0.3, FLOOR + 0.003), (u + 0.008, 10.6, FLOOR + 0.003), (u - 0.008, 10.6, FLOOR + 0.003)], DARK_WOOD)
    flat_ceiling(room, ROOM, CEILING, srgb("2a1d18"))


def bar(room, glow, lights):
    """Along the right wall, with its lamps in a row."""
    _, (wall, length), *_ = wall_frames(room, ROOM)
    start, end, near, far = COUNTER
    base = wall.at(0, 0, FLOOR)
    box(base, (start, -far, 0), (end, -near, 1.05), WARM_WOOD)
    for i in range(9):
        u = start + 0.3 + (end - start - 0.6) * i / 8
        box(base, (u - 0.03, -far - 0.03, 0.08), (u + 0.03, -far, 0.95), DARK_WOOD)
    box(base, (start - 0.1, -far - 0.14, 1.05), (end + 0.1, -near + 0.05, 1.12), DARK_WOOD, underside=True)
    box(base, (start, -0.5, 0), (end, 0, 0.92), DARK_WOOD)
    coffee_machine(base.at(start + 1.3, -0.25, 0.92).at(0, 0, -0.06))
    for v in (1.45, 1.85, 2.25):
        box(base, (start + 2.2, -0.26, v), (end - 0.2, -0.02, v + 0.03), WARM_WOOD, underside=True)
        bottles(base, start + 2.3, end - 0.3, -0.14, v + 0.03, int(v * 20))
        lights.tube([wall_point(wall, start + 2.3, -0.3, FLOOR + v + 0.3), wall_point(wall, end - 0.3, -0.3, FLOOR + v + 0.3)], AMBER, 0.35, 0.6)
    for i in range(6):
        high_stool(base.at(start + 0.6 + i * 1.1, -far - 0.5, 0), WINE)
    for i in range(5):
        u = start + 0.7 + i * 1.25
        lamp = wall.at(u, -far + 0.25, FLOOR)
        pendant_lamp(lamp, glow_at(glow, lamp), CEILING - FLOOR, 1.95)
        lights.bulb(wall_point(wall, u, -far + 0.25, FLOOR + 1.85), WARM, 1.1, 1.3)


def glow_at(glow, model):
    return Model(glow.faces, model.frame)


def wall_point(wall, x, y, z):
    """A point of a wall in the plan of the room."""
    u, v, height = VENUE.frame().frame.inverted() @ (wall.frame @ Vector((x, y, z)))
    return (u, v, height)


def tables(room, glow, lights):
    """Dark tables along the left wall, under posters and small lamps."""
    *_, (wall, length) = wall_frames(room, ROOM)
    for i, v in enumerate(TABLES_LEFT):
        spot = room.at(LEFT + 0.85, v, FLOOR)
        square_table(spot, DARK_WOOD, 0.38)
        for turn in (0, 180):
            plastic_chair(spot.at(0, 0, 0, turn).at(0, 0.64), BLACK)
        poster(wall, v - 0.3, i)
        lights.bulb((LEFT + 0.5, v, 2.3), WARM, 0.9, 1.2)
        box(wall, (v - 0.37, -0.12, 2.35), (v - 0.23, 0, 2.5), STEEL, underside=True)
        glow_at(glow, wall).face([(v - 0.36, -0.125, 2.36), (v - 0.24, -0.125, 2.36), (v - 0.24, -0.125, 2.49), (v - 0.36, -0.125, 2.49)], srgb("fff0cf"))


def poster(wall, u, i):
    """Framed shapes in the colours of old film posters."""
    panel(wall, rectangle(0.72, 1.0, u, 1.25), BLACK, 0.03)
    panel(wall, rectangle(0.64, 0.92, u, 1.29), (srgb("d9c9a0"), srgb("b6402f"), srgb("2f5f72"), srgb("d9a43c"))[i], 0.035)
    panel(wall, [(u + 0.2 * cos(pi * k / 8), 1.85 + 0.2 * sin(pi * k / 8)) for k in range(16)], (FLAME, SIGN, EMBER, INK)[i], 0.04)
    panel(wall, rectangle(0.46, 0.06, u, 1.42), INK if i != 3 else FLAME, 0.04)


def back(room, glow, lights):
    """The wall at the end: the flame of the sign, lit, over a bench, and the door to the toilets."""
    _, _, (wall, length), _ = wall_frames(room, ROOM)
    bright = glow_at(glow, wall)
    flame(bright, length / 2, 1.95, 1.0)
    lights.bulb((LEFT + length / 2, 10.1, 2.1), (1.0, 0.35, 0.2), 1.0, 1.1)
    box(wall, (2.0, -0.5, FLOOR), (length - 1.2, 0, FLOOR + 0.46), WINE)
    box(wall, (2.0, -0.12, FLOOR + 0.46), (length - 1.2, 0, FLOOR + 0.95), WINE)
    panel(wall, rectangle(0.85, 2.05, 0.95, FLOOR), DARK_WOOD, 0.03)
    panel(wall, rectangle(0.06, 0.06, 1.25, 1.05), STEEL, 0.05)


def walkable():
    # The floors above stand out over the pavement along the whole building.
    VENUE.opening([(-1.5, -7), (21, -7), (21, -0.12), (-1.5, -0.12)], top=TOP)
    VENUE.opening([(0.1, -0.9), (WIDTH - 0.1, -0.9), (WIDTH - 0.1, 0.2), (0.1, 0.2)], top=TOP)
    VENUE.clear([(0, -8), (WIDTH, -8), (WIDTH, -0.2), (0, -0.2)])
    VENUE.dig([(LEFT + 0.05, 0.35), (RIGHT - 0.05, 0.35), (RIGHT - 0.05, 10.55), (LEFT + 0.05, 10.55)])
    VENUE.room(ROOM, FLOOR, CEILING, [1.0, 0.8, 0.6])
    VENUE.floor(*((*point, FLOOR) for point in ROOM))
    VENUE.floor((LEFT, -0.7, -0.05), (RIGHT, -0.7, -0.05), (RIGHT, -0.05, FLOOR), (LEFT, -0.05, FLOOR))
    VENUE.floor((LEFT, -0.05, FLOOR), (RIGHT, -0.05, FLOOR), (RIGHT, 0.35, FLOOR), (LEFT, 0.35, FLOOR))
    for a, b in ((0, DOOR[0]), (DOOR[1], WIDTH)):
        VENUE.partition((a, 0.02), (b, 0.02), FOOT, TOP)
    VENUE.partition((DOOR[0], 0.02), (DOOR[1], 0.02), HEAD, TOP)
    for a, b in ((ROOM[1], ROOM[2]), (ROOM[2], ROOM[3]), (ROOM[3], ROOM[0])):
        VENUE.partition(a, b, FOOT, CEILING)
    VENUE.obstacle(plan_box(WEST, COUNTER[0], COUNTER[1], 0, COUNTER[3] + 0.14), FLOOR, 1.12)
    for v in TABLES_LEFT:
        VENUE.obstacle(box_plan(LEFT + 0.85, v, 0.76, 1.9), FLOOR, 0.85)
    VENUE.obstacle(box_plan((LEFT + RIGHT) / 2 - 0.4, 10.3, 3.6, 0.6), FLOOR, 0.9)
    for u, v in TERRACE:
        VENUE.obstacle(box_plan(u, v, 0.72, 0.72), -0.3, 0.8)
    for u in (0.55, 8.35):
        VENUE.obstacle(box_plan(u, -3.3, 0.1, 4.1), -0.3, 1.5)
    people()


def people():
    for along_bar in (3.0, 6.4):
        VENUE.patron(*WEST(along_bar, 0.85), FLOOR, WEST(along_bar, 3))
    for along_bar, towards in ((2.6, 0.5), (4.9, 0.5), (5.6, 0.5)):
        VENUE.patron(*WEST(along_bar, 2.5), FLOOR, WEST(along_bar, towards))
    VENUE.patron(4.0, 8.9, FLOOR, (2.4, 8.3))
    VENUE.patron(4.3, -3.3, FLOOR - 0.05, (3.6, -4.6))
