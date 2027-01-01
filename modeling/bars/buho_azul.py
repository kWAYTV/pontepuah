"""El Búho Azul, on the block between Rúa Serra 16 and Avenida de Bos Aires 16: stone walls, a curved bar under
strips of blue and pink light, and its red and blue neon sign.

The front follows two photos of the street, with the owls painted over it, and the room follows the bar's own photos.
Where the front is along the building, and what the rest of the building looks like, is a guess.
"""
from math import atan2, cos, degrees, pi, sin

from bars.bar import Bar, box_plan
from bars.furniture import BLACK, DARK_WOOD, STEEL, bar_stool, bottles, owl, owl_goblet, round_table, table_football
from bars.lamplight import Lights
from bars.mural import Mural
from bars.stone_wall import STONE, stone_wall
from bars.strokes import AZUL, BUHO, circle_line, flat_letters, neon_letters, smooth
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
PILLAR = (7.1, 5.9, 0.75)
ARC, RADIUS, REACH = (11.3, 12.6), 6.0, 0.78

RENDER = srgb("8b8b89")
CONCRETE = srgb("a39e94")
NIGHT = srgb("0b1730")
SIGN = srgb("56636a")
BOARDS = srgb("8d8a86")
DARK_PAINT = srgb("1b1c22")
CYAN, PINK, WARM = (0.12, 0.95, 0.85), (1.0, 0.12, 0.62), (1.0, 0.6, 0.25)
RED, BLUE = (1.0, 0.07, 0.04), (0.05, 0.25, 1.0)
CYAN_TUBE, PINK_TUBE, RED_TUBE, BLUE_TUBE = srgb("7dfff0"), srgb("ff6fd2"), srgb("ff2a14"), srgb("2a6bff")

BAR = Bar("Búho Azul", ["9682003NG2998S"], (275.45, -310.48), (257.31, -311.92), door=(DOOR[0] + DOOR[1]) / 2)


def build():
    frame = BAR.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    mural = front(outside)
    blocks(outside)
    lights = Lights(room, (0.05, 0.055, 0.07))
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


def on_arc(radius, share):
    """A point of the curve of the bar, from its left end (0) to its right end (1)."""
    angle = -pi / 2 - REACH + 2 * REACH * share
    return ARC[0] + radius * cos(angle), ARC[1] + radius * sin(angle)


def curve(radius, parts=16):
    return [on_arc(radius, i / parts) for i in range(parts + 1)]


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
    u, v, size = PILLAR
    pillar_ring = box_plan(u, v, size, size)
    for i, (a, b) in enumerate(zip(pillar_ring, pillar_ring[1:] + pillar_ring[:1])):
        wall, length = along(room, a, b)
        stone_wall(wall, length, FLOOR, CEILING, (), 71 + i, STONE)
    counter(room, glow, lights)
    back_bar(room, glow, lights, *walls[1])
    sign(room, glow, lights, walls[0][0])
    details(room, glow, lights, walls)
    table_football(room.at(12.6, 2.2, FLOOR))
    for u, v in ((9.6, 1.5), (4.6, 7.6), (14.4, 4.4)):
        round_table(room.at(u, v, FLOOR), 0.78)
        bar_stool(room.at(u + 0.62, v + 0.2, FLOOR))
        bar_stool(room.at(u - 0.4, v + 0.55, FLOOR))
    owl_goblet(room.at(9.6, 1.45, FLOOR + 0.78))
    owl_goblet(room.at(*on_arc(5.8, 0.35), 1.17))
    lights.tube([(3.6, 1.0, 3.3), (3.6, 4.0, 3.3)], (0.1, 0.5, 0.35), 0.9, 1.4)
    lights.tube([(9, 0.8, 3.3), (15, 0.8, 3.3)], (0.12, 0.75, 0.4), 1.1, 1.3)
    lights.bulb((12.6, 2.2, 2.4), (0.9, 0.8, 0.5), 0.7, 0.9)
    lights.bulb((6.2, 0.9, 2.4), (0.2, 0.9, 0.5), 0.5, 0.8)


def floor(room):
    """Long grey boards."""
    (left, low), (right, high) = INSIDE[0], INSIDE[2]
    count = 40
    for i in range(count):
        a, b = low + (high - low) * i / count, low + (high - low) * (i + 1) / count
        tone = 0.5 + 0.09 * ((i * 7) % 5) / 4
        room.face([(left, a, FLOOR), (right, a, FLOOR), (right, b, FLOOR), (left, b, FLOOR)], tuple(c * tone for c in BOARDS))


def ribbon(room, radius, bottom, top, color, facing=-1):
    """An upright band along the curve. It faces the room, or the barman if `facing` is 1."""
    points = curve(radius)
    for a, b in zip(points, points[1:]):
        face = [(*a, bottom), (*b, bottom), (*b, top), (*a, top)]
        room.face(face if facing < 0 else face[::-1], color)


def shelf(room, inner, outer, z, color, up=True):
    near, far = curve(outer), curve(inner)
    for a, b, c, d in zip(near, near[1:], far[1:], far):
        face = [(*a, z), (*b, z), (*c, z), (*d, z)]
        room.face(face if up else face[::-1], color)


def tube(glow, lights, radius, z, color, light, strength, reach, out=0.03):
    points = [(*p, z) for p in curve(radius + out)]
    for a, b in zip(points, points[1:]):
        beam(glow, a, b, 0.035, color, caps=False)
    lights.tube([(*on_arc(radius + out + 0.05, i / 6), z - 0.03) for i in range(7)], light, strength, reach)


def counter(room, glow, lights):
    ribbon(room, RADIUS, FLOOR, 1.12, srgb("20242f"))
    ribbon(room, RADIUS - 0.55, FLOOR, 1.12, DARK_PAINT, 1)
    ribbon(room, RADIUS + 0.08, 1.12, 1.17, srgb("b9b6b2"))
    shelf(room, RADIUS - 0.6, RADIUS + 0.08, 1.17, srgb("8f8c8a"))
    shelf(room, RADIUS, RADIUS + 0.08, 1.12, srgb("8f8c8a"), up=False)
    for share in (0, 1):
        a, b = on_arc(RADIUS, share), on_arc(RADIUS - 0.55, share)
        ends = (b, a) if share == 0 else (a, b)
        room.face([(*ends[0], FLOOR), (*ends[1], FLOOR), (*ends[1], 1.17), (*ends[0], 1.17)], srgb("20242f"))
    for i in range(7):
        u, v = on_arc(RADIUS + 0.015, (i + 0.5) / 7)
        post = turned(room, u, v)
        box(post, (-0.07, -0.03, FLOOR), (0.07, 0.02, 1.12), srgb("9a9690"))
    tube(glow, lights, RADIUS, 1.08, CYAN_TUBE, CYAN, 1.0, 0.42)
    # The canopy over the bar.
    ribbon(room, RADIUS + 0.1, 2.3, 2.62, srgb("31343a"))
    ribbon(room, RADIUS - 0.5, 2.3, 2.62, DARK_PAINT, 1)
    shelf(room, RADIUS - 0.5, RADIUS + 0.1, 2.62, DARK_PAINT)
    shelf(room, RADIUS - 0.5, RADIUS + 0.1, 2.3, srgb("5a4a55"), up=False)
    tube(glow, lights, RADIUS + 0.1, 2.31, CYAN_TUBE, CYAN, 1.35, 0.6)
    tube(glow, lights, RADIUS - 0.5, 2.27, PINK_TUBE, PINK, 1.3, 0.75, out=-0.05)
    # Two owl eyes painted on the front.
    for shift in (-0.022, 0.022):
        eye = turned(room, *on_arc(RADIUS + 0.012, 0.42 + shift))
        for radius in (0.1, 0.07):
            line = circle_line(radius, 0, 0.62, 12)
            for a, b in zip(line, line[1:]):
                beam(eye, (a[0], 0, a[1]), (b[0], 0, b[1]), 0.014, srgb("8aa0d8"), sides=3, caps=False)
    for i in range(8):
        bar_stool(room.at(*on_arc(RADIUS + 0.6, 0.06 + i * 0.125), FLOOR))


def turned(room, u, v):
    """The frame of the bar's front at a point of the curve."""
    return room.at(u, v, 0, degrees(atan2(v - ARC[1], u - ARC[0])) + 90)


def back_bar(room, glow, lights, wall, length):
    """Shelves of bottles in pink light, between two stretches of bare stone."""
    first, last = 5.0, 11.6
    for start, end in ((first, 7.3), (9.1, last)):
        for z in (1.15, 1.55, 1.95):
            box(wall, (start, -0.32, z), (end, -0.05, z + 0.04), DARK_WOOD, underside=True)
            bottles(wall, start + 0.08, end - 0.08, -0.18, z + 0.04, int(start * 10 + z * 100))
    box(wall, (first, -0.6, FLOOR), (last, -0.05, 0.95), DARK_PAINT)
    box(wall, (7.6, -0.55, 0.95), (8.8, -0.1, 1.5), srgb("5a3f45"))
    box(wall, (7.7, -0.57, 1.05), (8.7, -0.55, 1.35), STEEL)
    for i in range(6):
        lathe(wall.at(7.75 + i * 0.18, -0.32, 1.5), [(0.035, 0), (0.045, 0.07), (0, 0.05)], 8, WHITE)
    for start, end in ((first, 7.3), (9.1, last)):
        strip = Model(glow.faces, wall.frame)
        beam(strip, (start, -0.08, 1.0), (end, -0.08, 1.0), 0.03, PINK_TUBE)
    v = INSIDE[2][1]
    lights.tube([(INSIDE[0][0] + first, v - 0.45, 1.05), (INSIDE[0][0] + last, v - 0.45, 1.05)], PINK, 1.6, 0.7)
    lights.tube([(INSIDE[0][0] + first, v - 0.7, 2.4), (INSIDE[0][0] + last, v - 0.7, 2.4)], PINK, 1.5, 0.8)
    for u in (6.4, 10.2):
        shade = wall.at(u, -0.2, 2.45)
        lathe(shade, [(0.17, -0.1), (0.05, 0.12), (0, 0.12)], 6, DARK_WOOD)
        bulb = Model(glow.faces, shade.frame)
        lathe(bulb, [(0.0, -0.13), (0.055, -0.08), (0.05, 0), (0, 0.02)], 8, srgb("ffe2a0"))
        lights.bulb((INSIDE[0][0] + u, v - 0.3, 2.35), WARM, 1.3, 0.45)
    perched = wall.at(9.6, -0.18, 2.2)
    owl(perched, srgb("2a2a30"))
    for u, height in ((4.3, 0.5), (12.1, 0.45)):
        panel(wall, rectangle(0.4, height, u, 1.7), WHITE, 0.07)
        panel(wall, rectangle(0.34, height - 0.06, u, 1.73), srgb("6d7fa8"), 0.075)


def sign(room, glow, lights, wall):
    """The neon, on a black panel under a wide air duct."""
    start, bottom, unit = 1.0, 1.75, 0.34
    panel(wall, rectangle(4.2, CEILING - FLOOR, 2.7, FLOOR), DARK_PAINT, 0.07)
    lit = Model(glow.faces, wall.frame)
    neon_letters(lit, BUHO, start, bottom + 0.42, unit, RED_TUBE, 0.12, 0.016)
    neon_letters(lit, AZUL, start + 1.35, bottom - 0.12, unit, BLUE_TUBE, 0.12, 0.016)
    u, v = INSIDE[0]
    lights.tube([(u + 0.35, v + start, bottom + 0.75), (u + 0.35, v + start + 1.5, bottom + 0.75)], RED, 2.4, 0.75)
    lights.tube([(u + 0.35, v + start + 1.4, bottom + 0.2), (u + 0.35, v + start + 2.9, bottom + 0.2)], BLUE, 2.6, 0.8)
    beam(room, (u + 0.45, v, 3.05), (u + 0.45, v + 6.5, 3.05), 0.42, STEEL, sides=12)
    for i in range(10):
        beam(room, (u + 0.45, v + 0.3 + i * 0.65, 3.05), (u + 0.45, v + 0.34 + i * 0.65, 3.05), 0.45, srgb("8d9092"), sides=12)


def details(room, glow, lights, walls):
    front_wall, length = walls[3]
    at = lambda u: INSIDE[1][0] - u
    # The way out.
    box(front_wall, (at(6.2) - 0.2, -0.05, 2.6), (at(6.2) + 0.2, 0, 2.82), BLACK, underside=True)
    panel(Model(glow.faces, front_wall.frame), rectangle(0.36, 0.18, at(6.2), 2.62), srgb("3ecf7a"), 0.055)
    # A painting of two owls and an old iron grille.
    panel(front_wall, rectangle(1.3, 0.95, at(8.7), 1.95), DARK_WOOD, 0.06)
    panel(front_wall, rectangle(1.2, 0.85, at(8.7), 2.0), srgb("3f4a3c"), 0.07)
    for u, spread, z in ((at(8.7) - 0.25, 0.34, 2.42), (at(8.7) + 0.35, 0.09, 2.3)):
        panel(front_wall, [(u - spread, z + 0.14), (u, z - 0.12), (u + spread, z + 0.14), (u, z + 0.06)], srgb("d9d2bd"), 0.075)
        panel(front_wall, [(u + 0.06 * cos(a * pi / 4), z + 0.08 + 0.06 * sin(a * pi / 4)) for a in range(8)], srgb("e8e2cf"), 0.08)
    grille = front_wall.at(at(10.6), -0.09, 1.0)
    for i in range(4):
        for k in range(3):
            line = circle_line(0.15, -0.48 + i * 0.32, 0.2 + k * 0.32, 10)
            for a, b in zip(line, line[1:]):
                beam(grille, (a[0], 0, a[1]), (b[0], 0, b[1]), 0.022, IRON, sides=3, caps=False)
    for z in (0.02, 1.02):
        beam(grille, (-0.66, 0, z), (0.66, 0, z), 0.035, IRON)
    # The owl over the pillar, on its shelf, in the light of the ceiling.
    u, v, size = PILLAR
    front = room.at(u, v - size / 2, 0)
    box(front, (-0.4, -0.3, 2.42), (0.4, 0, 2.47), DARK_WOOD, underside=True)
    owl(front.at(0, -0.15, 2.47), srgb("26262b"))
    lights.tube([(u - 0.9, v - 0.9, 3.3), (u + 0.9, v - 0.9, 3.3)], CYAN, 1.9, 0.8)
    beam(glow, (u - 0.9, v - 0.9, 3.36), (u + 0.9, v - 0.9, 3.36), 0.04, CYAN_TUBE)


def walkable():
    left, right, lintel = DOOR
    BAR.room(INSIDE, FLOOR, CEILING, [0.72, 0.62, 0.95])
    BAR.floor(*((*p, FLOOR) for p in INSIDE))
    BAR.floor((left, -0.7, 0.02), (right, -0.7, 0.02), (right, 0.35, FLOOR), (left, 0.35, FLOOR))
    middle = 0.17
    BAR.partition((0, middle), (left, middle), FOOT, REAR_TOP)
    BAR.partition((right, middle), (FRONT_BLOCK[1][0], middle), FOOT, REAR_TOP)
    BAR.partition((left, middle), (right, middle), lintel, REAR_TOP)
    for a, b in ((FRONT_BLOCK[1], REAR_BLOCK[2]), (REAR_BLOCK[2], REAR_BLOCK[3]), (REAR_BLOCK[3], FRONT_BLOCK[0])):
        BAR.partition(a, b, FOOT, REAR_TOP)
    for a, b in ((INSIDE[1], INSIDE[2]), (INSIDE[2], INSIDE[3]), (INSIDE[3], INSIDE[0])):
        BAR.partition(a, b, FOOT, CEILING)
    u, v, size = PILLAR
    BAR.obstacle(box_plan(u, v, size, size), FLOOR, CEILING)
    points = curve(RADIUS + 0.05, 8)
    for a, b in zip(points, points[1:]):
        BAR.partition(a, b, FLOOR, 1.17)
    for share, wall_u in ((0, None), (1, None)):
        end = on_arc(RADIUS, share)
        BAR.partition(end, (end[0], INSIDE[2][1]), FLOOR, 1.17)
    BAR.obstacle(box_plan(12.6, 2.2, 1.5, 0.85), FLOOR, 0.95)
    for u, v in ((9.6, 1.5), (4.6, 7.6), (14.4, 4.4)):
        BAR.obstacle(box_plan(u, v, 0.6, 0.6), FLOOR, 0.78)
    barman = on_arc(RADIUS - 1.1, 0.45)
    BAR.patron(*barman, FLOOR, on_arc(RADIUS + 1, 0.45))
    for share in (0.18, 0.36, 0.42, 0.7, 0.84):
        BAR.patron(*on_arc(RADIUS + 0.95, share), FLOOR, on_arc(RADIUS, share + 0.02))
    for u, v, towards in (
        (12.1, 3.05, (12.1, 2)), (13.1, 3.05, (13.1, 2)), (12.6, 1.35, (12.6, 3)), (8.9, 2.2, (9.6, 1.5)), (10.3, 2.2, (9.6, 1.5)),
        (4.4, 6.7, (4.6, 7.6)), (5.4, 7.2, (4.6, 7.6)), (14.0, 5.3, (14.4, 4.4)),
    ):
        BAR.patron(u, v, FLOOR, towards)
