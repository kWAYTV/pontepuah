"""Pazo da Cultura: the slate drum of the auditorium, the long congress hall beside it and the square between them, raised over the street."""
from random import Random

from landmarks import pazo_cultura_auditorium as auditorium
from landmarks import pazo_cultura_square as square
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import WHITE, srgb
from shapes.slates import SLATE, slate_wall
from shapes.solids import beam
from shapes.walls import along, panel
from sites.corridor import corridor
from sites.ground import Ground
from sites.site import Site

# Corners of the congress hall from the north, clockwise as seen from above: north, east, and the narrow end at the square.
HALL = [(529.75, -553.97), (550.36, -539.32), (538.65, -522.5), (523.29, -500.57), (511.69, -504.96)]
HALL_TOP, HALL_FOOT = 17.6, 3.6
GARDEN_WALL = [(594.5, -513), (596.5, -502), (594, -491), (588.5, -480)]
GARDEN_WALL_TOP = 7.3

SITE = Site(
    x=545,
    z=-500,
    references=["9895001NG2999N"],
    collision=[HALL, auditorium.footprint(), *square.solids(), *corridor(GARDEN_WALL, 0.25), *[[(x - 0.2, z - 0.2), (x + 0.2, z - 0.2), (x + 0.2, z + 0.2), (x - 0.2, z + 0.2)] for x, z in auditorium.column_feet()]],
)
GROUND = Ground("pazo-cultura", SITE)

RUST = srgb("6e3b2b")
GLASS = srgb("56676a")
DARK_GLASS = srgb("2c3839")
CURTAIN = srgb("c0c4b6")
PALE = srgb("aab0a4")
ROOF = srgb("8f958f")
square.walkways(SITE, GROUND)
auditorium.walkways(SITE, GROUND)


def build():
    model = Model()

    def wall(start, end):
        """The wall between two corners, with `start` on the left as seen from outside."""
        return along(model, SITE.local(*start), SITE.local(*end), -GROUND.foot)

    hall(model, wall)
    square.draw(model.at(0, 0, -GROUND.foot), wall, SITE)
    auditorium.draw(model.at(*SITE.local(*auditorium.MIDDLE), -GROUND.foot))
    garden_wall(model, wall)
    return {"pazo-cultura": model}


def hall(model, wall):
    north, east, step, south, west = HALL
    chance = Random(11)
    model.at(0, 0, -GROUND.foot).face([(*SITE.local(*corner), HALL_TOP) for corner in reversed(HALL)], ROOF)
    long_side(*wall(north, west), chance)
    end, length = wall(west, south)
    glass_width = 2.6
    slate_wall(end, glass_width, length, 9.8, HALL_TOP, (1.5, 2), chance)
    curtains(end, 0, glass_width, 10.9, HALL_TOP - 0.2, 1, 4, chance)
    slate_wall(end, 0, glass_width, 9.8, 10.9, (1.3, 1.1), chance)
    # Towards the drum: bare slate, a few slots, and a glazed corner over the street.
    side, length = wall(south, step)
    slate_wall(side, 0, length, 9.8, HALL_TOP, (1.5, 1.3), chance)
    for u, v in ((6, 14.6), (7.6, 14.6), (9.2, 14.6), (16, 15.2), (18, 15.2)):
        slot(side, u, v, 0.8, 0.8)
    panel(side, rectangle(1.8, 2.4, 11.5, 13.5), RUST, 0.05)
    panel(side, rectangle(1.6, 2.2, 11.5, 13.5), DARK_GLASS, 0.07)
    side, length = wall(step, east)
    slate_wall(side, 0, length, HALL_FOOT, HALL_TOP, (1.5, 1.4), chance)
    for u, v in ((3, 11), (6.5, 11), (10, 11), (13.5, 11), (17, 11), (5, 7), (12, 7)):
        slot(side, u, v, 0.9, 1.7)
    front, length = wall(east, north)
    slate_wall(front, 0, length, HALL_FOOT, HALL_TOP, (1.5, 1.4), chance)
    for u in range(3, 25, 4):
        slot(front, u, 11.6, 0.9, 1.7)
        slot(front, u + 1.5, 7.2, 0.9, 0.9)


def long_side(front, length, chance):
    """Slate at the street end, then two floors of curtains behind rusty bars over a row of small windows."""
    start, sill = 15, 11.9
    slate_wall(front, 0, start, HALL_FOOT, HALL_TOP, (1.5, 1.4), chance)
    slate_wall(front, start, length, HALL_FOOT, sill, (1.5, 1.4), chance)
    curtains(front, start, length, sill, HALL_TOP - 0.2, 12, 4, chance)
    for i in range(8):
        slot(front, 15.5 + i * 2.9, 7.6, 0.95, 0.95)


def curtains(wall, start, end, bottom, top, bays, rows, chance):
    wall.face([(start, 0, bottom), (end, 0, bottom), (end, 0, top + 0.2), (start, 0, top + 0.2)], RUST)
    width, height = (end - start) / bays, (top - bottom) / rows
    for bay in range(bays):
        tones = (GLASS, GLASS, DARK_GLASS) if bay < bays * 0.3 and bays > 1 else (CURTAIN, CURTAIN, PALE)
        for row in range(rows):
            for part, share in ((0, 0.72), (0.72, 0.28)):
                left, low = start + (bay + part) * width, bottom + row * height
                color = GLASS if part and row % 2 else chance.choice(tones)
                panel(wall, [(left + 0.07, low + 0.07), (left + share * width - 0.07, low + 0.07), (left + share * width - 0.07, low + height - 0.05), (left + 0.07, low + height - 0.05)], color, 0.02)
        panel(wall, rectangle(0.14, top - bottom, start + bay * width + 0.07, bottom), RUST, 0.14)
    panel(wall, [(start, top), (end, top), (end, top + 0.2), (start, top + 0.2)], RUST, 0.14)


def slot(wall, u, v, width, height):
    panel(wall, rectangle(width, height, u, v), RUST, 0.045)
    panel(wall, rectangle(width - 0.22, height - 0.16, u + 0.05, v + 0.04), DARK_GLASS, 0.065)


def garden_wall(model, wall):
    """The curved slate wall by the roundabout, with the three flags behind it."""
    chance = Random(13)
    for a, b in zip(GARDEN_WALL, GARDEN_WALL[1:]):
        for start, end in ((a, b), (b, a)):
            face, length = wall(start, end)
            slate_wall(face.at(0, -0.2), -0.06, length + 0.06, 3, GARDEN_WALL_TOP, (0.9, 0.5), chance)
        face.face([(0, -0.25, GARDEN_WALL_TOP), (length, -0.25, GARDEN_WALL_TOP), (length, 0.25, GARDEN_WALL_TOP), (0, 0.25, GARDEN_WALL_TOP)], SLATE[3])
    for start, end in ((GARDEN_WALL[1], GARDEN_WALL[0]), (GARDEN_WALL[-2], GARDEN_WALL[-1])):
        face, length = wall(start, end)
        turned = face.at(length, 0, 0, 90)
        square.plain(turned, -0.25, 0.25, 3, GARDEN_WALL_TOP, SLATE[2])
    for (x, z), stripes in (((592.3, -506), ("dfe6ea", "8fb4d6", "dfe6ea")), ((592.8, -502), ("a93328", "d9a92e", "a93328")), ((592.3, -498), ("2f4a8c", "dfe6ea", "2f4a8c"))):
        flag(model.at(*SITE.local(x, z), -GROUND.foot, 20), stripes)


def flag(at, stripes):
    beam(at, (0, 0, 3.5), (0, 0, 11.4), 0.1, WHITE)
    for i, code in enumerate(stripes):
        low = 9.6 + (2 - i) * 0.5
        for (x0, y0), (x1, y1) in (((0.05, 0), (1, 0.16)), ((1, 0.16), (2.2, -0.05))):
            drop0, drop1 = x0 * 0.12, x1 * 0.12
            cloth = [(x0, y0, low - drop0), (x1, y1, low - drop1), (x1, y1, low + 0.5 - drop1), (x0, y0, low + 0.5 - drop0)]
            at.face(cloth, srgb(code))
            at.face(cloth[::-1], srgb(code))
