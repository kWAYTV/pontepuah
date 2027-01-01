"""El Búho Azul, on the block between Rúa Serra 16 and Avenida de Bos Aires 16: stone walls, a bar under strips of blue
and pink light, and its red and blue neon sign.

The front follows two photos of the street, with the owls painted over it. Inside, a thick stone wall with a doorway
divides the place and its bar in two. The first room has the table football in front of the door, two slot machines to the
right and the pool table, as a regular described it, and the rest follows the bar's own photos.
Where the front is along the building, and what the rest of the building looks like, is a guess.
"""
from math import acos, atan2, cos, degrees, hypot, pi, sin

from venues.venue import Venue, box_plan
from venues.furniture import BLACK, DARK_WOOD, STEEL, bar_stool, bottles, owl, owl_goblet, round_table, slot_machine, table_football
from venues.lamplight import Lights
from venues.mural import Mural
from venues.pool_furniture import LENGTH as POOL_LENGTH
from venues.pool_furniture import WIDTH as POOL_WIDTH
from venues.pool_furniture import pool_table
from venues.stone_wall import stone_wall
from venues.strokes import AZUL, BUHO, circle_line, flat_letters, neon_letters, smooth
from shapes.facades import window
from shapes.model import Model
from shapes.outlines import circle, rectangle
from shapes.palette import GRANITE, GRANITE_LIGHT, IRON, WHITE, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import ashlar, turned_balustrade
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, panel

FRONT_BLOCK = [(0, 0), (18.2, 0), (18.13, 2.57), (0.09, 2.57)]
REAR_BLOCK = [(0.09, 2.57), (18.13, 2.57), (17.85, 12.88), (0.42, 13.23)]
INSIDE = [(3.0, 0.35), (15.6, 0.35), (15.6, 10.2), (3.0, 10.2)]
FOOT, FLOOR, CEILING = -2.5, 0.1, 3.4
FRONT_EAVES, REAR_TOP = 9.3, 13.4
# Where the painted front starts, and the parts of it that stand out, as in modeling/murals.
MURAL = 4.4
MURAL_WIDTH, SHOP_HEIGHT = 6.6, 4.3
SHUTTER = (2.56, 5.36, 0.91, 2.72)
PANEL = 5.5
DOOR = (MURAL + 0.21, MURAL + 1.36, 2.32)
# The wall between the two rooms, its doorway and the one the barman uses, as stretches of its depth.
DIVIDER = (9.2, 9.85)
DOORWAY, HATCH = (3.9, 5.5, 2.45), (8.45, 9.3, 2.15)
FOOTBALL, POOL = (5.25, 2.7), (6.75, 4.85)
TABLES = ((11.3, 1.5), (14.4, 4.2), (11.1, 3.6))
NEAR_END, NEAR_FRONT, CORNER_RADIUS = 5.0, 6.95, 0.9
ARC, RADIUS, REACH = (11.3, 12.6), 6.0, 0.78

RENDER = srgb("8b8b89")
CONCRETE = srgb("a39e94")
NIGHT = srgb("0b1730")
SIGN = srgb("56636a")
BOARDS = srgb("8d8a86")
DARK_PAINT = srgb("1b1c22")
CYAN, PINK, WARM = (0.06, 0.5, 1.0), (1.0, 0.12, 0.62), (1.0, 0.6, 0.25)
RED, BLUE = (1.0, 0.07, 0.04), (0.05, 0.25, 1.0)
CYAN_TUBE, PINK_TUBE, RED_TUBE, BLUE_TUBE = srgb("6fd0ff"), srgb("ff6fd2"), srgb("ff2a14"), srgb("2a6bff")

VENUE = Venue("Búho Azul", ["9682003NG2998S"], (275.45, -310.48), (257.31, -311.92), door=(DOOR[0] + DOOR[1]) / 2)


def build():
    frame = VENUE.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    mural = front(outside)
    blocks(outside)
    lights = Lights(room, (0.045, 0.055, 0.1))
    inside(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "inside": painted, "mural": mural}


def front(model):
    """The stone building with its balcony, and the painted front of the bar. Returns the mural."""
    left, right, lintel = DOOR
    width = FRONT_BLOCK[1][0]
    for start, end, bottom, top in ((0, left, FOOT, SHOP_HEIGHT), (right, width, FOOT, SHOP_HEIGHT), (left, right, lintel, SHOP_HEIGHT), (left, right, FOOT, FLOOR)):
        panel(model, [(start, bottom), (end, bottom), (end, top), (start, top)], GRANITE_LIGHT, 0)
    for start, end in ((0, MURAL), (MURAL + MURAL_WIDTH, width)):
        ashlar(model, start, end, -0.5, SHOP_HEIGHT, srgb("8f8674"), 0.62, 1.1)
    panel(model, [(0, SHOP_HEIGHT), (width, SHOP_HEIGHT), (width, FRONT_EAVES), (0, FRONT_EAVES)], RENDER, 0)
    for u in (2.3, 13.0, 16.0):
        window(model, 1.0, 1.6, u, 1.05, stone=GRANITE_LIGHT, frame=BLACK)
    for i in range(6):
        window(model, 1.05, 2.0, 1.9 + i * 2.88, SHOP_HEIGHT + 0.25, stone=GRANITE_LIGHT)
        window(model, 1.05, 1.5, 1.9 + i * 2.88, 7.3, stone=GRANITE_LIGHT)
    balcony(model)
    doorway(model)
    bar = model.at(MURAL, 0)
    fittings(bar)
    return painting(bar)


def balcony(model):
    start, end, depth = MURAL - 0.1, MURAL + MURAL_WIDTH + 0.1, 0.85
    box(model, (start, -depth, SHOP_HEIGHT), (end, 0, SHOP_HEIGHT + 0.2), CONCRETE, underside=True)
    floor_level = SHOP_HEIGHT + 0.2
    corners = [(start + 0.1, -0.05), (start + 0.1, 0.1 - depth), (end - 0.1, 0.1 - depth), (end - 0.1, -0.05)]
    for a, b in zip(corners, corners[1:]):
        turned_balustrade(model, a, b, floor_level, 0.95, 0.24, WHITE)


def doorway(model):
    left, right, lintel = DOOR
    for u, facing in ((left, 1), (right, -1)):
        face = [(u, -0.06, FLOOR), (u, 0.35, FLOOR), (u, 0.35, lintel), (u, -0.06, lintel)]
        model.face(face if facing > 0 else face[::-1], NIGHT)
    model.face([(left, -0.06, lintel), (left, 0.35, lintel), (right, 0.35, lintel), (right, -0.06, lintel)], NIGHT)
    model.face([(left, -0.25, FLOOR), (right, -0.25, FLOOR), (right, 0.35, FLOOR), (left, 0.35, FLOOR)], CONCRETE)
    model.face([(left, -0.25, FOOT), (right, -0.25, FOOT), (right, -0.25, FLOOR), (left, -0.25, FLOOR)], CONCRETE)
    # The folding grille, drawn back while the bar is open.
    grille, rows, edge = model.at(left + 0.02, 0.05), 11, 0.2
    step = (lintel - FLOOR) / rows
    for i in range(rows):
        low = FLOOR + i * step
        for a, b in ((0, edge), (edge, 0)):
            beam(grille, (a, 0, low), (b, 0, low + step), 0.018, STEEL, sides=3, caps=False)
    for u in (0, edge):
        beam(grille, (u, 0, FLOOR), (u, 0, lintel), 0.022, STEEL, sides=4, caps=False)


def painting(bar):
    left, right, lintel = DOOR[0] - MURAL, DOOR[1] - MURAL, DOOR[2]
    start, end, bottom, top = SHUTTER
    mural = Mural(bar, "buho-azul.webp", MURAL_WIDTH, SHOP_HEIGHT)
    mural.patch(0, left, 0, lintel, 0.06)
    mural.patch(right, start, 0, lintel, 0.06)
    mural.patch(0, start, lintel, SHOP_HEIGHT, 0.06)
    mural.patch(start, end, 0, bottom, 0.06)
    mural.patch(start, end, top, SHOP_HEIGHT, 0.06)
    mural.patch(end, MURAL_WIDTH, 0, SHOP_HEIGHT, 0.06)
    mural.patch(start, end, bottom, top, 0.09)
    # The box the shutter rolls into.
    mural.patch(start - 0.06, end + 0.06, top, top + 0.26, 0.34)
    mural.patch(start - 0.06, end + 0.06, top + 0.26, top + 0.36, 0.34, 0.2)
    return mural


def fittings(bar):
    start, end, bottom, top = SHUTTER
    for u, facing in ((start - 0.06, -1), (end + 0.06, 1)):
        side = [(u, -0.34, top), (u, -0.06, top), (u, -0.06, top + 0.36), (u, -0.2, top + 0.36), (u, -0.34, top + 0.26)]
        bar.face(side if facing > 0 else side[::-1], NIGHT)
    bar.face([(start - 0.06, -0.2, top + 0.36), (end + 0.06, -0.2, top + 0.36), (end + 0.06, -0.06, top + 0.36), (start - 0.06, -0.06, top + 0.36)], NIGHT)
    bar.face([(start - 0.06, -0.06, top), (end + 0.06, -0.06, top), (end + 0.06, -0.34, top), (start - 0.06, -0.34, top)], NIGHT)
    for u in (start, end):
        box(bar, (u - 0.04, -0.12, bottom), (u + 0.04, -0.06, top), NIGHT)
    box(bar, (start - 0.05, -0.14, bottom - 0.05), (end + 0.05, -0.06, bottom), NIGHT, underside=True)
    box(bar, (DOOR[1] - MURAL, -0.09, FOOT), (PANEL, -0.02, 0.1), CONCRETE)
    box(bar, (0, -0.07, FOOT), (MURAL_WIDTH, -0.01, 0), CONCRETE)
    for u, v, wide, high in ((0.09, 2.72, 1.37, 0.5), (1.24, 2.36, 0.92, 0.37)):
        block(bar, rectangle(wide, high, u + wide / 2, v), SIGN, 0.2)
    flat_letters(bar, script(BUHO), 0.2, 2.81, 0.165, WHITE, 0.21, 0.12)
    flat_letters(bar, script(AZUL), 1.34, 2.44, 0.112, WHITE, 0.21, 0.13)
    for u in (0.1, 0.4):
        block(bar, circle(0.19, 14, u + 0.1, 3.72), CONCRETE, 0.2)
        panel(bar, circle(0.15, 14, u + 0.1, 3.72), BLACK, 0.205)
    panel(bar, rectangle(0.2, 0.17, 0.12, 2.42), srgb("e2b21c"), 0.07)


def script(strokes):
    """The signs over the door lean more than the neon inside."""
    return [[(u * 1.32 + v * 0.3, v) for u, v in smooth(stroke)] for stroke in strokes]


def blocks(model):
    sides = [(FRONT_BLOCK[1], FRONT_BLOCK[2], FRONT_EAVES), (FRONT_BLOCK[3], FRONT_BLOCK[0], FRONT_EAVES)]
    sides += [(a, b, REAR_TOP) for a, b in zip(REAR_BLOCK[1:], [*REAR_BLOCK[2:], REAR_BLOCK[0]])]
    for a, b, top in sides:
        wall, length = along(model, a, b)
        panel(wall, [(0, FOOT), (length, FOOT), (length, top), (0, top)], RENDER, 0)
    # The rear block rises behind the front one, and its back looks onto the yard.
    wall, length = along(model, REAR_BLOCK[0], REAR_BLOCK[1])
    panel(wall, [(0, 8), (length, 8), (length, REAR_TOP), (0, REAR_TOP)], RENDER, 0)
    for i in range(6):
        window(wall, 1.05, 1.4, 1.9 + i * 2.88, 11.0, stone=GRANITE_LIGHT)
    wall, length = along(model, REAR_BLOCK[2], REAR_BLOCK[3])
    for z in (1.2, 4.4, 7.6, 10.8):
        for i in range(6):
            window(wall, 1.05, 1.4, 1.6 + i * 2.85, z, stone=GRANITE_LIGHT)
    model.face([(*p, REAR_TOP) for p in REAR_BLOCK], srgb("6d6a66"))
    pitched_roof(model, FRONT_BLOCK, FRONT_EAVES, 0.4, overhang=0.35, gables=(1, 2, 3))


def near_half(out=0.0):
    """The front of the bar in the first room, from its rounded end to the wall. `out` moves it towards the customers."""
    middle, radius = (NEAR_END + CORNER_RADIUS, NEAR_FRONT + CORNER_RADIUS), CORNER_RADIUS + out
    corner = [(middle[0] + radius * cos(pi + i * pi / 16), middle[1] + radius * sin(pi + i * pi / 16)) for i in range(9)]
    return [(NEAR_END - out, 8.8), *corner, (DIVIDER[0], NEAR_FRONT - out)]


def far_half(out=0.0, parts=14):
    """The curve of the bar in the second room, from the wall to its right end."""
    radius = RADIUS + out
    start, end = -acos((DIVIDER[1] - ARC[0]) / radius), REACH - pi / 2
    angles = [start + (end - start) * i / parts for i in range(parts + 1)]
    return [(ARC[0] + radius * cos(angle), ARC[1] + radius * sin(angle)) for angle in angles]


HALVES = (near_half, far_half)


def place_on(half, share, out=0.0):
    """A point of the bar, from its left end (0) to its right end (1), and the way the bar runs there in degrees."""
    points = half()
    lengths = [hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:])]
    left = share * sum(lengths)
    for (a, b), length in zip(zip(points, points[1:]), lengths):
        if left <= length + 1e-6:
            du, dv = (b[0] - a[0]) / length, (b[1] - a[1]) / length
            return (a[0] + du * left + dv * out, a[1] + dv * left - du * out), degrees(atan2(dv, du))
        left -= length


def inside(room, glow, lights):
    left, right, lintel = DOOR
    ring = [INSIDE[0], INSIDE[3], INSIDE[2], INSIDE[1]]
    walls = []
    for i, (a, b) in enumerate(zip(ring, ring[1:] + ring[:1])):
        wall, length = along(room, a, b)
        holes = ((INSIDE[1][0] - right, INSIDE[1][0] - left, FLOOR, lintel),) if i == 3 else ()
        stone_wall(wall, length, FLOOR, CEILING, holes, 51 + i)
        walls.append((wall, length))
    floor(room)
    room.face([(*p, CEILING) for p in reversed(INSIDE)], srgb("4a4a50"))
    first_side = divider(room)
    for half in HALVES:
        counter(room, glow, lights, half)
    back_bar(room, glow, lights, walls[1][0])
    sign(room, glow, lights, walls[0][0])
    details(room, glow, lights, walls[3][0])
    table_football(room.at(*FOOTBALL, FLOOR))
    pool_table(room.at(*POOL, FLOOR, 90), False, 4)
    for machine in (walls[3][0].at(INSIDE[1][0] - 7.5, -0.28, FLOOR), first_side.at(INSIDE[2][1] - 0.95, -0.28, FLOOR)):
        slot_machine(machine, Model(glow.faces, machine.frame))
    for u, v in TABLES:
        round_table(room.at(u, v, FLOOR), 0.78)
        bar_stool(room.at(u + 0.62, v + 0.2, FLOOR))
        bar_stool(room.at(u - 0.4, v + 0.55, FLOOR))
    owl_goblet(room.at(TABLES[0][0], TABLES[0][1] - 0.05, FLOOR + 0.78))
    owl_goblet(room.at(*place_on(far_half, 0.3, -0.2)[0], 1.17))
    lights.tube([(3.6, 1.0, 3.3), (3.6, 4.0, 3.3)], (0.08, 0.25, 0.9), 1.3, 1.4)
    lights.tube([(9, 0.8, 3.3), (15, 0.8, 3.3)], (0.08, 0.3, 1.0), 1.5, 1.3)
    lights.bulb((*FOOTBALL, 2.4), (0.9, 0.8, 0.5), 0.8, 0.9)
    lights.tube([(POOL[0] - 0.7, POOL[1], 2.3), (POOL[0] + 0.7, POOL[1], 2.3)], (0.55, 0.65, 1.0), 1.0, 0.95)
    lights.bulb((8.2, 1.0, 2.2), PINK, 0.6, 0.8)


def divider(room):
    """The stone wall between the two rooms. Returns its side to the first room."""
    near, far = DIVIDER
    low, high = INSIDE[0][1], INSIDE[2][1]
    first_side, length = along(room, (near, high), (near, low))
    second_side, _ = along(room, (far, low), (far, high))
    openings = (DOORWAY, HATCH)
    stone_wall(first_side, length, FLOOR, CEILING, tuple((high - b, high - a, FLOOR, top) for a, b, top in reversed(openings)), 71)
    stone_wall(second_side, length, FLOOR, CEILING, tuple((a - low, b - low, FLOOR, top) for a, b, top in openings), 72)
    stone = srgb("8f8473")
    for a, b, top in openings:
        room.face([(far, a, FLOOR), (near, a, FLOOR), (near, a, top), (far, a, top)], stone)
        room.face([(near, b, FLOOR), (far, b, FLOOR), (far, b, top), (near, b, top)], stone)
        room.face([(near, a, top), (near, b, top), (far, b, top), (far, a, top)], stone)
    return first_side


def floor(room):
    """Long grey boards."""
    (left, low), (right, high) = INSIDE[0], INSIDE[2]
    count = 40
    for i in range(count):
        a, b = low + (high - low) * i / count, low + (high - low) * (i + 1) / count
        tone = 0.5 + 0.09 * ((i * 7) % 5) / 4
        room.face([(left, a, FLOOR), (right, a, FLOOR), (right, b, FLOOR), (left, b, FLOOR)], tuple(c * tone for c in BOARDS))


def ribbon(room, points, bottom, top, color, facing=-1):
    """An upright band along the bar. It faces the room, or the barman if `facing` is 1."""
    for a, b in zip(points, points[1:]):
        face = [(*a, bottom), (*b, bottom), (*b, top), (*a, top)]
        room.face(face if facing < 0 else face[::-1], color)


def shelf(room, near, far, z, color, up=True):
    """A flat band between two lines along the bar."""
    for a, b, c, d in zip(near, near[1:], far[1:], far):
        face = [(*a, z), (*b, z), (*c, z), (*d, z)]
        room.face(face if up else face[::-1], color)


def tube(glow, lights, half, out, z, color, light, strength, reach):
    points = [(*p, z) for p in half(out)]
    for a, b in zip(points, points[1:]):
        beam(glow, a, b, 0.035, color, caps=False)
    lights.tube([(*place_on(half, i / 6, out + 0.05)[0], z - 0.03) for i in range(7)], light, strength, reach)


def counter(room, glow, lights, half):
    inner, front, edge = half(-0.55), half(), half(0.08)
    ribbon(room, front, FLOOR, 1.12, srgb("20242f"))
    ribbon(room, inner, FLOOR, 1.12, DARK_PAINT, 1)
    ribbon(room, edge, 1.12, 1.17, srgb("b9b6b2"))
    shelf(room, edge, inner, 1.17, srgb("8f8c8a"))
    shelf(room, edge, front, 1.12, srgb("8f8c8a"), up=False)
    for a, b in ((inner[0], front[0]), (front[-1], inner[-1])):
        room.face([(*a, FLOOR), (*b, FLOOR), (*b, 1.17), (*a, 1.17)], srgb("20242f"))
    for i in range(6):
        post = turned(room, half, (i + 0.5) / 6, 0.015)
        box(post, (-0.07, -0.03, FLOOR), (0.07, 0.02, 1.12), srgb("9a9690"))
    tube(glow, lights, half, 0.03, 1.08, CYAN_TUBE, CYAN, 1.0, 0.42)
    # The canopy over the bar.
    outer, back = half(0.1), half(-0.5)
    ribbon(room, outer, 2.3, 2.62, srgb("31343a"))
    ribbon(room, back, 2.3, 2.62, DARK_PAINT, 1)
    shelf(room, outer, back, 2.62, DARK_PAINT)
    shelf(room, outer, back, 2.3, srgb("5a4a55"), up=False)
    tube(glow, lights, half, 0.13, 2.31, CYAN_TUBE, CYAN, 1.35, 0.6)
    tube(glow, lights, half, -0.55, 2.27, PINK_TUBE, PINK, 1.3, 0.75)
    # Two owl eyes painted on the front.
    for shift in (-0.022, 0.022):
        eye = turned(room, half, 0.58 + shift, 0.012)
        for radius in (0.1, 0.07):
            line = circle_line(radius, 0, 0.62, 12)
            for a, b in zip(line, line[1:]):
                beam(eye, (a[0], 0, a[1]), (b[0], 0, b[1]), 0.014, srgb("8aa0d8"), sides=3, caps=False)
    for i in range(5):
        bar_stool(room.at(*place_on(half, 0.2 + i * 0.17, 0.6)[0], FLOOR))


def turned(room, half, share, out):
    """The frame of the bar's front at a point of it."""
    point, heading = place_on(half, share, out)
    return room.at(*point, 0, heading)


def back_bar(room, glow, lights, wall):
    """Shelves of bottles in pink light, between two stretches of bare stone."""
    stretches = ((2.7, 5.9), (7.2, 8.6), (10.1, 12.3))
    for start, end in stretches:
        for z in (1.15, 1.55, 1.95):
            box(wall, (start, -0.32, z), (end, -0.05, z + 0.04), DARK_WOOD, underside=True)
            bottles(wall, start + 0.08, end - 0.08, -0.18, z + 0.04, int(start * 10 + z * 100))
    for start, end in ((2.7, 5.9), (7.2, 12.3)):
        box(wall, (start, -0.6, FLOOR), (end, -0.05, 0.95), DARK_PAINT)
    box(wall, (8.75, -0.55, 0.95), (9.95, -0.1, 1.5), srgb("5a3f45"))
    box(wall, (8.85, -0.57, 1.05), (9.85, -0.55, 1.35), STEEL)
    for i in range(6):
        lathe(wall.at(8.9 + i * 0.18, -0.32, 1.5), [(0.035, 0), (0.045, 0.07), (0, 0.05)], 8, WHITE)
    for start, end in stretches:
        strip = Model(glow.faces, wall.frame)
        beam(strip, (start, -0.08, 1.0), (end, -0.08, 1.0), 0.03, PINK_TUBE)
    v = INSIDE[2][1]
    for start, end in ((2.7, 5.9), (7.2, 12.3)):
        lights.tube([(INSIDE[0][0] + start, v - 0.45, 1.05), (INSIDE[0][0] + end, v - 0.45, 1.05)], PINK, 1.6, 0.7)
        lights.tube([(INSIDE[0][0] + start, v - 0.7, 2.4), (INSIDE[0][0] + end, v - 0.7, 2.4)], PINK, 1.5, 0.8)
    for u in (4.4, 11.0):
        shade = wall.at(u, -0.2, 2.45)
        lathe(shade, [(0.17, -0.1), (0.05, 0.12), (0, 0.12)], 6, DARK_WOOD)
        bulb = Model(glow.faces, shade.frame)
        lathe(bulb, [(0.0, -0.13), (0.055, -0.08), (0.05, 0), (0, 0.02)], 8, srgb("ffe2a0"))
        lights.bulb((INSIDE[0][0] + u, v - 0.3, 2.35), WARM, 1.3, 0.45)
    perched = wall.at(7.9, -0.18, 2.2)
    owl(perched, srgb("2a2a30"))
    for u, height in ((0.9, 0.5), (1.6, 0.45)):
        panel(wall, rectangle(0.4, height, u, 1.7), WHITE, 0.07)
        panel(wall, rectangle(0.34, height - 0.06, u, 1.73), srgb("6d7fa8"), 0.075)


def sign(room, glow, lights, wall):
    """The neon, on a black panel under a wide air duct."""
    start, bottom, unit = 2.9, 1.75, 0.34
    panel(wall, rectangle(4.2, CEILING - FLOOR, 4.6, FLOOR), DARK_PAINT, 0.07)
    lit = Model(glow.faces, wall.frame)
    neon_letters(lit, BUHO, start, bottom + 0.42, unit, RED_TUBE, 0.12, 0.016)
    neon_letters(lit, AZUL, start + 1.35, bottom - 0.12, unit, BLUE_TUBE, 0.12, 0.016)
    u, v = INSIDE[0]
    lights.tube([(u + 0.35, v + start, bottom + 0.75), (u + 0.35, v + start + 1.5, bottom + 0.75)], RED, 2.4, 0.75)
    lights.tube([(u + 0.35, v + start + 1.4, bottom + 0.2), (u + 0.35, v + start + 2.9, bottom + 0.2)], BLUE, 2.6, 0.8)
    beam(room, (u + 0.45, v, 3.05), (u + 0.45, v + 6.5, 3.05), 0.42, STEEL, sides=12)
    for i in range(10):
        beam(room, (u + 0.45, v + 0.3 + i * 0.65, 3.05), (u + 0.45, v + 0.34 + i * 0.65, 3.05), 0.45, srgb("8d9092"), sides=12)


def details(room, glow, lights, front_wall):
    at = lambda u: INSIDE[1][0] - u
    # The way out.
    box(front_wall, (at(6.2) - 0.2, -0.05, 2.6), (at(6.2) + 0.2, 0, 2.82), BLACK, underside=True)
    panel(Model(glow.faces, front_wall.frame), rectangle(0.36, 0.18, at(6.2), 2.62), srgb("3ecf7a"), 0.055)
    # A painting of two owls and an old iron grille.
    panel(front_wall, rectangle(1.3, 0.95, at(11.3), 1.95), DARK_WOOD, 0.06)
    panel(front_wall, rectangle(1.2, 0.85, at(11.3), 2.0), srgb("3f4a3c"), 0.07)
    for u, spread, z in ((at(11.3) - 0.25, 0.34, 2.42), (at(11.3) + 0.35, 0.09, 2.3)):
        panel(front_wall, [(u - spread, z + 0.14), (u, z - 0.12), (u + spread, z + 0.14), (u, z + 0.06)], srgb("d9d2bd"), 0.075)
        panel(front_wall, [(u + 0.06 * cos(a * pi / 4), z + 0.08 + 0.06 * sin(a * pi / 4)) for a in range(8)], srgb("e8e2cf"), 0.08)
    grille = front_wall.at(at(13.4), -0.09, 1.0)
    for i in range(4):
        for k in range(3):
            line = circle_line(0.15, -0.48 + i * 0.32, 0.2 + k * 0.32, 10)
            for a, b in zip(line, line[1:]):
                beam(grille, (a[0], 0, a[1]), (b[0], 0, b[1]), 0.022, IRON, sides=3, caps=False)
    for z in (0.02, 1.02):
        beam(grille, (-0.66, 0, z), (0.66, 0, z), 0.035, IRON)
    # The owl over the doorway, on its shelf, in the light of the ceiling.
    u, v = DIVIDER[1], (DOORWAY[0] + DOORWAY[1]) / 2
    over = room.at(u, v, 0, 90)
    box(over, (-0.55, -0.3, 2.62), (0.55, 0, 2.67), DARK_WOOD, underside=True)
    owl(over.at(0, -0.15, 2.67), srgb("26262b"))
    lights.tube([(u + 0.7, v - 0.9, 3.3), (u + 0.7, v + 0.9, 3.3)], CYAN, 1.9, 0.8)
    beam(glow, (u + 0.7, v - 0.9, 3.36), (u + 0.7, v + 0.9, 3.36), 0.04, CYAN_TUBE)
    # A round sign over the barman's doorway, and two frames beside it.
    badge = over.at(HATCH[0] - v + 0.42, 0)
    panel(badge, circle(0.26, 20, 0, 2.48), BLACK, 0.05)
    panel(badge, circle(0.21, 20, 0, 2.48), srgb("27355f"), 0.055)
    for shift, tone in ((-1.0, "6d7fa8"), (0.8, "a86d8f")):
        panel(badge, rectangle(0.36, 0.48, shift, 1.6), WHITE, 0.06)
        panel(badge, rectangle(0.28, 0.4, shift, 1.64), srgb(tone), 0.065)


def walkable():
    left, right, lintel = DOOR
    (near, far), (low, high) = DIVIDER, (INSIDE[0][1], INSIDE[2][1])
    for start, end in ((INSIDE[0][0], near), (far, INSIDE[1][0])):
        VENUE.room([(start, low), (end, low), (end, high), (start, high)], FLOOR, CEILING, [0.72, 0.62, 0.95])
    VENUE.room([(near, DOORWAY[0]), (far, DOORWAY[0]), (far, DOORWAY[1]), (near, DOORWAY[1])], FLOOR, DOORWAY[2], [0.72, 0.62, 0.95])
    VENUE.floor(*((*p, FLOOR) for p in INSIDE))
    VENUE.floor((left, -0.7, 0.02), (right, -0.7, 0.02), (right, 0.35, FLOOR), (left, 0.35, FLOOR))
    middle = 0.17
    VENUE.partition((0, middle), (left, middle), FOOT, REAR_TOP)
    VENUE.partition((right, middle), (FRONT_BLOCK[1][0], middle), FOOT, REAR_TOP)
    VENUE.partition((left, middle), (right, middle), lintel, REAR_TOP)
    for a, b in ((FRONT_BLOCK[1], REAR_BLOCK[2]), (REAR_BLOCK[2], REAR_BLOCK[3]), (REAR_BLOCK[3], FRONT_BLOCK[0])):
        VENUE.partition(a, b, FOOT, REAR_TOP)
    for a, b in ((INSIDE[1], INSIDE[2]), (INSIDE[2], INSIDE[3]), (INSIDE[3], INSIDE[0])):
        VENUE.partition(a, b, FOOT, CEILING)
    for start, end in ((low, DOORWAY[0]), (DOORWAY[1], high)):
        VENUE.obstacle([(near, start), (far, start), (far, end), (near, end)], FLOOR, CEILING)
    for half in HALVES:
        points = half(0.05)
        for a, b in zip(points, points[1:]):
            VENUE.partition(a, b, FLOOR, 1.17)
    for end in (near_half()[0], far_half()[-1]):
        VENUE.partition(end, (end[0], high), FLOOR, 1.17)
    VENUE.obstacle(box_plan(*FOOTBALL, 1.5, 0.85), FLOOR, 0.95)
    VENUE.obstacle(box_plan(*POOL, POOL_LENGTH, POOL_WIDTH), FLOOR, 0.9)
    for u, v in ((7.5, 0.65), (8.9, 0.95)):
        VENUE.obstacle(box_plan(u, v, 0.6, 0.6), FLOOR, 1.8)
    for u, v in TABLES:
        VENUE.obstacle(box_plan(u, v, 0.6, 0.6), FLOOR, 0.78)
    people()


def people():
    for half, share in ((near_half, 0.6), (far_half, 0.45)):
        VENUE.patron(*place_on(half, share, -1.1)[0], FLOOR, place_on(half, share, 1)[0])
    for half, share in ((near_half, 0.55), (near_half, 0.8), (far_half, 0.3), (far_half, 0.62), (far_half, 0.85)):
        VENUE.patron(*place_on(half, share, 0.95)[0], FLOOR, place_on(half, share + 0.02)[0])
    (u, v), (x, y) = FOOTBALL, POOL
    for spot, towards in (
        ((u - 0.4, v + 0.8), (u - 0.4, v)), ((u + 0.5, v - 0.8), (u + 0.5, v)), ((x - 1.75, y + 0.1), POOL), ((x + 0.9, y - 1.15), POOL),
        ((12.1, 2.1), TABLES[0]), ((10.6, 2.3), TABLES[0]), ((13.6, 4.4), TABLES[1]), ((14.2, 3.3), TABLES[1]),
    ):
        VENUE.patron(*spot, FLOOR, towards)
