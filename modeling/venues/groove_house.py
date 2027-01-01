"""The Groove House, Rúa Real 29: a narrow hip hop club under a block of flats, painted from one end to the other.

The front, the murals, the red ceiling, the records over the purple bar and the DJ's corner covered in photos follow
the club's own photos. How they join, and how deep the club is, is a guess.
"""
from math import cos, pi, sin

from venues.venue import Venue
from venues.club_furniture import decks, high_stool, loudspeaker, mirror_ball, photos, records, spotlight, table_lamp
from venues.furniture import BLACK, DARK_WOOD, STEEL, bottles
from venues.lamplight import Lights
from venues.mural import Mural
from venues.room import beside, flat_ceiling, flat_floor, plain_wall, plan_box, wall_frames
from venues.strokes import flat_letters
from shapes.limbs import pipe
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import IRON, WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.walls import panel

WIDTH = 5.76
INSIDE = [(0.35, 0.35), (5.35, 0.35), (6.5, 12.5), (1.4, 12.5)]
FOOT, FLOOR, CEILING, TOP = -1.5, 0.12, 2.85, 3.95
BAY = (0.4, 2.05, 3.3)
DOOR = (0.78, 1.8, 2.2)
PAINTING = (2.6, 4.95, 0.5)
SIGN_IN_PICTURE = 2.35
LONG_WALL = 12.2
COUNTER = (2.3, 8.1)
BOOTH = (8.5, 10.7)

CONCRETE = srgb("a8a298")
DARK_METAL = srgb("1f2127")
RED_CEILING = srgb("c4242b")
GREY = srgb("80838c")
PURPLE, RED, BLUE, ORANGE = (0.62, 0.12, 1.0), (1.0, 0.1, 0.1), (0.12, 0.2, 1.0), (1.0, 0.45, 0.12)
NINE = [[(0.95, 1.2), (0.5, 0.95), (0.1, 1.35), (0.45, 1.9), (0.95, 1.55), (0.95, 0.9), (0.6, 0)]]
TWO = [[(0.05, 1.5), (0.45, 1.9), (0.9, 1.5), (0.6, 0.8), (0, 0), (0.95, 0)]]

VENUE = Venue("The Groove House", [], (-65.76, -308.62), (-64.64, -314.27), door=(DOOR[0] + DOOR[1]) / 2)
LEFT = beside(INSIDE[0], INSIDE[3])


def build():
    frame = VENUE.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    mural = front(outside)
    lights = Lights(room, (0.05, 0.035, 0.07))
    painting = inside(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "mural": mural, "inside": painted, "painting": painting}


def front(model):
    """Concrete around the door and the painting, under the slab of the floor above."""
    left, right, low = PAINTING
    start, end, top = BAY
    for a, b, bottom, high in ((0, start, FOOT, TOP), (end, left, FOOT, TOP), (right, WIDTH, FOOT, TOP), (left, right, FOOT, low), (left, right, low + 2.8, TOP), (start, end, top, TOP), (start, end, FOOT, FLOOR)):
        box(model, (a, -0.05, bottom), (b, 0.1, high), CONCRETE, underside=True)
    box(model, (0, -0.85, 3.46), (WIDTH, 0, 3.72), srgb("b4afa5"), underside=True)
    for i in range(4):
        sag = [(WIDTH * k / 8, -0.1 - 0.02 * i, 3.4 - 0.035 * i - 0.07 * sin(pi * k / 2) ** 2) for k in range(9)]
        pipe(model, sag, 0.014, BLACK, sides=4)
    entrance(model)
    for u, turn in ((0.14, 1), (WIDTH - 0.2, -1)):
        pipe(model, [(u, -0.13, FOOT), (u, -0.13, 1.55)], 0.07, IRON, sides=8)
        pipe(model, [(u, -0.13, 1.55), (u, -0.13, 3.46)], 0.045, srgb("a8623f"), sides=8)
        for z in (0.35, 1.5):
            pipe(model, [(u, -0.13, z), (u, -0.13, z + 0.07)], 0.088, IRON, sides=8)
        for i in range(5):
            z = 1.7 + i * 0.19
            panel(model.at(u, -0.18), rectangle(0.07, 0.06, 0.0, z), (WHITE, srgb("d8432f"), srgb("2f6fb0"))[(i + turn) % 3], 0)
    flat_letters(model, TWO, 2.14, 2.02, 0.105, BLACK, 0.055, 0.3)
    flat_letters(model, NINE, 2.27, 2.02, 0.105, BLACK, 0.055, 0.3)
    mural = Mural(model.at(left, 0), "groove-house.webp", 4.0, 2.8)
    mural.patch(0, right - left, 0, 2.8, 0.02, wall=model.at(left, 0, low))
    mural.patch(0, end - start, 0, top - 2.25, -0.16, wall=model.at(start, 0, 2.25), shift=(SIGN_IN_PICTURE, 0))
    return mural


def entrance(model):
    """A black bay with the name over the door and arrows welded on its metal."""
    start, end, top = BAY
    left, right, lintel = DOOR
    back = 0.2
    for a, b, low, high in ((start, left, FLOOR, 2.3), (right, end, FLOOR, 2.3), (left, right, lintel, 2.3)):
        panel(model, [(a, low), (b, low), (b, high), (a, high)], DARK_METAL, -back)
    for u, facing in ((start, 1), (end, -1)):
        side = [(u, 0, FLOOR), (u, back, FLOOR), (u, back, top), (u, 0, top)]
        model.face(side if facing > 0 else side[::-1], CONCRETE)
    for i in range(3):
        for a, b in ((start + 0.08, left - 0.05), (right + 0.05, end - 0.05)):
            house(model.at(0, back), (a + b) / 2, 0.45 + i * 0.6, b - a)
    for u, facing in ((left, 1), (right, -1)):
        jamb = [(u, back, FLOOR), (u, 0.36, FLOOR), (u, 0.36, lintel), (u, back, lintel)]
        model.face(jamb if facing > 0 else jamb[::-1], DARK_METAL)
    model.face([(left, back, lintel), (left, 0.36, lintel), (right, 0.36, lintel), (right, back, lintel)], DARK_METAL)
    model.face([(start, -0.25, FLOOR), (end, -0.25, FLOOR), (end, 0.36, FLOOR), (start, 0.36, FLOOR)], CONCRETE)
    model.face([(start, -0.25, FOOT), (end, -0.25, FOOT), (end, -0.25, FLOOR), (start, -0.25, FLOOR)], CONCRETE)


def house(wall, u, v, width):
    """The little roofs of the club's logo."""
    half = width * 0.42
    for a, b in (((u - half, v), (u, v + half * 0.7)), ((u, v + half * 0.7), (u + half, v)), ((u - half * 0.6, v + 0.05), (u - half * 0.6, v - 0.16))):
        beam(wall, (a[0], -0.012, a[1]), (b[0], -0.012, b[1]), 0.022, srgb("34373f"), sides=3, caps=False)


def inside(room, glow, lights):
    left, right, lintel = DOOR
    walls = wall_frames(room, INSIDE)
    front_right = INSIDE[1][0]
    plain_wall(*walls[0], FLOOR, CEILING, GREY, ((front_right - right, front_right - left, FLOOR, lintel),))
    plain_wall(*walls[3], FLOOR, CEILING, GREY)
    flat_floor(room, INSIDE, FLOOR, srgb("6b4a48"))
    flat_ceiling(room, INSIDE, CEILING, RED_CEILING)
    painting = Mural(walls[1][0], "groove-house-inside.webp", LONG_WALL + 5.1, 2.75)
    painting.patch(0, LONG_WALL, 0, CEILING - FLOOR, 0, wall=walls[1][0].at(0, 0, FLOOR))
    painting.patch(0, 5.1, 0, CEILING - FLOOR, 0, wall=walls[2][0].at(0, 0, FLOOR), shift=(LONG_WALL, 0))
    bar(room, glow, lights, walls[3][0])
    booth(room, glow, lights, walls[3][0])
    dance_floor(room, glow, lights)
    door_side = walls[1][0]
    for start in (8.6, 10.2):
        box(door_side, (start, -0.3, 1.08), (start + 1.3, 0, 1.13), DARK_WOOD, underside=True)
        for s in (start + 0.35, start + 0.95):
            high_stool(door_side.at(s, -0.55, FLOOR, 180))
    return painting


def bar(room, glow, lights, wall):
    start, end = COUNTER
    box(wall, (start, -1.6, FLOOR), (end, -1.05, 1.1), srgb("1c1a22"))
    box(wall, (start - 0.05, -1.68, 1.1), (end + 0.05, -1.0, 1.16), srgb("3a3740"), underside=True)
    box(wall, (start, -0.42, FLOOR), (end, 0, 0.95), srgb("17161b"))
    lit = Model(glow.faces, wall.frame)
    panel(lit, [(start, 0.98), (end, 0.98), (end, 1.42), (start, 1.42)], srgb("8a2be0"), 0.02)
    for z in (1.44, 1.84):
        box(wall, (start, -0.34, z), (end, 0, z + 0.05), BLACK, underside=True)
    for i in range(6):
        s = start + (end - start) * i / 5
        box(wall, (s - 0.025, -0.34, 0.95), (s + 0.025, 0, 1.84), BLACK)
    bottles(wall, start + 0.1, end - 0.1, -0.2, 0.96, 3)
    bottles(wall, start + 0.1, end - 0.1, -0.2, 1.49, 4)
    records(wall, start + 0.1, end - 0.1, -0.16, 1.89, 2)
    for s, color in ((start + 2.3, "9fd0ff"), (end - 0.8, "ff8a4a")):
        box(wall, (s, -0.4, 0.97), (s + 0.34, -0.36, 1.25), BLACK)
        panel(lit, rectangle(0.3, 0.22, s + 0.17, 1.0), srgb(color), 0.405)
    for i in range(3):
        s = start + 0.9 + i * 2.0
        spotlight(wall.at(s, -0.75, CEILING), lit.at(s, -0.75, CEILING), srgb("ffd9a8"), 180)
        lights.bulb((*LEFT(s, 0.5), 2.45), (1.0, 0.7, 0.45), 0.9, 0.55)
    lights.tube([(*LEFT(start, 0.45), 1.25), (*LEFT(end, 0.45), 1.25)], PURPLE, 1.7, 0.7)
    lights.tube([(*LEFT(start, 1.9), 0.9), (*LEFT(end, 1.9), 0.9)], PURPLE, 0.35, 0.6)
    for i in range(6):
        high_stool(wall.at(start + 0.5 + i * 0.95, -1.95, FLOOR))


def booth(room, glow, lights, wall):
    """A round counter of white tiles, with a wall of photos and stickers behind the DJ."""
    start, end = BOOTH
    middle = (start + end) / 2
    lit = Model(glow.faces, wall.frame)
    count, half = 14, (end - start) / 2
    arc = [(middle - half * cos(pi * i / count), -0.55 - 0.95 * sin(pi * i / count)) for i in range(count + 1)]
    for i, (a, b) in enumerate(zip(arc, arc[1:])):
        for row in range(7):
            low, high = FLOOR + row * 0.14, FLOOR + (row + 1) * 0.14
            wall.face([(*a, low), (*b, low), (*b, high), (*a, high)], srgb("d9d5cb") if (i + row) % 2 else srgb("c4bfb4"))
    top = FLOOR + 0.98
    prism(wall, [*arc, (end, -0.35), (middle, -0.75), (start, -0.35)][::-1], top, top + 0.05, DARK_WOOD, underside=True)
    decks(wall.at(middle, -1.12, top + 0.05), lit.at(middle, -1.12, top + 0.05))
    table_lamp(wall.at(start + 0.28, -0.75, top + 0.05), lit.at(start + 0.28, -0.75, top + 0.05), srgb("ff6a24"))
    photos(wall, start - 0.1, end + 0.2, 1.15, 2.7, 0.01, 5)
    lights.bulb((*LEFT(start + 0.3, 0.7), 1.5), ORANGE, 2.1, 0.7)
    lights.bulb((*LEFT(middle, 0.9), 2.5), (1.0, 0.9, 0.8), 0.9, 0.7)
    loudspeaker(wall.at(end + 0.45, -0.3, FLOOR + 1.35))


def dance_floor(room, glow, lights):
    for u, v, turn in ((4.9, 5.0, 60), (5.6, 11.6, 130), (2.0, 11.8, 220)):
        loudspeaker(room.at(u, v, 2.05, turn))
    mirror_ball(room, CEILING, 2.42, 0.2, (srgb("ff5a6e"), srgb("5a7bff")))
    mirror_ball(room.at(4.6, 9.8), CEILING, 2.38, 0.22, (srgb("ff5a6e"), srgb("5a7bff")))
    spots = ((3.4, 2.2), (4.2, 4.1), (4.6, 6.3), (4.9, 8.5), (3.6, 10.2), (5.3, 10.6), (4.3, 11.8), (3.6, 5.2), (4.1, 7.5))
    for i, (u, v) in enumerate(spots):
        lights.bulb((u, v, FLOOR + 0.3), (BLUE, RED, (0.3, 0.6, 1.0), (0.9, 0.2, 0.9))[i % 4], 1.9, 0.3)
    for i, (u, v) in enumerate(((3.6, 1.6), (4.2, 4.6), (4.7, 7.8), (4.6, 11.2))):
        spotlight(room.at(u, v, CEILING), glow.at(u, v, CEILING), srgb(("ff5252", "6f8bff")[i % 2]), i * 70)
        lights.bulb((u, v, 2.0), (RED, BLUE)[i % 2], 1.1, 1.3)
    lights.tube([(4.0, 1.5, 2.4), (5.2, 12, 2.4)], RED, 0.75, 1.0)


def walkable():
    left, right, lintel = DOOR
    VENUE.opening([(-0.1, -0.3), (WIDTH + 0.1, -0.3), (WIDTH + 0.1, 0.25), (-0.1, 0.25)])
    VENUE.room(INSIDE, FLOOR, CEILING, [0.95, 0.5, 0.95])
    VENUE.floor(*((*p, FLOOR) for p in INSIDE))
    VENUE.floor((left, -0.7, 0.02), (right, -0.7, 0.02), (right, 0.36, FLOOR), (left, 0.36, FLOOR))
    middle = 0.2
    VENUE.partition((0, middle), (left, middle), FOOT, TOP)
    VENUE.partition((right, middle), (WIDTH, middle), FOOT, TOP)
    VENUE.partition((left, middle), (right, middle), lintel, TOP)
    for a, b in ((INSIDE[1], INSIDE[2]), (INSIDE[2], INSIDE[3]), (INSIDE[3], INSIDE[0])):
        VENUE.partition(a, b, FOOT, CEILING)
    VENUE.obstacle(plan_box(LEFT, *COUNTER, 1.0, 1.65), FLOOR, 1.16)
    VENUE.obstacle(plan_box(LEFT, BOOTH[0], BOOTH[1], 0.5, 1.45), FLOOR, 1.1)
    for s in (COUNTER[0], BOOTH[1]):
        VENUE.partition(LEFT(s, 0), LEFT(s, 1.0), FLOOR, 1.16)
    VENUE.patron(*LEFT(5.2, 0.72), FLOOR, LEFT(5.2, 2))
    VENUE.patron(*LEFT(9.6, 0.5), FLOOR, LEFT(9.6, 2))
    for s in (3.1, 5.0, 5.7, 7.4):
        VENUE.patron(*LEFT(s, 2.05), FLOOR, LEFT(s, 1))
    for u, v, towards in ((4.3, 8.6, (5.0, 9.4)), (5.1, 9.5, (4.3, 8.6)), (3.9, 9.7, (3, 9.6)), (4.5, 10.8, (3.2, 10)), (5.4, 11.1, (4.5, 10.8)), (3.4, 11.5, (4.5, 10.8)), (4.9, 6.9, (4.5, 6.2)), (4.3, 6.1, (4.9, 6.9)), (4.3, 2.6, (4.1, 3.5))):
        VENUE.patron(u, v, FLOOR, towards)
    for u, v, towards in ((2.9, -1.2, (3.7, -1.5)), (3.8, -1.5, (2.9, -1.2)), (3.3, -2.0, (3.3, -1)), (0.3, -1.1, (-0.5, -1.4)), (-0.5, -1.5, (0.3, -1.1))):
        VENUE.patron(u, v, 0.0, towards)
