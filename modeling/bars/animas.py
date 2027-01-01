"""Ánimas, Enfesta de San Telmo 6: a rock bar on the ground floor of a stone house, with a wooden terrace.

The front with its carved sign, the chequered floor, the white counter, the shelves that follow the slope of the stairs
and the board of guitar picks follow the bar's own photos. How the room is laid out is a guess.
"""
from math import cos, pi, sin

from bars.bar import Bar, box_plan
from bars.club_furniture import high_stool, loudspeaker, photos
from bars.furniture import BLACK, DARK_WOOD, STEEL, bentwood_chair, bottles, round_table
from bars.lamplight import Lights
from bars.room import beside, flat_ceiling, plain_wall, plan_box, tiled_floor, wall_frames
from bars.stone_wall import stone_wall
from bars.strokes import flat_letters, written
from shapes.facades import window
from shapes.limbs import pipe
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import IRON, WHITE, srgb
from shapes.solids import beam, box, lathe
from shapes.stonework import ashlar
from shapes.walls import panel

WIDTH = 7.26
INSIDE = [(0.35, 0.5), (6.7, 0.5), (4.5, 10.3), (-1.2, 10.1)]
FOOT, FLOOR, CEILING, TOP = -1.5, 0.1, 2.95, 3.66
DOOR = (2.6, 4.1, 2.5)
WINDOWS = (0.9, 6.05)
COUNTER = (0.2, 4.1, 2.5, 3.1)
SLOPE = (2.1, 5.3, 2.95, 0.75)

STONE = srgb("b3a68f")
JOINTS = srgb("8b7f6b")
GREEN_PAINT = srgb("22352f")
OAK = srgb("b07a3c")
TEAK = srgb("9a6336")
CREAM, YELLOW = srgb("ecdcb0"), srgb("d9a84e")
OXBLOOD = srgb("5a231c")
WARM, AMBER, RED = (1.0, 0.68, 0.36), (1.0, 0.5, 0.16), (1.0, 0.14, 0.06)

BAR = Bar("Ánimas", [], (-97.82, -399.21), (-90.57, -398.76), door=(DOOR[0] + DOOR[1]) / 2)
BACK = beside(INSIDE[3], INSIDE[2])


def build():
    frame = BAR.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    front(outside)
    terrace(outside)
    lights = Lights(room, (0.1, 0.075, 0.055))
    inside(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "inside": painted}


def front(model):
    left, right, lintel = DOOR
    for a, b, low, high in ((0, left, FOOT, TOP), (right, WIDTH, FOOT, TOP), (left, right, lintel, TOP), (left, right, FOOT, FLOOR)):
        panel(model, [(a, low), (b, low), (b, high), (a, high)], STONE, 0.03)
    wall = model.at(0, -0.03)
    for a, b, low, high in ((0, left, -0.4, TOP - 0.5), (right, WIDTH, -0.4, TOP - 0.5), (left, right, lintel + 0.3, TOP - 0.5)):
        ashlar(wall, a, b, low, high, JOINTS, 0.4, 0.95)
    box(model, (-0.05, -0.13, TOP - 0.42), (WIDTH + 0.05, 0, TOP - 0.2), srgb("bdb19b"), underside=True)
    for u in WINDOWS:
        window(wall, 0.98, 1.4, u, 1.1, panes=(4, 4), stone=STONE, frame=GREEN_PAINT, border=0.06, reach=0.02)
    for u, facing in ((left, 1), (right, -1)):
        jamb = [(u, -0.03, FLOOR), (u, 0.5, FLOOR), (u, 0.5, lintel), (u, -0.03, lintel)]
        model.face(jamb if facing > 0 else jamb[::-1], STONE)
        leaf = (u, u + 0.05) if facing > 0 else (u - 0.05, u)
        box(model, (leaf[0], 0.03, FLOOR), (leaf[1], 0.5, lintel), GREEN_PAINT)
    model.face([(left, -0.03, lintel), (left, 0.5, lintel), (right, 0.5, lintel), (right, -0.03, lintel)], STONE)
    model.face([(left, -0.2, FLOOR), (right, -0.2, FLOOR), (right, 0.5, FLOOR), (left, 0.5, FLOOR)], STONE)
    model.face([(left, -0.2, FOOT), (right, -0.2, FOOT), (right, -0.2, FLOOR), (left, -0.2, FLOOR)], STONE)
    sign(model, 4.75, 1.86)
    for u in (0.95, 4.2, 6.9):
        lantern(model.at(u, -0.03, 2.72))
    box(model, (4.35, -0.16, 2.5), (4.58, -0.06, 2.64), BLACK, underside=True)


def sign(model, u, v):
    """A plank with the name cut into it."""
    box(model, (u - 0.5, -0.09, v), (u + 0.5, 0, v + 0.34), OAK, underside=True)
    letters, width = written("Ánimas")
    unit = 0.11
    flat_letters(model, letters, u - width * unit / 2, v + 0.075, unit, srgb("2c1a0d"), 0.095, 0.24)


def lantern(model):
    pipe(model, [(0, 0, 0.16), (0, -0.14, 0.24), (0, -0.28, 0.12)], 0.016, IRON, sides=5)
    lamp = model.at(0, -0.28, -0.24)
    lathe(lamp, [(0.05, 0), (0.1, 0.24)], 6, srgb("f2e3b6"))
    lathe(lamp, [(0.13, 0.24), (0.05, 0.33), (0.02, 0.36), (0, 0.38)], 6, IRON)
    for i in range(6):
        a = i * pi / 3
        beam(lamp, (0.052 * cos(a), 0.052 * sin(a), 0), (0.104 * cos(a), 0.104 * sin(a), 0.24), 0.014, IRON, sides=3, caps=False)
    lathe(lamp, [(0.02, -0.05), (0.055, 0), (0, 0)], 6, IRON)


def terrace(model):
    """Folding tables and chairs of slatted teak."""
    for u, v in TABLES:
        at = model.at(u, v, 0.0)
        for i in range(7):
            box(at, (-0.35, -0.35 + i * 0.1, 0.72), (0.35, -0.265 + i * 0.1, 0.745), TEAK, underside=True)
        for s in (-1, 1):
            beam(at, (s * 0.3, -0.3, 0.72), (s * 0.3, 0.3, 0), 0.04, TEAK, caps=False)
            beam(at, (s * 0.3, 0.3, 0.72), (s * 0.3, -0.3, 0), 0.04, TEAK, caps=False)
            folding_chair(model.at(u + s * 0.72, v, 0, 90 * s))
    u, v = TABLES[0]
    parasol = model.at(u - 0.1, v + 0.5)
    beam(parasol, (0, 0, 0), (0, 0, 2.55), 0.05, TEAK)
    box(parasol, (-0.25, -0.25, 0), (0.25, 0.25, 0.07), IRON)
    corners = [(-1.25, -1.25), (1.25, -1.25), (1.25, 1.25), (-1.25, 1.25)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        parasol.face([(*a, 2.1), (*b, 2.1), (0, 0, 2.6)], srgb("f1efe8"))
        parasol.face([(*b, 2.1), (*a, 2.1), (0, 0, 2.58)], srgb("d9d5ca"))


def folding_chair(model):
    """Faces -y, towards its table."""
    for i in range(5):
        box(model, (-0.2, -0.2 + i * 0.08, 0.43), (0.2, -0.14 + i * 0.08, 0.45), TEAK, underside=True)
    for i in range(6):
        beam(model, (-0.16 + i * 0.064, 0.22, 0.52), (-0.16 + i * 0.064, 0.29, 0.86), 0.03, TEAK, caps=False)
    for s in (-1, 1):
        beam(model, (s * 0.21, -0.2, 0), (s * 0.21, 0.3, 0.92), 0.035, TEAK, caps=False)
        beam(model, (s * 0.19, 0.22, 0), (s * 0.19, -0.2, 0.44), 0.035, TEAK, caps=False)
    for z, y in ((0.52, 0.22), (0.88, 0.29)):
        beam(model, (-0.21, y, z), (0.21, y, z), 0.04, TEAK)


TABLES = ((0.75, -1.1), (5.6, -1.1), (7.9, -1.2))


def inside(room, glow, lights):
    left, right, lintel = DOOR
    walls = wall_frames(room, INSIDE)
    (front_wall, front_length), (right_wall, right_length), (back, back_length), (left_wall, left_length) = walls
    at = lambda u: INSIDE[1][0] - u
    stone_wall(front_wall, front_length, FLOOR, CEILING, ((at(right), at(left), FLOOR, lintel),), 5)
    stone_wall(left_wall, left_length, FLOOR, CEILING, (), 9)
    plain_wall(right_wall, right_length, 1.2, CEILING, YELLOW)
    plain_wall(right_wall, right_length, FLOOR, 1.2, OXBLOOD)
    for i in range(int(right_length / 0.24)):
        panel(right_wall, rectangle(0.02, 1.08, 0.12 + i * 0.24, FLOOR), BLACK, 0.006)
    box(right_wall, (0, -0.05, 1.2), (right_length, 0, 1.27), DARK_WOOD, underside=True)
    tiled_floor(room, INSIDE, FLOOR, 0.46, (srgb("2c2624"), srgb("9a5f3f")))
    flat_ceiling(room, INSIDE, CEILING, srgb("e7d3a6"))
    for i in range(6):
        v = 1.4 + i * 1.6
        beam(room, (INSIDE[0][0] - v * 0.16, v, CEILING - 0.07), (INSIDE[1][0] - (v - 0.5) * 0.224, v, CEILING - 0.07), 0.17, DARK_WOOD)
    for u in WINDOWS:
        panes(room, glow, front_wall, at(u))
        lights.bulb((u, 1.1, 1.8), WARM, 0.5, 0.7)
    back_bar(room, glow, lights, back, back_length)
    counter(room, glow, lights, back)
    photos(right_wall, 5.2, 7.6, 1.4, 2.35, 0.012, 3)
    photos(left_wall, 5.6, 6.9, 1.2, 2.3, 0.06, 8)
    for s, color in ((1.2, "1f1f22"), (2.2, "8f1d1a"), (3.2, "20262f")):
        poster(right_wall, s + 0.5, 1.45, srgb(color))
    for u, v in SEATS:
        round_table(room.at(u, v, FLOOR), 0.74, 0.36)
        for turn in (20, 150, 265):
            bentwood_chair(room.at(u + 0.62 * sin(turn * pi / 180), v - 0.62 * cos(turn * pi / 180), FLOOR, turn + 180))
        lights.bulb((u, v, 2.1), AMBER, 1.35, 0.85)
        pipe(room, [(u, v, 2.28), (u, v, CEILING)], 0.008, BLACK, sides=3)
        lathe(room.at(u, v, 2.05), [(0.17, 0), (0.05, 0.2), (0, 0.22)], 12, srgb("7a1f18"))
        lathe(glow.at(u, v, 2.03), [(0, 0), (0.05, 0.03), (0.04, 0.09), (0, 0.11)], 8, srgb("ffdf9c"))
    loudspeaker(room.at(5.7, 1.05, 2.1, 200), 0.34, 0.55, 0.3)
    loudspeaker(room.at(-0.55, 8.6, 2.1, 290 - 180), 0.34, 0.55, 0.3)
    lights.tube([(0.6, 3.2, 2.7), (5.0, 3.2, 2.7)], WARM, 0.55, 1.5)


SEATS = ((1.15, 2.1), (5.25, 2.1), (0.75, 5.0), (4.55, 5.5))


def panes(room, glow, wall, u):
    """A window as it looks from inside, with the light of the street behind it."""
    lit = Model(glow.faces, wall.frame)
    box(wall, (u - 0.56, -0.08, 1.02), (u + 0.56, 0, 2.58), GREEN_PAINT, underside=True)
    for i in range(4):
        for k in range(4):
            panel(lit, rectangle(0.2, 0.31, u - 0.36 + i * 0.24, 1.12 + k * 0.35), srgb("d8b878"), 0.085)


def slope_at(s):
    """Height of the underside of the stairs over a point of the back wall."""
    start, end, high, low = SLOPE
    return min(high, max(low, high + (low - high) * (s - start) / (end - start)))


def back_bar(room, glow, lights, wall, length):
    """Dark shelves under the stairs that climb to the flats, and painted stripes above them."""
    start, end, high, low = SLOPE
    count = 22
    for i in range(count):
        a, b = length * i / count, length * (i + 1) / count
        panel(wall, [(a, FLOOR), (b, FLOOR), (b, CEILING), (a, CEILING)], (CREAM, YELLOW)[i % 2], 0)
    panel(wall, [(0, FLOOR), (end, FLOOR), (end, low), (start, high), (0, high)], srgb("2a1a14"), 0.02)
    beam(wall, (start - 0.05, -0.2, high), (end + 0.05, -0.2, low), 0.14, DARK_WOOD)
    box(wall, (0.1, -0.5, FLOOR), (end - 0.2, 0, 0.98 if low > 0.98 else 0.72), srgb("231712"))
    for z in (1.05, 1.45, 1.85, 2.25):
        reach = start + (end - start) * (high - z - 0.36) / (high - low)
        stop = min(end, reach) if z + 0.36 > low else end
        if stop < 0.6:
            continue
        box(wall, (0.1, -0.34, z), (stop, -0.02, z + 0.04), DARK_WOOD, underside=True)
        bottles(wall, 0.2, stop - 0.1, -0.2, z + 0.04, int(z * 20))
        lights.tube([(*BACK(0.3, 0.45), z + 0.25), (*BACK(stop - 0.2, 0.45), z + 0.25)], WARM, 0.55, 0.4)
    for s in (0.1, 1.15, 2.2, 3.2):
        box(wall, (s, -0.34, 0.98), (s + 0.05, -0.02, slope_at(s) - 0.05), DARK_WOOD)
    lit = Model(glow.faces, wall.frame)
    box(wall, (2.45, -0.5, 1.05), (2.95, -0.44, 1.42), BLACK, underside=True)
    panel(lit, rectangle(0.45, 0.31, 2.7, 1.08), srgb("dff0ff"), 0.505)
    chalkboard(wall, 3.55, 2.3)
    box(wall, (4.05, -0.22, 2.42), (length - 0.05, 0, 2.46), DARK_WOOD, underside=True)
    bottles(wall, 4.15, length - 0.15, -0.11, 2.46, 77)
    guitar_picks(wall, length)
    lights.bulb((*BACK(4.4, 1.0), 2.4), WARM, 1.1, 1.0)


def chalkboard(wall, u, v):
    box(wall, (u - 0.34, -0.05, v), (u + 0.34, 0, v + 0.52), OAK, underside=True)
    panel(wall, rectangle(0.62, 0.46, u, v + 0.03), srgb("1f2a26"), 0.055)
    for i in range(5):
        panel(wall, rectangle(0.46 - 0.05 * (i * 3 % 4), 0.018, u - 0.02, v + 0.1 + i * 0.075), (srgb("e88fa0"), WHITE, srgb("f0d070"))[i % 3], 0.06)


def guitar_picks(wall, length):
    """A green triangle under the shelf, covered with picks left by the bands that played in town."""
    left, right, top = 4.0, length - 0.08, 2.2
    foot = lambda s: top - 0.95 * (s - left) / (right - left)
    panel(wall, [(left, top), (right, foot(right)), (right, top)], srgb("5f9a62"), 0.03)
    colors = [srgb(code) for code in ("f2f0ea", "1e1e22", "c93a32", "e6b93c", "3a7fc0", "e07a2f", "7a3d8c")]
    i = 0
    for row in range(12):
        z = top - 0.05 - row * 0.075
        s = left + 0.08
        while s < right - 0.04:
            if z - 0.03 > foot(s):
                shape = [(s, z - 0.026), (s + 0.022, z + 0.006), (s + 0.014, z + 0.02), (s - 0.014, z + 0.02), (s - 0.022, z + 0.006)]
                panel(wall, shape, colors[(i * 5 + row) % 7], 0.036)
                i += 1
            s += 0.062


def poster(wall, u, v, color):
    panel(wall, rectangle(0.6, 0.85, u, v), BLACK, 0.012)
    panel(wall, rectangle(0.55, 0.8, u, v + 0.025), color, 0.016)
    skull = [(u + 0.13 * cos(a * pi / 6), v + 0.5 + 0.14 * sin(a * pi / 6)) for a in range(12)]
    panel(wall, skull, srgb("d9cfb6"), 0.02)
    panel(wall, rectangle(0.14, 0.12, u, v + 0.3), srgb("d9cfb6"), 0.02)
    for s in (-1, 1):
        panel(wall, [(u + s * 0.055 + 0.032 * cos(a * pi / 4), v + 0.49 + 0.036 * sin(a * pi / 4)) for a in range(8)], color, 0.024)
    for i in range(2):
        panel(wall, rectangle(0.42 - i * 0.12, 0.03, u, v + 0.16 - i * 0.06), srgb("c9b27a"), 0.02)


def counter(room, glow, lights, wall):
    """Dark boards under a white top, in front of the shelves."""
    left, right, near, far = COUNTER
    box(wall, (left, -far, FLOOR), (right, -near, 1.08), OXBLOOD)
    for i in range(int((right - left) / 0.2)):
        box(wall, (left + 0.05 + i * 0.2, -far - 0.012, FLOOR + 0.1), (left + 0.07 + i * 0.2, -far, 1.0), BLACK)
    box(wall, (left - 0.06, -far - 0.1, 1.08), (right + 0.06, -near + 0.04, 1.14), srgb("e9e6da"), underside=True)
    beam(wall, (left, -far - 0.14, FLOOR + 0.2), (right, -far - 0.14, FLOOR + 0.2), 0.045, srgb("b08d4c"), sides=8)
    tap = wall.at(left + 1.0, -near - 0.25, 1.14)
    pipe(tap, [(0, 0, 0), (0, 0, 0.36)], 0.035, STEEL, sides=8)
    for s in (-0.12, 0, 0.12):
        pipe(tap, [(0, 0, 0.34), (s, -0.05, 0.34), (s, -0.1, 0.26)], 0.014, STEEL, sides=5)
    for i, s in enumerate((0.6, 1.9, 2.7, 3.4)):
        glass = wall.at(left + s, -far + 0.14, 1.14)
        lathe(glass, [(0.03, 0), (0.036, 0.13)], 8, srgb("e2a23a" if i % 2 else "b5532c"))
        lathe(glass, [(0.036, 0.13), (0.037, 0.155), (0, 0.157)], 8, WHITE)
    for i in range(5):
        high_stool(wall.at(left + 0.4 + i * 0.78, -far - 0.42, FLOOR), OXBLOOD)
    for s in (left + 0.6, left + 2.0, left + 3.4):
        lights.bulb((*BACK(s, far - 0.1), 2.2), WARM, 1.35, 0.65)
        lathe(glow.at(*BACK(s, far - 0.1), 2.26), [(0, 0), (0.06, 0.04), (0.05, 0.12), (0, 0.15)], 8, srgb("ffe2a6"))
        pipe(room, [(*BACK(s, far - 0.1), 2.4), (*BACK(s, far - 0.1), CEILING)], 0.008, BLACK, sides=3)
    lights.bulb((3.9, 8.6, 1.9), RED, 0.9, 0.9)


def walkable():
    left, right, lintel = DOOR
    BAR.opening([(-0.1, -0.3), (WIDTH + 0.1, -0.3), (WIDTH + 0.1, 0.25), (-0.1, 0.25)])
    BAR.room(INSIDE, FLOOR, CEILING, [1.0, 0.72, 0.5])
    BAR.floor(*((*p, FLOOR) for p in INSIDE))
    BAR.floor((left, -0.7, 0.02), (right, -0.7, 0.02), (right, 0.5, FLOOR), (left, 0.5, FLOOR))
    middle = 0.25
    BAR.partition((0, middle), (left, middle), FOOT, TOP)
    BAR.partition((right, middle), (WIDTH, middle), FOOT, TOP)
    BAR.partition((left, middle), (right, middle), lintel, TOP)
    for a, b in ((INSIDE[1], INSIDE[2]), (INSIDE[2], INSIDE[3]), (INSIDE[3], INSIDE[0])):
        BAR.partition(a, b, FOOT, CEILING)
    BAR.obstacle(plan_box(BACK, *COUNTER), FLOOR, 1.14)
    BAR.partition(BACK(COUNTER[1], 0), BACK(COUNTER[1], COUNTER[2]), FLOOR, 1.14)
    for u, v in SEATS:
        BAR.obstacle(box_plan(u, v, 0.6, 0.6), FLOOR, 0.74)
    for u, v in TABLES:
        BAR.obstacle(box_plan(u, v, 1.5, 0.7), -0.3, 0.75)
    BAR.patron(*BACK(1.6, 1.3), FLOOR, BACK(1.8, 4))
    for s in (0.7, 1.5, 2.4, 3.3):
        BAR.patron(*BACK(s, COUNTER[3] + 0.5), FLOOR, BACK(s + 0.1, 2))
    for u, v, towards in ((2.0, 2.9, (1.2, 2.2)), (4.3, 2.9, (5.2, 2.2)), (1.6, 4.5, (0.8, 5)), (3.6, 4.9, (4.5, 5.5)), (2.5, 4.2, (1.6, 4.5)), (3.1, 3.4, (4.3, 2.9)), (3.9, 7.2, (3.4, 6.2)), (3.3, 6.3, (3.9, 7.2))):
        BAR.patron(u, v, FLOOR, towards)
    for u, v, towards in ((2.3, -1.6, (1.3, -1.6)), (4.5, -1.3, (4.3, -2.3)), (4.2, -2.3, (4.5, -1.3)), (6.8, -2.3, (6.5, -1.5)), (1.7, -2.5, (2.3, -1.6))):
        BAR.patron(u, v, 0.0, towards)
