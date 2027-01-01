"""Sala Zennet, on the ground floor of the Club Naval, Avenida do Uruguai.

The glass front with its six letters, the slate and pink walls and the portholes follow a photo of the street. The
press describes the inside: polished concrete, clean lines, a dance floor with its bar, booths, a premium bar and glass
towards the ría. How it is laid out is a guess.
"""
from math import cos, pi, sin

from venues.venue import Venue, box_plan
from venues.club_furniture import bench_sofa, decks, glowing_cube, high_stool, loudspeaker, mirror_ball, spotlight
from venues.furniture import BLACK, STEEL, bottles, round_table
from venues.lamplight import Lights
from venues.room import beside, flat_ceiling, flat_floor, plain_wall, plan_box, wall_frames
from shapes.lettering import lettering
from shapes.limbs import pipe
from shapes.model import Model
from shapes.outlines import circle, rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box
from shapes.stonework import ashlar
from shapes.walls import along, block, panel

WING = (10.96, 5.15)
CLUB = [(-4.57, 5.15), (18.43, 5.15), (18.39, 13.74), (20.04, 13.84), (20.03, 24.34), (-4.66, 24.08)]
FOOT, FLOOR, EAVES, RIDGE, TOP = -4.5, 0.12, 4.65, 7.2, 8.1
GLASS_START, BAY, BAYS = 1.62, 1.55, 6
DOOR = (1.78, 2.95, 2.25)
HALL = [(0.4, 5.4), (17.9, 5.4), (17.9, 16.5), (0.4, 16.5)]
GLAZED = [(1.75, 0.2), (10.8, 0.2), (10.8, 5.4), (1.75, 5.4)]
CEILING = 3.7

PINK_RENDER = srgb("d9bfa4")
TURQUOISE = srgb("5fb0bd")
PALE_BLUE = srgb("b9d6de")
GLASS, GLASS_LIGHT, SKY_GLASS = srgb("4f8782"), srgb("77aaa3"), srgb("9fbcc8")
TIMBER = srgb("5e3524")
SLATE, SLATE_JOINT = srgb("4b4a52"), srgb("33323a")
RUBBLE = srgb("8f7f6a")
SIGN = srgb("2b2020")
GOLD = srgb("dcb94c")
CEMENT, CEMENT_DARK = srgb("9b9a97"), srgb("6e6d6b")
SKY_SOFA = srgb("9dbccc")
OAK = srgb("8f7455")
WARM, AMBER, BLUE, VIOLET, MAGENTA = (1.0, 0.84, 0.62), (1.0, 0.62, 0.2), (0.18, 0.35, 1.0), (0.55, 0.25, 1.0), (1.0, 0.2, 0.6)

VENUE = Venue("Sala Zennet", ["8984101NG2988S"], (-376.46, -511.06), (-368.6, -518.7), door=(DOOR[0] + DOOR[1]) / 2)
RIGHT = beside(HALL[2], HALL[1])
BACK = beside(HALL[3], HALL[2])
LEFT = beside(HALL[0], HALL[3])

# Slab serif capitals, as polygons on a grid four units wide and six high.
SERIF = {
    "Z": [[(0, 5.45), (4, 5.45), (4, 6), (0, 6)], [(0, 0.55), (1.35, 0.55), (4, 5.45), (2.65, 5.45)], [(0, 0), (4, 0), (4, 0.55), (0, 0.55)], [(0, 4.5), (0.4, 4.5), (0.4, 5.45), (0, 5.45)], [(3.6, 0.55), (4, 0.55), (4, 1.5), (3.6, 1.5)]],
    "E": [[(0.55, 0.35), (1.65, 0.35), (1.65, 5.65), (0.55, 5.65)], [(0, 5.65), (4, 5.65), (4, 6), (0, 6)], [(0, 0), (4, 0), (4, 0.35), (0, 0.35)], [(1.65, 2.85), (2.9, 2.85), (2.9, 3.2), (1.65, 3.2)], [(2.7, 2.3), (3, 2.3), (3, 3.75), (2.7, 3.75)], [(3.65, 4.6), (4, 4.6), (4, 5.65), (3.65, 5.65)], [(3.65, 0.35), (4, 0.35), (4, 1.4), (3.65, 1.4)]],
    "N": [[(0.5, 0.3), (0.85, 0.3), (0.85, 5.7), (0.5, 5.7)], [(3.2, 0.3), (3.55, 0.3), (3.55, 5.7), (3.2, 5.7)], [(0.5, 5.7), (2.3, 0), (3.55, 0), (1.75, 5.7)], [(0, 5.7), (1.75, 5.7), (1.75, 6), (0, 6)], [(2.6, 5.7), (4, 5.7), (4, 6), (2.6, 6)], [(0, 0), (1.35, 0), (1.35, 0.3), (0, 0.3)]],
    "T": [[(1.45, 0.35), (2.55, 0.35), (2.55, 5.55), (1.45, 5.55)], [(0, 5.55), (4, 5.55), (4, 6), (0, 6)], [(0, 4.5), (0.35, 4.5), (0.35, 5.55), (0, 5.55)], [(3.65, 4.5), (4, 4.5), (4, 5.55), (3.65, 5.55)], [(0.85, 0), (3.15, 0), (3.15, 0.35), (0.85, 0.35)]],
    "S": [[(0.3, 5.5), (3.6, 5.5), (3.6, 6), (0.3, 6)], [(0.1, 3.1), (1.1, 3.1), (1.1, 5.8), (0.1, 5.8)], [(0.3, 2.75), (3.7, 2.75), (3.7, 3.35), (0.3, 3.35)], [(2.9, 0.2), (3.9, 0.2), (3.9, 3), (2.9, 3)], [(0.3, 0), (3.6, 0), (3.6, 0.5), (0.3, 0.5)], [(3.3, 4.4), (3.7, 4.4), (3.7, 6), (3.3, 6)], [(0.2, 0), (0.6, 0), (0.6, 1.6), (0.2, 1.6)]],
    "A": [[(0.35, 0.3), (0.75, 0.3), (2.1, 6), (1.7, 6)], [(2.45, 0.3), (3.65, 0.3), (2.3, 6), (1.5, 6)], [(0.9, 1.7), (2.6, 1.7), (2.6, 2.05), (0.9, 2.05)], [(0, 0), (1.3, 0), (1.3, 0.3), (0, 0.3)], [(2.1, 0), (4, 0), (4, 0.3), (2.1, 0.3)]],
    "L": [[(0.55, 0.35), (1.65, 0.35), (1.65, 5.7), (0.55, 5.7)], [(0, 5.7), (2.3, 5.7), (2.3, 6), (0, 6)], [(0, 0), (4, 0), (4, 0.35), (0, 0.35)], [(3.65, 0.35), (4, 0.35), (4, 1.7), (3.65, 1.7)]],
}


def serif(wall, letter, u, v, height, color, reach, mirrored=False):
    """A capital centred on `u` and standing on `v`."""
    unit = height / 6
    for shape in SERIF[letter]:
        points = [(4 - x, y) for x, y in reversed(shape)] if mirrored else shape
        panel(wall, [(u + (x - 2) * unit, v + y * unit) for x, y in points], color, reach)


def name(wall, u, v, height, reach, gold):
    """ZENNET, whose second N looks back at the first."""
    for i, letter in enumerate("ZENNET"):
        serif(wall, letter, u + (i - 2.5) * height * 0.82, v, height, gold if letter == "N" else WHITE, reach, mirrored=i == 3)


def build():
    frame = VENUE.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    club_house(outside)
    glass_front(outside)
    lights = Lights(room, (0.09, 0.09, 0.11))
    inside(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "inside": painted}


def club_house(model):
    """Pink walls, with portholes over the boats and slate beside the door."""
    for i, (a, b) in enumerate(zip(CLUB, [*CLUB[1:], CLUB[0]])):
        wall, length = along(model, a, b)
        if i == 0:
            street_side(wall, length)
            continue
        panel(wall, [(0, FOOT), (length, FOOT), (length, TOP), (0, TOP)], PINK_RENDER, 0)
        if i in (1, 3, 4, 5):
            for k in range(int(length / 1.55)):
                porthole(wall, 1.0 + k * 1.55, 5.9)
        if i == 4:
            river_side(wall, length)
    model.face([(*p, TOP) for p in CLUB], srgb("8f8d88"))
    for a, b in zip(CLUB, [*CLUB[1:], CLUB[0]]):
        wall, length = along(model, a, b)
        box(wall, (-0.1, -0.12, TOP - 0.15), (length + 0.1, 0.15, TOP + 0.3), srgb("e6d6c2"), underside=True)
    # The pillar between the slate and the glass.
    box(model, (0, 0, FOOT), (GLASS_START - 0.04, WING[1], TOP), PINK_RENDER)
    box(model, (0.55, -0.07, 3.75), (0.85, 0, 3.98), BLACK, underside=True)
    panel(model, rectangle(0.17, 0.36, 0.22, 1.9), srgb("f0cf2a"), 0.01)


def street_side(wall, length):
    """Starts at the far left, 4.57 m before the pillar."""
    pillar, glass_end = 4.57, 4.57 + WING[0]
    panel(wall, [(0, 3.1), (pillar, 3.1), (pillar, TOP), (0, TOP)], PINK_RENDER, 0)
    panel(wall, [(0, FOOT), (pillar, FOOT), (pillar, 3.1), (0, 3.1)], RUBBLE, 0)
    ashlar(wall, 0, pillar - 0.95, -0.3, 3.1, srgb("5f5344"), 0.13, 0.42)
    panel(wall, [(pillar - 0.95, -0.5), (pillar, -0.5), (pillar, TOP - 0.2), (pillar - 0.95, TOP - 0.2)], SLATE, 0.03)
    for i in range(40):
        panel(wall, rectangle(0.95, 0.018, pillar - 0.475, 0.0 + i * 0.195), SLATE_JOINT, 0.036)
    # The side door, which stays shut.
    block(wall, rectangle(1.5, 2.45, pillar - 1.9, 0.05), TURQUOISE, 0.06)
    for s in (-0.36, 0.36):
        panel(wall, rectangle(0.56, 2.2, pillar - 1.9 + s, 0.14), srgb("37525a"), 0.07)
    box(wall, (0, -1.3, 3.0), (pillar - 1.0, 0, 3.2), srgb("b98a6c"), underside=True)
    for i in range(4):
        beam(wall, (0.05 + i * 1.15, -1.27, 3.2), (0.05 + i * 1.15, -1.27, 4.2), 0.05, STEEL, caps=False)
    beam(wall, (0, -1.27, 4.2), (pillar - 1.0, -1.27, 4.2), 0.06, srgb("6b5a4c"))
    for i in range(2):
        block(wall, rectangle(1.2, 2.2, 1.0 + i * 1.5, 3.3), TURQUOISE, 0.05)
        panel(wall, rectangle(1.0, 2.0, 1.0 + i * 1.5, 3.4), srgb("44626a"), 0.06)
    # The gable behind the glass roof.
    panel(wall, [(pillar, EAVES), (glass_end, EAVES), (glass_end, TOP), (pillar, TOP)], PINK_RENDER, 0)
    block(wall, rectangle(7.2, 0.85, pillar + 6.2, RIDGE + 0.02), PALE_BLUE, 0.05)
    panel(wall, rectangle(7.0, 0.65, pillar + 6.2, RIDGE + 0.12), GLASS_LIGHT, 0.06)
    # The boats of the club, under the portholes.
    panel(wall, [(glass_end, 2.9), (length, 2.9), (length, TOP), (glass_end, TOP)], PINK_RENDER, 0)
    panel(wall, [(glass_end, FOOT), (length, FOOT), (length, 2.9), (glass_end, 2.9)], srgb("2d2c2b"), 0)
    for s in (glass_end + 0.1, glass_end + 2.5, glass_end + 4.9, length - 0.1):
        box(wall, (s - 0.08, -0.22, FOOT), (s + 0.08, 0, 2.95), TURQUOISE)
    box(wall, (glass_end, -0.24, 2.8), (length, 0, 3.0), TURQUOISE, underside=True)
    for i, code in enumerate(("d63a2e", "f0c52e", "f2f0ea", "2f6fb8", "d63a2e", "f2f0ea")):
        kayak(wall, glass_end + 2.5, 0.35 + i * 0.4, 4.3, srgb(code))
    for i in range(4):
        porthole(wall, glass_end + 1.2 + i * 1.6, 5.9)
    lettering(wall, "CLUB NAVAL", glass_end + 4.3, 3.75, 0.5, WHITE, 0.06)


def porthole(wall, u, v):
    block(wall, circle(0.4, 20, u, v), srgb("e9e4da"), 0.09)
    panel(wall, circle(0.31, 20, u, v), srgb("5d7f86"), 0.1)
    panel(wall, rectangle(0.6, 0.05, u, v - 0.02), srgb("e9e4da"), 0.105)


def kayak(wall, u, z, length, color):
    half = length / 2
    for (a, r), (b, s) in zip(((-half, 0.01), (-half * 0.55, 0.13), (0, 0.16), (half * 0.55, 0.13)), ((-half * 0.55, 0.13), (0, 0.16), (half * 0.55, 0.13), (half, 0.01))):
        beam(wall, (u + a, -0.14, z), (u + b, -0.14, z), r * 2, color, sides=6, end_thickness=s * 2, caps=False)


def river_side(wall, length):
    """A long window over the marina, with the name on boards beside it."""
    block(wall, rectangle(14.4, 3.1, 12.0, 0.1), TIMBER, 0.06)
    for i in range(9):
        panel(wall, rectangle(1.46, 2.9, 5.6 + i * 1.6, 0.2), GLASS if i % 2 else GLASS_LIGHT, 0.075)
    box(wall, (4.0, -2.6, -0.14), (length - 1, 0, 0.08), srgb("a5714e"), underside=True)
    box(wall, (4.0, -2.5, FOOT), (length - 1, 0, -0.14), srgb("a8a39a"))
    for i in range(12):
        beam(wall, (4.1 + i * 1.73, -2.52, 0.08), (4.1 + i * 1.73, -2.52, 1.08), 0.05, STEEL, caps=False)
    for z in (0.4, 0.72, 1.08):
        beam(wall, (4.1, -2.52, z), (length - 1.1, -2.52, z), 0.035, STEEL, caps=False)


def glass_front(model):
    """Six bays between timber posts, under a glass roof that climbs to the wall behind."""
    end, depth = GLASS_START + BAY * BAYS, WING[1]
    box(model, (GLASS_START, -0.16, FOOT), (end + 0.06, 0.05, FLOOR - 0.02), srgb("8b7f70"))
    rows = ((FLOOR, 2.32), (2.4, 3.02), (3.02, 4.0), (4.0, EAVES - 0.06))
    left, right, lintel = DOOR
    for i in range(BAYS):
        a, b = GLASS_START + BAY * i + 0.08, GLASS_START + BAY * (i + 1) - 0.06
        for low, high in rows[1:] if i == 0 else rows:
            panel(model, [(a, low), (b, low), (b, high), (a, high)], GLASS if (i + int(low)) % 3 else GLASS_LIGHT, 0)
        for z in (FLOOR, 2.36, EAVES - 0.06):
            if i or z > 1:
                box(model, (a, -0.04, z - 0.03), (b, 0.02, z + 0.04), PALE_BLUE, underside=True)
        for s in (a, b):
            box(model, (s - 0.03, -0.04, FLOOR if i else 2.32), (s + 0.03, 0.02, EAVES), PALE_BLUE)
        u = (a + b) / 2
        box(model, (u - 0.56, -0.3, 3.0), (u + 0.56, -0.1, 4.0), SIGN, underside=True)
        letter = "ZENNET"[i]
        serif(model, letter, u, 3.2, 0.62, GOLD if letter == "N" else WHITE, 0.31, mirrored=i == 3)
        roof = [(a - 0.02, 0, EAVES), (b + 0.02, 0, EAVES), (b + 0.02, depth, RIDGE), (a - 0.02, depth, RIDGE)]
        model.face(roof, SKY_GLASS if i % 2 else srgb("8fb0b4"))
    for z in (3.12, 3.92):
        box(model, (GLASS_START, -0.12, z), (end + 0.1, -0.05, z + 0.05), SIGN, underside=True)
    for i in range(BAYS + 1):
        u = GLASS_START + BAY * i
        box(model, (u - 0.06, -0.14, FOOT), (u + 0.06, 0.06, EAVES + 0.12), TIMBER)
        beam(model, (u, 0.0, EAVES + 0.05), (u, depth, RIDGE + 0.05), 0.15, PALE_BLUE)
    half = (EAVES + RIDGE) / 2
    beam(model, (GLASS_START, depth / 2, half + 0.03), (end, depth / 2, half + 0.03), 0.07, PALE_BLUE)
    side = model.at(end + 0.02, 0, 0, 90)
    panel(side, [(0, FOOT), (depth, FOOT), (depth, FLOOR), (0, FLOOR)], srgb("8b7f70"), 0)
    for k in range(3):
        a, b = depth * k / 3 + 0.05, depth * (k + 1) / 3 - 0.05
        slope = lambda s: EAVES + (RIDGE - EAVES) * s / depth
        panel(side, [(a, FLOOR), (b, FLOOR), (b, slope(b)), (a, slope(a))], GLASS if k % 2 else GLASS_LIGHT, 0)
        box(side, (b, -0.04, FLOOR), (b + 0.1, 0.02, slope(b)), TIMBER)
    # The door stands open against the first post.
    box(model, (left - 0.06, -0.03, FLOOR), (left, 0.05, lintel), TURQUOISE)
    box(model, (right, -0.03, FLOOR), (right + 0.08, 0.05, lintel + 0.07), TURQUOISE)
    box(model, (left - 0.06, -0.03, lintel), (right + 0.08, 0.05, lintel + 0.07), TURQUOISE, underside=True)
    box(model, (left - 0.02, 0.05, FLOOR), (left + 0.03, 1.1, lintel - 0.03), srgb("c9ced2"), underside=True)
    model.face([(left, -0.5, FLOOR), (right, -0.5, FLOOR), (right, 0.25, FLOOR), (left, 0.25, FLOOR)], srgb("8b7f70"))
    model.face([(left, -0.5, FOOT), (right, -0.5, FOOT), (right, -0.5, FLOOR), (left, -0.5, FLOOR)], srgb("8b7f70"))


def inside(room, glow, lights):
    hall, glazed = wall_frames(room, HALL), wall_frames(room, GLAZED)
    edge = HALL[1][0]
    gap = (edge - GLAZED[1][0], edge - GLAZED[0][0], FLOOR, CEILING)
    for i, (wall, length) in enumerate(hall):
        plain_wall(wall, length, FLOOR, CEILING, CEMENT if i != 2 else CEMENT_DARK, (gap,) if i == 0 else ())
        for k in range(1, int(length / 1.8) + 1):
            s = k * 1.8
            if i or not gap[0] - 0.1 < s < gap[1] + 0.1:
                panel(wall, rectangle(0.015, CEILING - FLOOR, s, FLOOR), CEMENT_DARK, 0.004)
    # The glass has no back, so the street can be seen from here.
    pillar, length = glazed[3]
    panel(pillar, [(0, FLOOR), (length, FLOOR), (length, RIDGE), (0, EAVES)], srgb("c9b49c"), 0)
    beam_front = [(GLAZED[0][0], 5.4, CEILING), (GLAZED[1][0], 5.4, CEILING), (GLAZED[1][0], 5.4, RIDGE), (GLAZED[0][0], 5.4, RIDGE)]
    room.face(beam_front, srgb("c9b49c"))
    flat_floor(room, GLAZED, FLOOR, CEMENT)
    flat_floor(room, HALL, FLOOR, srgb("8d8c8a"))
    flat_ceiling(room, HALL, CEILING, srgb("2d2e33"))
    ceiling(room, glow, lights)
    main_bar(room, glow, lights, hall[1][0])
    stage(room, glow, lights, hall[2][0])
    booths(room, glow, lights, hall[3][0])
    premium_bar(room, glow, lights, hall[2][0])
    for u, v in TABLES:
        round_table(room.at(u, v, FLOOR), 1.05, 0.34)
        for s in (-1, 1):
            high_stool(room.at(u + s * 0.6, v, FLOOR, 90 * s), SKY_SOFA)
        lights.bulb((u, v, 2.4), WARM, 0.9, 1.1)
    lights.tube([(2.6, 2.6, 3.4), (10, 2.6, 3.4)], (0.75, 0.85, 1.0), 1.0, 2.2)


TABLES = ((4.6, 1.7), (6.9, 1.7), (9.2, 1.7), (5.7, 3.6), (8.1, 3.6))
MAIN_BAR = (2.0, 9.6, 1.7, 2.3)
STAGE = (5.6, 11.8, 2.3, 0.32)
PREMIUM = (0.3, 3.9, 1.5, 2.0)


def ceiling(room, glow, lights):
    for v in (7.0, 12.4):
        beam(room, (0.5, v, CEILING - 0.3), (17.8, v, CEILING - 0.3), 0.42, srgb("7d8084"), sides=10)
        for i in range(12):
            beam(room, (1.2 + i * 1.45, v, CEILING - 0.3), (1.26 + i * 1.45, v, CEILING - 0.3), 0.46, srgb("5c5f63"), sides=10)
    for i, v in enumerate((8.3, 9.9, 11.3)):
        a, b = (5.2, v, CEILING - 0.05), (13.4, v, CEILING - 0.05)
        beam(glow, a, b, 0.05, srgb(("8f7bff", "ff6fc0", "6f9bff")[i]))
        lights.tube([(a[0], v, CEILING - 0.4), (b[0], v, CEILING - 0.4)], (VIOLET, MAGENTA, BLUE)[i], 1.35, 1.5)
    for i in range(10):
        u = 5.6 + (i * 2.9) % 7.4
        lights.bulb((u, 7.6 + (i * 1.7) % 5.8, FLOOR + 0.35), (BLUE, MAGENTA, VIOLET)[i % 3], 1.5, 0.4)
    mirror_ball(room.at(9.1, 9.9), CEILING, CEILING - 0.65, 0.32, (srgb("ff8fd0"), srgb("8fa0ff"), GOLD))
    for i, (u, v) in enumerate(((6.2, 9.1), (8.0, 10.6), (10.4, 9.1), (12.2, 10.6), (6.2, 12.0), (11.8, 12.0))):
        spotlight(room.at(u, v, CEILING), glow.at(u, v, CEILING), (srgb("ffe9c8"), srgb("c0a0ff"))[i % 2], i * 60)


def main_bar(room, glow, lights, wall):
    start, end, near, far = MAIN_BAR
    lit = Model(glow.faces, wall.frame)
    box(wall, (start, -far, FLOOR), (end, -near, 1.1), CEMENT_DARK)
    for i in range(1, 6):
        s = start + (end - start) * i / 6
        box(wall, (s - 0.01, -far - 0.006, FLOOR), (s + 0.01, -far, 1.1), BLACK)
    box(wall, (start - 0.06, -far - 0.12, 1.1), (end + 0.06, -near + 0.05, 1.17), srgb("23242a"), underside=True)
    beam(lit, (start, -far - 0.05, 1.07), (end, -far - 0.05, 1.07), 0.04, srgb("ffe2a8"))
    lights.tube([(*RIGHT(start, far + 0.3), 0.95), (*RIGHT(end, far + 0.3), 0.95)], AMBER, 0.95, 0.6)
    box(wall, (start, -0.5, FLOOR), (end, 0, 1.0), srgb("222328"))
    panel(lit, [(start, 1.05), (end, 1.05), (end, 2.85), (start, 2.85)], srgb("caa15a"), 0.012)
    for k, z in enumerate((1.3, 1.75, 2.2)):
        box(wall, (start, -0.32, z), (end, 0, z + 0.05), BLACK, underside=True)
        bottles(wall, start + 0.1, end - 0.1, -0.18, z + 0.05, 90 + k)
    for i in range(6):
        s = start + (end - start) * i / 5
        box(wall, (s - 0.03, -0.32, 1.0), (s + 0.03, 0, 2.85), BLACK)
    lights.tube([(*RIGHT(start, 0.6), 1.9), (*RIGHT(end, 0.6), 1.9)], AMBER, 1.5, 0.8)
    name(lit, (start + end) / 2, 2.98, 0.42, 0.03, GOLD)
    for i in range(4):
        s = start + 1.0 + i * 1.9
        pipe(room, [(*RIGHT(s, far), 2.35), (*RIGHT(s, far), CEILING)], 0.01, BLACK, sides=3)
        box(room.at(*RIGHT(s, far), 2.1), (-0.12, -0.12, 0), (0.12, 0.12, 0.26), BLACK)
        glow.at(*RIGHT(s, far), 2.095).face([(-0.1, -0.1, 0), (-0.1, 0.1, 0), (0.1, 0.1, 0), (0.1, -0.1, 0)], srgb("fff0cf"))
        lights.bulb((*RIGHT(s, far), 1.95), WARM, 1.2, 0.6)
    for i in range(7):
        high_stool(wall.at(start + 0.6 + i * 1.06, -far - 0.48, FLOOR), BLACK)


def stage(room, glow, lights, wall):
    """Where the DJ and the Sunday bands play, in front of boards with the name."""
    start, end, depth, height = STAGE
    lit = Model(glow.faces, wall.frame)
    box(wall, (start, -depth, FLOOR), (end, 0, FLOOR + height), srgb("2a2b30"))
    beam(lit, (start, -depth - 0.02, FLOOR + height - 0.05), (end, -depth - 0.02, FLOOR + height - 0.05), 0.045, srgb("9a86ff"))
    lights.tube([(*BACK(start, depth + 0.25), 0.4), (*BACK(end, depth + 0.25), 0.4)], VIOLET, 1.4, 0.6)
    count = round((end - start) / 0.17)
    for i in range(count):
        s = start + (end - start) * i / count
        tone = 0.8 + 0.09 * ((i * 5) % 4)
        box(wall, (s + 0.01, -0.06 - 0.012 * (i % 2), FLOOR + height), (s + 0.16, 0, CEILING), tuple(c * tone for c in OAK))
    middle = (start + end) / 2
    for i, letter in enumerate("SALA"):
        serif(lit, letter, middle + (i - 1.5) * 0.36, 2.98, 0.4, WHITE, 0.09)
    wave = [(middle - 1.3 + 2.6 * i / 24, -0.1, 2.8 + 0.045 * sin(i * pi / 4)) for i in range(25)]
    pipe(lit, wave, 0.016, WHITE, sides=4)
    name(lit, middle, 2.05, 0.58, 0.09, GOLD)
    lights.tube([(*BACK(middle - 1.5, 0.6), 2.6), (*BACK(middle + 1.5, 0.6), 2.6)], WARM, 1.3, 1.0)
    desk = wall.at(middle, -1.5, FLOOR + height)
    box(desk, (-0.95, -0.35, 0), (0.95, 0.35, 0.98), srgb("1b1c20"))
    panel(Model(glow.faces, desk.frame), rectangle(1.7, 0.05, 0, 0.5), srgb("ff6fc0"), 0.355)
    decks(desk.at(0, 0, 0.98), Model(glow.faces, desk.frame).at(0, 0, 0.98))
    for s in (start + 0.4, end - 0.4):
        loudspeaker(wall.at(s, -depth + 0.4, FLOOR + height), 0.55, 1.6, 0.5)


def booths(room, glow, lights, wall):
    """Three boxes of pale blue sofas between screens of oak slats."""
    for i in range(3):
        start = 0.5 + i * 2.35
        bench_sofa(wall.at(start, -0.05, FLOOR), 2.1, SKY_SOFA)
        glowing_cube(glow.at(*LEFT(start + 0.65, 1.35), FLOOR), srgb("ffcf7a"))
        glowing_cube(glow.at(*LEFT(start + 1.45, 1.35), FLOOR), srgb("ffcf7a"))
        lights.bulb((*LEFT(start + 1.05, 1.35), 0.75), AMBER, 1.7, 0.8)
        lights.bulb((*LEFT(start + 1.05, 0.9), 2.5), WARM, 0.7, 0.9)
        for k in range(9):
            box(wall, (start + 2.18, -0.1 - k * 0.2, FLOOR), (start + 2.24, -0.02 - k * 0.2, 1.95), OAK)
        box(wall, (start + 2.17, -1.72, 1.95), (start + 2.25, -0.02, 2.01), BLACK, underside=True)


def premium_bar(room, glow, lights, wall):
    """A small bar in the quiet corner, with a golden front."""
    start, end, near, far = PREMIUM
    lit = Model(glow.faces, wall.frame)
    for i in range(18):
        a, b = start + (end - start) * i / 18, start + (end - start) * (i + 1) / 18
        box(wall, (a + 0.01, -far - 0.02 * (i % 2), FLOOR), (b - 0.01, -near, 1.08), srgb("a98a3f"))
    box(wall, (start - 0.05, -far - 0.1, 1.08), (end + 0.05, -near + 0.04, 1.15), srgb("ece8e0"), underside=True)
    box(wall, (start, -0.45, FLOOR), (end, 0, 1.0), srgb("222328"))
    panel(lit, rectangle(end - start, 1.5, (start + end) / 2, 1.05), srgb("e8d3a0"), 0.012)
    for k, z in enumerate((1.25, 1.75, 2.25)):
        box(wall, (start, -0.3, z), (end, 0, z + 0.04), srgb("a98a3f"), underside=True)
        bottles(wall, start + 0.15, end - 0.15, -0.16, z + 0.04, 60 + k)
    lights.tube([(*BACK(start + 0.2, 0.6), 1.9), (*BACK(end - 0.2, 0.6), 1.9)], WARM, 1.5, 0.8)
    lights.tube([(*BACK(start + 0.2, far + 0.3), 2.4), (*BACK(end - 0.2, far + 0.3), 2.4)], AMBER, 1.0, 0.8)
    for i in range(3):
        high_stool(wall.at(start + 0.7 + i * 1.1, -far - 0.45, FLOOR), srgb("7a5f2a"))


def walkable():
    left, right, lintel = DOOR
    VENUE.clear([(-4, 24), (17, 24.3), (17, 28), (-4, 28)])
    VENUE.room(HALL, FLOOR, CEILING, [0.85, 0.75, 1.0])
    VENUE.room(GLAZED, FLOOR, EAVES, [0.9, 0.92, 1.0])
    for ring in (HALL, GLAZED):
        VENUE.floor(*((*p, FLOOR) for p in ring))
    VENUE.floor((left, -1.0, 0.0), (right, -1.0, 0.0), (right, 0.2, FLOOR), (left, 0.2, FLOOR))
    end = GLASS_START + BAY * BAYS
    VENUE.partition((0, 0), (left, 0), FOOT, TOP)
    VENUE.partition((right, 0), (end, 0), FOOT, EAVES)
    VENUE.partition((left, 0), (right, 0), lintel, EAVES)
    VENUE.partition((end, 0), (end, WING[1]), FOOT, RIDGE)
    VENUE.partition((0, 0), (0, WING[1]), FOOT, TOP)
    VENUE.partition((GLAZED[0][0], 0.0), GLAZED[3], FOOT, RIDGE)
    for a, b in zip(CLUB[1:], [*CLUB[2:], CLUB[0]]):
        VENUE.partition(a, b, FOOT, TOP)
    VENUE.partition(CLUB[0], (0, WING[1]), FOOT, TOP)
    VENUE.partition((WING[0], WING[1]), CLUB[1], FOOT, TOP)
    VENUE.partition(HALL[0], GLAZED[3], FLOOR, CEILING)
    VENUE.partition(GLAZED[2], HALL[1], FLOOR, CEILING)
    VENUE.partition(GLAZED[3], GLAZED[2], CEILING, RIDGE)
    for a, b in zip(HALL[1:], [*HALL[2:], HALL[0]]):
        VENUE.partition(a, b, FLOOR, CEILING)
    VENUE.obstacle(plan_box(RIGHT, *MAIN_BAR), FLOOR, 1.17)
    for s in MAIN_BAR[:2]:
        VENUE.partition(RIGHT(s, 0), RIGHT(s, MAIN_BAR[2]), FLOOR, 1.17)
    VENUE.obstacle(plan_box(BACK, *PREMIUM), FLOOR, 1.15)
    VENUE.partition(BACK(PREMIUM[1], 0), BACK(PREMIUM[1], PREMIUM[2]), FLOOR, 1.15)
    start, finish, depth, height = STAGE
    VENUE.floor(*((*p, FLOOR + height) for p in (BACK(start, 0), BACK(start, depth), BACK(finish, depth), BACK(finish, 0))))
    middle = (start + finish) / 2
    VENUE.obstacle(plan_box(BACK, middle - 0.95, middle + 0.95, 1.15, 1.85), FLOOR, FLOOR + height + 0.98)
    for s in (start + 0.4, finish - 0.4):
        VENUE.obstacle(plan_box(BACK, s - 0.28, s + 0.28, depth - 0.65, depth - 0.15), FLOOR, 2.0)
    for i in range(3):
        s = 0.5 + i * 2.35
        VENUE.partition(LEFT(s, 0.8), LEFT(s + 2.1, 0.8), FLOOR, 0.95)
        VENUE.partition(LEFT(s + 2.2, 0), LEFT(s + 2.2, 1.72), FLOOR, 1.95)
    for u, v in TABLES:
        VENUE.obstacle(box_plan(u, v, 0.55, 0.55), FLOOR, 1.05)
    VENUE.patron(*RIGHT(4.2, 1.1), FLOOR, RIGHT(4.2, 3))
    VENUE.patron(*RIGHT(7.4, 1.1), FLOOR, RIGHT(7.4, 3))
    VENUE.patron(*BACK(2.0, 0.95), FLOOR, BACK(2.0, 3))
    VENUE.patron(*BACK(middle, 0.75), FLOOR + height, BACK(middle, 3))
    for s in (2.9, 5.0, 6.1, 8.8):
        VENUE.patron(*RIGHT(s, 3.0), FLOOR, RIGHT(s, 1))
    dancers = ((7.0, 8.4, (7.9, 9.0)), (8.0, 9.1, (7.0, 8.4)), (9.4, 8.2, (8.0, 9.1)), (10.2, 9.6, (9.5, 10.6)), (9.3, 10.7, (10.2, 9.6)), (11.3, 10.9, (10.2, 9.6)), (7.2, 10.6, (8.2, 11.4)), (8.3, 11.5, (7.2, 10.6)), (11.9, 8.6, (10.8, 8.4)))
    for u, v, towards in (*dancers, (5.1, 2.5, (4.6, 1.7)), (8.5, 2.8, (9.1, 1.9)), (2.6, 7.3, (3.4, 7.9)), (3.4, 8.1, (2.6, 7.3))):
        VENUE.patron(u, v, FLOOR, towards)
    for u, v, towards in ((3.6, -1.4, (4.4, -1.9)), (4.4, -2.0, (3.6, -1.4)), (1.0, -1.6, (1.6, -2.4)), (1.5, -2.5, (1.0, -1.6))):
        VENUE.patron(u, v, 0.0, towards)
