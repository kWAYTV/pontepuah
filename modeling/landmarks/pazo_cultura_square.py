"""The raised square of the Pazo da Cultura: two flights of steps, the slate block with the main doors under an upper terrace, and the dark box of the exhibition hall."""
from random import Random

from shapes.lettering import lettering
from shapes.outlines import rectangle
from shapes.palette import GRANITE, GRANITE_LIGHT, IRON, WHITE, srgb
from shapes.slates import SLATE, slate_wall
from shapes.solids import beam, lathe
from shapes.walls import panel
from sites.corridor import corridor
from sites.walkway import Walkway, plan_of

LOW, PLAZA, UPPER, CAFE = 5.5, 10.35, 13.5, 9.9
RAIL_TOP, PARAPET = PLAZA + 1.05, 14.6
FOOT = 2.8

# The front under the square, from its corner at the steps to the glass end of the Recinto Feiral.
FRONT = [(507.25, -517.1), (488.86, -530.13)]
LOW_YARD = [(488.86, -530.13), (507.25, -517.1), (517.2, -519.7), (518.8, -524.5), (511.5, -531), (493.5, -536.2)]
STEPS_FOOT, STEPS_HEAD = [(507.25, -517.3), (517.1, -519.8)], [(506.4, -506.5), (511.8, -504.9)]
NORTH_SQUARE = [(488.86, -530.13), (507.25, -517.1), (506.4, -506.5), (476.5, -512.5)]
SQUARE = [(506.4, -506.5), (523.3, -500.7), (529.8, -498.5), (526.9, -457.6), (506.3, -451), (501.7, -454.4), (501.5, -478)]
SQUARE_WALL = [(501.7, -454.4), (506.3, -451), (526.9, -457.6)]
UPPER_FOOT, UPPER_HEAD = [(523.35, -500.7), (529.8, -498.5)], [(527.15, -506.1), (530.3, -505.5)]
TERRACE = [
    [(527.15, -506.1), (538.65, -522.5), (540.8, -516.1), (530.3, -505.5)],
    [(530.3, -505.5), (540.8, -516.1), (552, -478), (528.45, -478)],
    [(528.45, -478), (552, -478), (553.05, -475.85), (555.71, -467.46), (526.95, -459.7)],
]
# The edge of the upper terrace, from the head of its steps round by the river.
WEST, CORNER, RIVER_END, BACK, DRUM = (530.3, -505.5), (526.95, -459.7), (555.71, -467.46), (553.05, -475.85), (551, -480.5)
# Where the doors stand back: from, to and how deep.
YARD_DOORS, MAIN_DOORS = (7.5, 20.5, 1.4), (9, 24, 2.4)
GAP = [(540.8, -516.1), (538.65, -522.5)]
CAFE_RING = [(551, -480.5), (553.05, -475.85), (555.71, -467.46), (562.8, -468.4), (559.5, -476.7)]
BOX = [(504.8, -475.9), (502, -456.6), (518.2, -460.4), (520, -475.2)]
BOX_TOPS = (17.5, 17.4, 15, 16.4)

PAVING = srgb("a59c90")
SLABS = [srgb("aea69a"), srgb("9a9287"), srgb("b6aea3")]
RUST = srgb("6e3b2b")
SMOKED = [srgb("2b2725"), srgb("332c29"), srgb("26282a")]
DOOR_GLASS = srgb("36413f")
MAROON = srgb("4d2c31")
STEEL = srgb("b3b9bb")
STAINED_CONCRETE = srgb("a99a83")


def solids():
    return [
        BOX,
        CAFE_RING,
        *corridor([(FRONT[0][0] - 0.2, FRONT[0][1] + 0.15), (FRONT[1][0], FRONT[1][1] + 0.3)], 0.2),
        *corridor([(507, -517), (506.2, -507.5)], 0.2),
        *corridor([WEST, CORNER, RIVER_END, BACK, DRUM], 0.2),
        *corridor(GAP, 0.2),
        *corridor(SQUARE_WALL, 0.2),
    ]


def walkways(site, ground):
    walkway = Walkway(site, lambda x, z: (x, z), -ground.foot)

    def level(ring, height):
        walkway.floor(*[(x, z, height) for x, z in ring])

    level(LOW_YARD, LOW)
    level(NORTH_SQUARE, PLAZA)
    level(SQUARE, PLAZA)
    for ring in TERRACE:
        level(ring, UPPER)
    for line, start, end, depth, height in ((FRONT, *YARD_DOORS, LOW), ((WEST, CORNER), *MAIN_DOORS, PLAZA)):
        world = plan_of(*line)
        level([world(start, 0), world(end, 0), world(end, depth + 2.5), world(start, depth + 2.5)], height)
    for (a, b), (c, d), low, high in ((STEPS_FOOT, STEPS_HEAD, LOW, PLAZA), (UPPER_FOOT, UPPER_HEAD, PLAZA, UPPER)):
        walkway.floor((*a, low), (*b, low), (*d, high), (*c, high))


def draw(at, wall, site):
    def floor(ring, height, color):
        points = [(*site.local(x, z), height) for x, z in ring]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
        at.face(points if area > 0 else points[::-1], color)

    floor(LOW_YARD, LOW, PAVING)
    floor(NORTH_SQUARE, PLAZA, PAVING)
    floor(SQUARE, PLAZA, PAVING)
    for ring in TERRACE:
        floor(ring, UPPER, PAVING)
    floor(CAFE_RING, CAFE, srgb("c0aa8c"))
    slabs(floor)
    steps(at, site, STEPS_FOOT, STEPS_HEAD, LOW, PLAZA, 28)
    steps(at, site, UPPER_FOOT, UPPER_HEAD, PLAZA, UPPER, 18)
    front(*wall(*FRONT))
    chance = Random(17)
    parapet(wall, (506.4, -506.5), FRONT[0], LOW - 1, RAIL_TOP, PLAZA, chance)
    for a, b in zip(SQUARE_WALL, SQUARE_WALL[1:]):
        parapet(wall, a, b, FOOT, RAIL_TOP, PLAZA, chance)
    parapet(wall, SQUARE_WALL[-1], CORNER, FOOT, RAIL_TOP, PLAZA, chance)
    main_doors(*wall(WEST, CORNER), chance)
    river_side(*wall(CORNER, RIVER_END), chance)
    for a, b, foot in ((RIVER_END, BACK, CAFE), (BACK, DRUM, CAFE), (*GAP, FOOT)):
        parapet(wall, a, b, foot, PARAPET, UPPER, chance)
    cafe(at, wall, chance)
    exhibition_box(at, wall, site)
    handrails(at, site)


def plain(wall, start, end, bottom, top, color):
    wall.face([(start, 0, bottom), (end, 0, bottom), (end, 0, top), (start, 0, top)], color)


def slabs(floor):
    """Paler and darker stones among the paving."""
    chance = Random(19)
    for row in range(26):
        for column in range(6):
            if chance.random() < 0.55:
                x, z = 504.2 + column * 3.3 + row % 2 * 1.3, -499 + row * 0.9
                width = chance.choice((1.2, 2.2, 3))
                floor([(x, z), (x + width, z), (x + width, z + 0.9), (x, z + 0.9)], PLAZA + 0.012, chance.choice(SLABS))


def steps(at, site, foot, head, low, high, count):
    (a, b), (c, d) = ([site.local(*point) for point in line] for line in (foot, head))

    def point(side, i):
        start, end = (a, c) if side == 0 else (b, d)
        return tuple(start[k] + (end[k] - start[k]) * i / count for k in (0, 1))

    rise = (high - low) / count
    for i in range(count):
        z = low + i * rise
        near, far = (point(0, i), point(1, i)), (point(0, i + 1), point(1, i + 1))
        at.face([(*near[0], z), (*near[1], z), (*near[1], z + rise), (*near[0], z + rise)], GRANITE)
        at.face([(*near[0], z + rise), (*near[1], z + rise), (*far[1], z + rise), (*far[0], z + rise)], GRANITE_LIGHT)


def parapet(wall, start, end, foot, top, floor, chance):
    """A slate wall that ends above the floor behind it."""
    face, length = wall(start, end)
    slate_wall(face, 0, length, foot, top, (1.6, 1.3), chance)
    coping(face, 0, length, floor, top)


def coping(face, start, end, floor, top):
    face.face([(start, -0.06, top), (end, -0.06, top), (end, 0.35, top), (start, 0.35, top)], SLATE[3])
    face.face([(end, 0.35, floor), (start, 0.35, floor), (start, 0.35, top), (end, 0.35, top)], SLATE[2])


def glass_doors(wall, start, end, bottom, top, bay):
    plain(wall, start, end, bottom, top, DOOR_GLASS)
    count = round((end - start) / bay)
    for i in range(count + 1):
        panel(wall, rectangle(0.12, top - bottom, start + (end - start) * i / count, bottom), STEEL, 0.05)
    for v in (bottom, bottom + 2.1, top - 0.14):
        panel(wall, [(start, v), (end, v), (end, v + 0.12), (start, v + 0.12)], STEEL, 0.06)


def recess(wall, start, end, bottom, top, depth, color):
    """The sides and the ceiling of a hollow in the wall."""
    wall.face([(start, -0.03, bottom), (start, depth, bottom), (start, depth, top), (start, -0.03, top)], color)
    wall.face([(end, depth, bottom), (end, -0.03, bottom), (end, -0.03, top), (end, depth, top)], color)
    wall.face([(start, depth, top), (end, depth, top), (end, -0.03, top), (start, -0.03, top)], color)


def front(face, length):
    """The doors of the congress hall, on the low yard by the street."""
    chance = Random(23)
    (start, end, depth), top = YARD_DOORS, 8.7
    for a, b, low, high in ((0, start, FOOT, RAIL_TOP), (end, length, FOOT, RAIL_TOP), (start, end, top, RAIL_TOP)):
        slate_wall(face, a, b, low, high, (1.6, 1.2), chance)
    recess(face, start, end, LOW, top, depth, MAROON)
    glass_doors(face.at(0, depth), start, end, LOW, top, 1.3)
    face.face([(start, -0.03, LOW + 0.01), (end, -0.03, LOW + 0.01), (end, depth, LOW + 0.01), (start, depth, LOW + 0.01)], PAVING)
    lettering(face, "PONTEVEDRA", 14, 9.2, 0.55, WHITE, 0.06)
    coping(face, 0, length, PLAZA, RAIL_TOP)


def main_doors(face, length, chance):
    (start, end, depth), top = MAIN_DOORS, 13.1
    for a, b, low, high in ((0, start, PLAZA - 1, PARAPET), (end, length, PLAZA - 1, PARAPET), (start, end, top, PARAPET)):
        slate_wall(face, a, b, low, high, (1.9, 1), chance)
    recess(face, start, end, PLAZA, top, depth, MAROON)
    glass_doors(face.at(0, depth), start, end, PLAZA, top, 1.25)
    face.face([(start, -0.03, PLAZA + 0.01), (end, -0.03, PLAZA + 0.01), (end, depth, PLAZA + 0.01), (start, depth, PLAZA + 0.01)], PAVING)
    for u in (12.8, 20.2):
        lathe(face.at(u, 0.6, PLAZA), [(0.22, 0), (0.22, top - PLAZA)], 12, WHITE)
    panel(face, rectangle(1.5, 2.2, 33, PLAZA), RUST, 0.05)
    panel(face, rectangle(1.3, 2.1, 33, PLAZA), DOOR_GLASS, 0.07)
    coping(face, 0, length, UPPER, PARAPET)
    face.face([(0, 0.35, PLAZA - 1), (0, 0, PLAZA - 1), (0, 0, PARAPET), (0, 0.35, PARAPET)], SLATE[1])


def river_side(face, length, chance):
    """Slate with rusty windows, and a long balcony cut into the top."""
    start, end, low, top = 1.2, 23, 11, 13.1
    slate_wall(face, 0, length, 4.4, low, (1.7, 0.95), chance)
    for a, b in ((0, start), (end, length)):
        slate_wall(face, a, b, low, top, (1.2, 1), chance)
    slate_wall(face, 0, length, top, PARAPET, (1.7, 0.8), chance)
    plain(face.at(0, -0.06), 0, length, 2.4, 4.4, STAINED_CONCRETE)
    depth = 2
    recess(face, start, end, low, top, depth, MAROON)
    plain(face.at(0, depth), start, end, low, top, MAROON)
    face.face([(start, -0.03, low), (end, -0.03, low), (end, depth, low), (start, depth, low)], GRANITE)
    for i in range(6):
        panel(face, rectangle(0.12, top - low, start + (end - start) * i / 5, low), RUST, 0.06)
    panel(face, [(start, low), (end, low), (end, low + 0.95), (start, low + 0.95)], srgb("aebec3"), -0.05)
    for v in (low, top - 0.15):
        panel(face, [(start, v), (end, v), (end, v + 0.15), (start, v + 0.15)], RUST, 0.07)
    for u in (3.5, 8, 13.5, 17, 20.5, 26):
        panel(face, rectangle(1.05, 1.7, u, 8.4), RUST, 0.045)
        panel(face, rectangle(0.8, 1.6, u - 0.08, 8.43), srgb("7f9cb4"), 0.065)
    for u, width in ((4, 1.1), (9, 0.5), (14, 1.1), (18.5, 0.5)):
        panel(face, rectangle(width, 0.7, u, 6.1), RUST, 0.045)
        panel(face, rectangle(width - 0.16, 0.56, u, 6.16), DOOR_GLASS, 0.065)
    panel(face, rectangle(3, 2.3, 26.5, 4.4), srgb("a8824f"), 0.05)
    panel(face, rectangle(2.6, 2, 26.5, 4.4), DOOR_GLASS, 0.07)
    coping(face, 0, length, UPPER, PARAPET)


def cafe(at, wall, chance):
    for a, b in zip(CAFE_RING[2:], CAFE_RING[3:]):
        face, length = wall(a, b)
        slate_wall(face, 0, length, FOOT, CAFE, (1.5, 1.2), chance)
        for v in (0.35, 0.7, 1.05):
            beam(face, (0, 0.1, CAFE + v), (length, 0.1, CAFE + v), 0.05, STEEL, caps=False)
        for i in range(5):
            beam(face, (0.1 + (length - 0.2) * i / 4, 0.1, CAFE), (0.1 + (length - 0.2) * i / 4, 0.1, CAFE + 1.05), 0.06, STEEL)


def exhibition_box(at, wall, site):
    """A box of smoked glass in rusty bars, with a roof that leans towards the river."""
    chance = Random(29)
    corners = list(zip(BOX, BOX_TOPS))
    for i, (start, left_top) in enumerate(corners):
        end, right_top = corners[(i + 1) % 4]
        face, length = wall(start, end)
        foot = PLAZA - 2 if i > 1 else FOOT
        face.face([(0, 0, foot), (length, 0, foot), (length, 0, right_top), (0, 0, left_top)], RUST)
        bays, rows = round(length / 2.6), 4
        for bay in range(bays):
            for row in range(rows):
                u0, u1 = length * bay / bays + 0.05, length * (bay + 1) / bays - 0.05

                def height(u, k):
                    return PLAZA + (left_top + (right_top - left_top) * u / length - PLAZA) * k / rows

                face.face([(u0, -0.02, height(u0, row) + 0.05), (u1, -0.02, height(u1, row) + 0.05), (u1, -0.02, height(u1, row + 1) - 0.05), (u0, -0.02, height(u0, row + 1) - 0.05)], chance.choice(SMOKED))
        if i == 3:
            panel(face, rectangle(2.1, 2.4, length * 0.5, PLAZA), STEEL, 0.05)
            for side in (-0.5, 0.5):
                panel(face, rectangle(0.92, 2.26, length * 0.5 + side, PLAZA), DOOR_GLASS, 0.07)
            lettering(face, "ENTRADA", length * 0.5 - 2.6, PLAZA + 2.6, 0.32, WHITE, 0.05)
            lettering(face, "SALA DE", length * 0.5 + 2.4, PLAZA + 3, 0.3, WHITE, 0.05)
            lettering(face, "EXPOSICIONS", length * 0.5 + 2.9, PLAZA + 2.55, 0.3, WHITE, 0.05)
    at.face([(*site.local(*corner), top) for corner, top in corners], srgb("9b9a94"))


def handrails(at, site):
    """Two steel rails climb beside the congress hall."""
    (a, b), (c, d) = STEPS_FOOT, STEPS_HEAD
    for share in (0.5, 0.92):
        low = site.local(a[0] + (b[0] - a[0]) * share, a[1] + (b[1] - a[1]) * share)
        high = site.local(c[0] + (d[0] - c[0]) * share, c[1] + (d[1] - c[1]) * share)
        for v in (0.55, 1):
            beam(at, (*low, LOW + v), (*high, PLAZA + v), 0.07, STEEL)
        for i in range(8):
            x, y = (low[k] + (high[k] - low[k]) * i / 7 for k in (0, 1))
            z = LOW + (PLAZA - LOW) * i / 7
            beam(at, (x, y, z - 0.1), (x, y, z + 1), 0.08, IRON)
