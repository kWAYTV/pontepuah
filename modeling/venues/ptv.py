"""Pub PTV, Rúa Dona Tareixa 5: a granite house with the bar on the ground floor and a lounge of white sofas upstairs.

The front, the bar and the lounge follow the pub's own photos. How its rooms join and where the stairs are is a guess.
"""
from math import cos, hypot, pi, sin

from venues.venue import Venue, box_plan, cut, side
from venues.furniture import BLACK, DARK_WOOD, STEEL, bar_stool, bottles, chesterfield, footstool, low_table, pendant_lamp, round_table, slot_machine, table_football
from venues.lamplight import Lights
from venues.stone_wall import stone_wall
from venues.strokes import PTV, PTV_WIDTH, circle_line, flat_letters
from shapes.facades import iron_rail
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, IRON, WHITE, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import ashlar
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, panel

OUTSIDE = [(0, 0), (9.57, 0), (9.65, 8.66), (4.12, 10.46)]
INSIDE = [(0.45, 0.3), (9.27, 0.3), (9.35, 8.45), (4.3, 10.0)]
FOOT, FLOOR, CEILING, LOUNGE, LOUNGE_CEILING, EAVES = -2.5, 0.12, 3.02, 3.24, 5.95, 6.6
DOOR = (7.7, 8.8, 2.45)
STAIR = (2.2, 7.0, 1.1)

FRAME = srgb("1c1d20")
PALE_GLASS = srgb("b9c4c6")
DIM_GLASS = srgb("3a3431")
FLOORING = srgb("6a6460")
CEILING_PAINT = srgb("c9c6c0")
SCREEN = srgb("f4eef2")
BLUE, GREEN, WARM = (0.02, 0.07, 1.0), (0.12, 1.0, 0.16), (1.0, 0.72, 0.4)

VENUE = Venue("Pub PTV", ["9180402NG2998S"], (-212.34, -183.1), (-219.31, -189.65), door=(DOOR[0] + DOOR[1]) / 2)
LEFT = (INSIDE[0], INSIDE[3])
LEFT_LENGTH = hypot(LEFT[1][0] - LEFT[0][0], LEFT[1][1] - LEFT[0][1])


def by_left_wall(s, w):
    """A point of the plan `s` metres along the slanted wall and `w` metres out of it."""
    dx, dy = ((b - a) / LEFT_LENGTH for a, b in zip(*LEFT))
    return LEFT[0][0] + dx * s + dy * w, LEFT[0][1] + dy * s - dx * w


def build():
    frame = VENUE.frame()
    outside, room, glow = Model(frame=frame.frame), Model(frame=frame.frame), Model(frame=frame.frame)
    front(outside, glow)
    shell(outside)
    ground, lounge = Lights(room, (0.035, 0.04, 0.09)), Lights(room, (0.03, 0.06, 0.035))
    downstairs(room, glow, ground)
    painted = ground.paint(room)
    upper = Model(frame=frame.frame)
    upstairs(upper, glow, lounge)
    painted.faces += lounge.paint(upper).faces
    painted.faces += glow.faces
    return {"outside": outside, "inside": painted}


def front(model, glow):
    left, right, lintel = DOOR
    width = OUTSIDE[1][0]
    stone = srgb("a8987c")
    for outline in (
        [(0, FOOT), (left, FOOT), (left, EAVES), (0, EAVES)],
        [(right, FOOT), (width, FOOT), (width, EAVES), (right, EAVES)],
        [(left, lintel), (right, lintel), (right, EAVES), (left, EAVES)],
        [(left, FOOT), (right, FOOT), (right, FLOOR), (left, FLOOR)],
    ):
        panel(model, outline, stone, 0)
    for start, end, bottom, top in ((0, left, -1, EAVES), (right, width, -1, EAVES), (left, right, lintel + 0.35, EAVES)):
        ashlar(model, start, end, bottom, top, srgb("7b6d57"), 0.52, 1.0)
    box(model, (0, -0.07, FOOT), (left, 0, -0.02), stone)
    entrance(model)
    window_with_rail(model, glow)
    shuttered_door(model)
    for u in (2.6, 5.8, 8.5):
        upstairs_window(model, glow, u)
    awning(model, glow, 0.95, 5.0)
    awning(model, glow, 7.15, 9.45)
    for u in (1.25, 4.6, 6.95):
        wall_lamp(model, glow, u, 1.75)


def entrance(model):
    """Two glazed leaves in dark metal, standing open."""
    left, right, lintel = DOOR
    for u, facing in ((left, 1), (right, -1)):
        face = [(u, 0, FLOOR), (u, 0.3, FLOOR), (u, 0.3, lintel), (u, 0, lintel)]
        model.face(face if facing > 0 else face[::-1], GRANITE_LIGHT)
        leaf = [(u, 0.3, FLOOR), (u, 0.8, FLOOR), (u, 0.8, lintel - 0.05), (u, 0.3, lintel - 0.05)]
        for a, b in zip(leaf, leaf[1:] + leaf[:1]):
            beam(model, a, b, 0.06, FRAME)
    model.face([(left, 0, lintel), (left, 0.3, lintel), (right, 0.3, lintel), (right, 0, lintel)], GRANITE_LIGHT)
    model.face([(left, -0.25, FLOOR), (right, -0.25, FLOOR), (right, 0.3, FLOOR), (left, 0.3, FLOOR)], GRANITE_LIGHT)
    model.face([(left, -0.25, FOOT), (right, -0.25, FOOT), (right, -0.25, FLOOR), (left, -0.25, FLOOR)], GRANITE_DARK)


def window_with_rail(model, glow):
    left, right, sill, top = 1.95, 3.95, 0.45, 2.95
    middle = (left + right) / 2
    panel(model, rectangle(right - left, top - sill, middle, sill), FRAME, 0.02)
    for u in (middle - 0.48, middle + 0.48):
        panel(model, rectangle(0.84, 1.85, u, sill + 0.08), DIM_GLASS, 0.035)
        flat_letters(model, PTV, u - 0.26, 1.72, 0.52 / PTV_WIDTH, PALE_GLASS, 0.045)
    panel(model, rectangle(right - left, 0.42, middle, top - 0.42), srgb("4b5557"), 0.035)
    rail = model.at(0, -0.09)
    for z in (sill, sill + 0.42, sill + 0.86):
        beam(rail, (left - 0.04, 0, z), (right + 0.04, 0, z), 0.045, IRON)
    for i in range(9):
        u = left + 0.12 + i * (right - left - 0.24) / 8
        for v, radius in ((sill + 0.21, 0.1), (sill + 0.64, 0.1)):
            for size in (radius, radius * 0.5):
                line = circle_line(size, u, v, 8)
                for a, b in zip(line, line[1:]):
                    beam(rail, (a[0], 0, a[1]), (b[0], 0, b[1]), 0.02, IRON, sides=3, caps=False)
        beam(rail, (u + 0.11, 0, sill), (u + 0.11, 0, sill + 0.86), 0.022, IRON, sides=3, caps=False)
    box(model, (left - 0.1, -0.1, sill - 0.2), (right + 0.1, 0, sill - 0.02), GRANITE_LIGHT, underside=True)


def shuttered_door(model):
    left, right, foot, top = 5.3, 6.35, 0.3, 2.75
    middle, width = (left + right) / 2, right - left
    panel(model, rectangle(width + 0.4, top - foot + 0.2, middle, foot), GRANITE_LIGHT, 0.015)
    panel(model, rectangle(width, top - foot, middle, foot), FRAME, 0.025)
    for i in range(20):
        panel(model, rectangle(width - 0.08, 0.018, middle, foot + 0.1 + i * 0.12), srgb("35363a"), 0.032)
    box(model, (left - 0.2, -0.32, FOOT), (right + 0.2, 0, foot), GRANITE)
    box(model, (left - 0.3, -0.62, FOOT), (right + 0.3, -0.32, foot - 0.17), GRANITE)


def upstairs_window(model, glow, u):
    panel(model, rectangle(1.3, 1.75, u, 4.0), GRANITE_LIGHT, 0.02)
    panel(model, rectangle(1.0, 1.45, u, 4.15), FRAME, 0.035)
    lit = glow
    for low, height in ((4.21, 0.62), (4.9, 0.64)):
        lit.face([(u - 0.44, -0.045, low), (u + 0.44, -0.045, low), (u + 0.44, -0.045, low + height), (u - 0.44, -0.045, low + height)], srgb("93a59e"))
    flat_letters(lit, PTV, u - 0.22, 5.12, 0.44 / PTV_WIDTH, FRAME, 0.05)
    box(model, (u - 0.72, -0.12, 3.86), (u + 0.72, 0, 4.0), GRANITE_LIGHT, underside=True)


def awning(model, glow, left, right):
    """Black, rolled almost all the way up, with the name on its valance."""
    out, top, low = 0.72, 3.3, 3.02
    model.face([(left, -out, low), (right, -out, low), (right, -0.05, top), (left, -0.05, top)], FRAME)
    model.face([(left, -out, low - 0.32), (right, -out, low - 0.32), (right, -out, low), (left, -out, low)], FRAME)
    model.face([(right, -out, low - 0.32), (left, -out, low - 0.32), (left, -out + 0.01, low), (right, -out + 0.01, low)], FRAME)
    model.face([(left, -0.05, top - 0.02), (right, -0.05, top - 0.02), (right, -out, low - 0.02), (left, -out, low - 0.02)], FRAME)
    box(model, (left, -0.16, top - 0.06), (right, 0, top + 0.1), STEEL, underside=True)
    middle, unit = (left + right) / 2, 0.052
    valance = model.at(0, -out)
    flat_letters(valance, PTV, middle - PTV_WIDTH * unit / 2, low - 0.23, unit, WHITE, 0.012, 0.6)
    for u in (left + 0.3, right - 0.3):
        for radius, color in ((0.12, WHITE), (0.1, srgb("8a1f24")), (0.045, WHITE)):
            panel(valance, [(u + radius * cos(a * pi / 6), low - 0.16 + radius * sin(a * pi / 6)) for a in range(12)], color, 0.012 + (0.12 - radius) * 0.05)


def wall_lamp(model, glow, u, z):
    box(model, (u - 0.1, -0.05, z), (u + 0.1, 0, z + 0.42), STEEL, underside=True)
    arc = [(u - 0.075 + 0.15 * i / 4, -0.05 - 0.09 * sin(pi * i / 4)) for i in range(5)]
    prism(glow, arc, z + 0.04, z + 0.38, srgb("f3f1e8"), underside=True)
    for v in (z + 0.13, z + 0.26):
        box(model, (u - 0.1, -0.155, v), (u + 0.1, -0.13, v + 0.025), STEEL)


def shell(model):
    """The other walls, which stand against the neighbours, and the roof."""
    for a, b in zip(OUTSIDE[1:], [*OUTSIDE[2:], OUTSIDE[0]]):
        wall, length = along(model, a, b)
        panel(wall, [(0, FOOT), (length, FOOT), (length, EAVES), (0, EAVES)], GRANITE, 0)
    pitched_roof(model, OUTSIDE, EAVES, 0.42, overhang=0.35)


def inner_walls(model, bottom, top, holes, seed):
    """The four walls as seen from the room, starting with the slanted one."""
    ring = [INSIDE[0], INSIDE[3], INSIDE[2], INSIDE[1]]
    frames = []
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        wall, length = along(model, a, b)
        stone_wall(wall, length, bottom, top, holes.get(i, ()), seed + i)
        frames.append((wall, length))
    return frames


def downstairs(room, glow, lights):
    left, right, lintel = DOOR
    front_right = INSIDE[1][0]
    door = (front_right - right, front_right - left, FLOOR, lintel)
    walls = inner_walls(room, FLOOR, LOUNGE, {3: (door,)}, 11)
    room.face([(*p, FLOOR) for p in INSIDE], FLOORING)
    start, end, width = STAIR
    for part in open_plan():
        room.face([(*p, CEILING) for p in reversed(part)], CEILING_PAINT)
    stairs(room)

    # The bar, along the back and turning towards the street.
    counter = [(5.0, 6.2), (8.0, 6.2), (8.0, 4.4), (8.55, 4.4), (8.55, 6.75), (5.0, 6.75)]
    prism(room, counter, FLOOR, 1.12, srgb("20222a"))
    prism(room, [(4.95, 6.12), (7.92, 6.12), (7.92, 4.3), (8.6, 4.3), (8.6, 6.82), (4.95, 6.82)], 1.12, 1.18, srgb("3a3d48"), underside=True)
    for a, b in (((5.0, 6.18), (7.97, 6.18)), ((7.97, 6.18), (7.97, 4.35))):
        beam(glow, (*a, 1.09), (*b, 1.09), 0.03, srgb("3d6bff"))
        lights.tube([(*a, 1.05), (*b, 1.05)], BLUE, 0.9, 0.5)
    back, back_length = walls[1]
    for z in (1.3, 1.75, 2.2):
        box(back, (1.0, -0.3, z), (back_length - 0.4, -0.03, z + 0.04), DARK_WOOD, underside=True)
        bottles(back, 1.1, back_length - 0.5, -0.17, z + 0.04, int(z * 100))
        glow_strip(glow, back, 1.0, back_length - 0.4, -0.05, z - 0.02)
    lights.tube([back_point(back_length, 1.0, 0.35, 1.8), back_point(back_length, back_length - 0.4, 0.35, 1.8)], BLUE, 2.2, 0.8)
    for u, v in ((5.5, 5.7), (6.3, 5.7), (7.1, 5.7), (7.5, 4.9)):
        bar_stool(room.at(u, v, FLOOR))
        for w, x in ((u + 0.25, v + 0.75),):
            lathe(room.at(w, x if v > 5 else 5.0, 1.18), [(0.03, 0), (0.036, 0.13), (0, 0.02)], 8, srgb("9fc6ff"))
    for u in (5.4, 6.5, 7.6):
        pendant_lamp(room.at(u, 6.0, FLOOR), glow.at(u, 6.0, FLOOR), CEILING - FLOOR, 1.95)
        lights.bulb((u, 6.0, 2.0), WARM, 0.35, 0.5)
    lights.tube([(4.6, 1.2, 2.6), (9.0, 1.2, 2.6)], BLUE, 1.5, 1.6)
    lights.tube([(5.0, 4.0, 2.6), (9.0, 4.0, 2.6)], BLUE, 1.5, 1.6)
    lights.tube([(3.2, 3.0, 2.6), (5.0, 8.3, 2.6)], BLUE, 1.3, 1.6)
    lights.bulb((8.2, 0.9, 2.2), WARM, 0.45, 1.0)

    right_wall, _ = walls[2]
    logo(room, glow, right_wall, 5.6, 1.95)
    lights.bulb((8.9, 2.85, 2.1), (0.8, 0.85, 1.0), 0.6, 0.6)
    table_football(room.at(5.4, 2.4, FLOOR))
    for i, u in enumerate((3.1, 3.95)):
        slot_machine(room.at(u, 0.6, FLOOR, 180), glow.at(u, 0.6, FLOOR, 180))
        lights.bulb((u, 1.2, 1.4), (1.0, 0.5, 0.35), 0.7, 0.5)
    round_table(room.at(8.75, 2.9, FLOOR), 1.05, 0.3)
    walkable_downstairs(counter)


def open_plan():
    """The floor upstairs, without the opening over the stairs, in convex parts."""
    start, end, width = STAIR
    beside = side((by_left_wall(0, width), by_left_wall(1, width)), 0)
    before = side((by_left_wall(start, 0), by_left_wall(start, 1)), 0)
    after = side((by_left_wall(end, 0), by_left_wall(end, 1)), 0)
    opposite = lambda test: lambda p: -test(p)
    along_wall = cut(INSIDE, beside)
    return [cut(INSIDE, opposite(beside)), cut(along_wall, opposite(before)), cut(along_wall, after)]


def back_point(length, along_wall, out, z):
    """A point in front of the back wall, in the plan."""
    (ax, ay), (bx, by) = INSIDE[3], INSIDE[2]
    dx, dy = (bx - ax) / length, (by - ay) / length
    return ax + dx * along_wall + dy * out, ay + dy * along_wall - dx * out, z


def glow_strip(glow, wall, start, end, y, z):
    strip = Model(glow.faces, wall.frame)
    beam(strip, (start, y, z), (end, y, z), 0.025, srgb("4f7bff"))


def logo(room, glow, wall, u, z):
    """The lit white box with the name, a little askew."""
    shape = [(u - 0.36, z + 0.03), (u + 0.3, z - 0.03), (u + 0.36, z + 0.5), (u - 0.3, z + 0.56)]
    sign = Model(glow.faces, wall.frame)
    panel(sign, shape, WHITE, 0.14)
    flat_letters(sign, PTV, u - 0.24, z + 0.2, 0.48 / PTV_WIDTH, srgb("14161c"), 0.15, 0.6)
    for (a, b), (c, d) in zip(shape, shape[1:] + shape[:1]):
        wall.face([(a, -0.14, b), (a, 0, b), (c, 0, d), (c, -0.14, d)], BLACK)


def stairs(room):
    start, end, width = STAIR
    count = 17
    for i in range(count):
        low, high = start + (end - start) * i / count, start + (end - start) * (i + 1) / count
        ring = [by_left_wall(low, 0), by_left_wall(low, width), by_left_wall(high, width), by_left_wall(high, 0)]
        prism(room, ring, FLOOR, FLOOR + (LOUNGE - FLOOR) * (i + 1) / count, DARK_WOOD)
        if i % 2 == 0:
            foot = FLOOR + (LOUNGE - FLOOR) * (i + 1) / count
            u, v = by_left_wall((low + high) / 2, width - 0.04)
            beam(room, (u, v, foot), (u, v, foot + 0.95), 0.03, IRON, caps=False)
    a, b = by_left_wall(start, width - 0.04), by_left_wall(end, width - 0.04)
    beam(room, (*a, FLOOR + 1.1), (*b, LOUNGE + 0.95), 0.05, IRON)


def upstairs(room, glow, lights):
    windows = [(INSIDE[1][0] - u - 0.5, INSIDE[1][0] - u + 0.5, 4.1, 5.45) for u in (2.6, 5.8, 8.5)]
    walls = inner_walls(room, LOUNGE, LOUNGE_CEILING, {}, 31)
    for part in open_plan():
        room.face([(*p, LOUNGE) for p in part], DARK_WOOD)
        for a, b in zip(part, part[1:] + part[:1]):
            wall, length = along(room, a, b)
            panel(wall, [(0, CEILING), (length, CEILING), (length, LOUNGE), (0, LOUNGE)], CEILING_PAINT, 0)
    room.face([(*p, LOUNGE_CEILING) for p in reversed(INSIDE)], CEILING_PAINT)
    front_wall, _ = walls[3]
    for left, right, low, high in windows:
        screen(room, glow, front_wall, left, right, low, high)
        u = INSIDE[1][0] - (left + right) / 2
        lights.bulb((u, 0.8, 4.8), (0.95, 0.8, 0.95), 0.5, 0.6)
    right_wall, right_length = walls[2]
    for left in (1.3, 5.0):
        screen(room, glow, right_wall, left, left + 1.1, 4.1, 5.45)
    # Green light runs behind a ledge under the ceiling, as in the photos.
    ring = [INSIDE[0], INSIDE[3], INSIDE[2], INSIDE[1]]
    for (wall, length), (a, b) in zip(walls, zip(ring, ring[1:] + ring[:1])):
        box(wall, (0, -0.22, 5.72), (length, -0.16, 5.86), srgb("e8e6e0"), underside=True)
        strip = Model(glow.faces, wall.frame)
        beam(strip, (0.05, -0.1, 5.8), (length - 0.05, -0.1, 5.8), 0.03, srgb("8dffa0"))
        dx, dy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
        inward = lambda p: (p[0] + dy * 0.14, p[1] - dx * 0.14, 5.78)
        lights.tube([inward(a), inward(b)], GREEN, 1.7, 1.0)

    chesterfield(room.at(8.75, 5.9, LOUNGE, -90), 2.0)
    chesterfield(room.at(7.2, 7.95, LOUNGE, -17), 1.9)
    chesterfield(room.at(7.0, 4.4, LOUNGE, 160), 1.0)
    low_table(room.at(7.35, 6.1, LOUNGE, 80))
    footstool(room.at(6.3, 5.5, LOUNGE))
    footstool(room.at(6.2, 6.4, LOUNGE))
    chesterfield(room.at(8.75, 2.2, LOUNGE, -90), 1.9)
    chesterfield(room.at(6.6, 1.0, LOUNGE, 180), 1.8)
    low_table(room.at(7.3, 2.3, LOUNGE, 0))
    footstool(room.at(6.2, 2.7, LOUNGE))
    start, end, width = STAIR
    a, b = by_left_wall(start, width), by_left_wall(end, width)
    wall, length = along(room, a, b)
    iron_rail(wall, 0, length, 0, LOUNGE, 1.0, 0.14)
    a, b = by_left_wall(start, 0), by_left_wall(start, width)
    wall, length = along(room, a, b)
    iron_rail(wall, 0, length, 0, LOUNGE, 1.0, 0.14)
    walkable_upstairs()


def screen(room, glow, wall, left, right, low, high):
    """A window painted white, lit from behind and with the name on its upper half."""
    middle, width = (left + right) / 2, right - left
    box(wall, (left - 0.08, -0.1, low - 0.08), (right + 0.08, 0, high + 0.08), BLACK, underside=True)
    lit = Model(glow.faces, wall.frame)
    split = (low + high) / 2
    panel(lit, rectangle(width - 0.08, split - low - 0.05, middle, low + 0.02), srgb("cfe6e2"), 0.11)
    panel(lit, rectangle(width - 0.08, high - split - 0.05, middle, split + 0.03), SCREEN, 0.11)
    flat_letters(lit, PTV, middle - 0.2, split + 0.25, 0.4 / PTV_WIDTH, srgb("17171a"), 0.12)


def walkable_downstairs(counter):
    left, right, lintel = DOOR
    VENUE.room(INSIDE, FLOOR, CEILING, [0.4, 0.5, 1.15])
    VENUE.floor(*((*p, FLOOR) for p in INSIDE))
    VENUE.floor((left, -0.7, 0.02), (right, -0.7, 0.02), (right, 0.3, FLOOR), (left, 0.3, FLOOR))
    middle = 0.15
    VENUE.partition((0, middle), (left, middle), FOOT, EAVES)
    VENUE.partition((right, middle), (OUTSIDE[1][0], middle), FOOT, EAVES)
    VENUE.partition((left, middle), (right, middle), lintel, EAVES)
    for a, b in zip(OUTSIDE[1:], [*OUTSIDE[2:], OUTSIDE[0]]):
        VENUE.partition(a, b, FOOT, EAVES)
    for a, b in ((INSIDE[1], INSIDE[2]), (INSIDE[2], INSIDE[3]), (INSIDE[3], INSIDE[0])):
        VENUE.partition(a, b, FOOT, EAVES)
    VENUE.obstacle(counter, FLOOR, 1.15)
    VENUE.partition((5.0, 6.75), (5.0, 9.3), FLOOR, 1.15)
    VENUE.partition((8.55, 4.4), (9.3, 4.4), FLOOR, 1.15)
    VENUE.obstacle(box_plan(5.4, 2.4, 1.5, 0.85), FLOOR, 0.95)
    VENUE.obstacle(box_plan(3.5, 0.55, 1.5, 0.6), FLOOR, 1.75)
    VENUE.obstacle(box_plan(8.75, 2.9, 0.4, 0.4), FLOOR, 1.05)
    start, end, width = STAIR
    VENUE.floor((*by_left_wall(start - 0.2, 0), FLOOR), (*by_left_wall(start - 0.2, width), FLOOR), (*by_left_wall(end, width), LOUNGE), (*by_left_wall(end, 0), LOUNGE))
    VENUE.partition(by_left_wall(start + 0.3, width), by_left_wall(end, width), FLOOR, LOUNGE + 1)
    VENUE.partition(by_left_wall(end, 0), by_left_wall(end, width), FLOOR, LOUNGE - 0.35)
    for u, v, towards in (
        (6.3, 7.35, (6.3, 5)), (7.4, 7.4, (7.2, 5)), (5.9, 5.55, (6.3, 7)), (6.75, 5.5, (6.3, 7)), (7.35, 5.6, (7.4, 7)),
        (4.9, 3.25, (4.9, 2)), (5.9, 3.25, (5.9, 2)), (5.4, 1.45, (5.4, 3)), (3.95, 1.35, (3.95, 0)), (8.35, 3.4, (8.8, 2.8)),
        (4.6, 5.0, (5.2, 5.4)), (5.2, 5.1, (4.6, 5.0)),
    ):
        VENUE.patron(u, v, FLOOR, towards)
    # Nobody goes home when it gets full: the street is part of the pub.
    for u, v, towards in ((3.0, -1.5, (4.0, -1.9)), (4.0, -1.9, (3.0, -1.5)), (3.7, -1.0, (3.4, -2)), (6.9, -1.7, (7.6, -2.1)), (7.5, -2.2, (6.9, -1.7))):
        VENUE.patron(u, v, round(-0.75 + 0.082 * u, 2), towards)


def walkable_upstairs():
    VENUE.room(INSIDE, LOUNGE, LOUNGE_CEILING, [0.5, 1.05, 0.5])
    for part in open_plan():
        VENUE.floor(*((*p, LOUNGE) for p in part))
    start, end, width = STAIR
    VENUE.partition(by_left_wall(start, 0), by_left_wall(start, width), LOUNGE - 0.2, LOUNGE + 1)
    for u, v, wide, deep in ((8.75, 5.9, 0.9, 2.0), (7.35, 7.9, 1.9, 0.9), (7.0, 4.4, 1.0, 0.9), (7.35, 6.1, 0.6, 0.9), (8.75, 2.2, 0.9, 1.9), (6.6, 1.0, 1.8, 0.9), (7.3, 2.3, 0.9, 0.6)):
        VENUE.obstacle(box_plan(u, v, wide, deep), LOUNGE - 0.1, LOUNGE + 0.6)
    for u, v, towards in ((5.9, 3.6, (5.2, 4.1)), (5.2, 4.2, (5.9, 3.6)), (5.3, 7.4, (5.9, 7.0))):
        VENUE.patron(u, v, LOUNGE, towards)
