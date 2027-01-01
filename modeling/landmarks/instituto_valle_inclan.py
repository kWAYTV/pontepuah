"""Instituto Valle-Inclán: a long carved front between taller corner blocks, and a round tower on the corner of the Alameda."""
from shapes.facades import coat_of_arms, glazing, ledge, sash_window, segmental_arch
from shapes.model import Model
from shapes.outlines import circle, edges, grow, rectangle
from shapes.palette import GRANITE_DARK, GRANITE_LIGHT, WHITE, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, around, block, opening, panel
from sites.ground import Ground
from sites.site import Site

NORTH, WEST = (-232.5, -30.4), (-282.6, 13.8)
SITE = Site(
    x=-250,
    z=14,
    references=["9178407NG2997N"],
    collision=[[(-282.6, 13.8), (-248.6, 51.9), (-247.9, 54), (-246, 55.8), (-244, 56.1), (-241.5, 55.5), (-220.2, 49.4), (-223.1, 37.3), (-238.4, 41.4), (-222, 7.4), (-228.9, -19.9), (-232.5, -30.4)]],
)
GROUND = Ground("instituto-valle-inclan", SITE)

# From the north corner: u along the main front, v into the building. Heights above the square.
LENGTH = 66.8
LEFT_END, RIGHT_END = 9.7, 57.2
MIDDLE = 33.45
CENTRE_HALF = 8.35
TOWER = (63.6, 54.6)
TOWER_RADIUS = 4.1
FOOT = -2.5
PLINTH, FIRST = 1.6, 6.7
WING, TALL, ALAMEDA = 13.2, 16.7, 16.2
STONE = srgb("aca18d")
JOINTS = srgb("857b69")
GLASS = srgb("7892a0")
FRAME = srgb("4a2c22")
DOOR = srgb("7b3322")
PLASTER = srgb("d8d3c6")


def build():
    model = Model()
    level = GROUND.at(-262, -8) + 0.05
    front, _ = along(model, SITE.local(*NORTH), SITE.local(*WEST), level)
    masses(front)
    main_front(front)
    alameda_front(front.at(LENGTH, 0, 0, 90))
    south_front(front)
    corner_tower(front)
    end_wall, length = along(front, (6.8, 13.5), (0, 0))
    storeys(end_wall, length, [length * (i + 0.5) / 4 for i in range(4)], TALL, "pairs")
    return {"instituto-valle-inclan": model}


def masses(front):
    volume(front, [(0, 0), (LEFT_END, 0), (LEFT_END, 13.5), (6.8, 13.5)], TALL, STONE, 0.3)
    volume(front, [(LEFT_END, 0.35), (RIGHT_END, 0.35), (RIGHT_END, 9.7), (LEFT_END, 9.7)], WING, STONE, 0.35, gables=(1, 3))
    volume(front, [(MIDDLE - CENTRE_HALF, 0), (MIDDLE + CENTRE_HALF, 0), (MIDDLE + CENTRE_HALF, 11), (MIDDLE - CENTRE_HALF, 11)], 16, STONE, 0.3)
    volume(front, [(RIGHT_END, 0), (LENGTH, 0), (LENGTH, 53), (59.5, 52.4), (53.6, 48), (53.6, 13.4), (RIGHT_END, 13.4)], ALAMEDA, STONE, 0)
    for left, near, far in ((RIGHT_END + 0.3, 0.3, 20), (53.9, 13.7, 49)):
        ring = [(left, near), (LENGTH - 0.4, near), (LENGTH - 0.4, far), (left, far)]
        pitched_roof(front, ring, ALAMEDA + 0.35, 0.32, overhang=0, row=2.6)
    south = [(62.8, 58.6), (43.9, 68.2), (40.5, 61.7), (55.8, 53.4)]
    volume(front, south, ALAMEDA, STONE, 0.3)
    for ring, eaves in (
        ([(19, 31.3), (53.6, 31.3), (53.6, 39.6), (19.9, 39.6)], 12.5),
        ([(6.8, 13.5), (25, 13.5), (25, 31.3), (16, 31.3)], 10),
        ([(28.8, 9.7), (41.8, 9.7), (41.8, 31.3), (28.8, 31.3)], 11.8),
    ):
        volume(front, ring, eaves, PLASTER, 0.35)
        for start, end in edges(ring):
            wall, length = along(front, start, end)
            count = max(1, round(length / 3.4))
            for i in range(count):
                for v in (2.2, 6.1):
                    court_window(wall, length * (i + 0.5) / count, v)


def court_window(wall, u, v):
    """Seen only between the wings."""
    panel(wall, rectangle(1.2, 2, u, v), FRAME, 0.03)
    panel(wall, rectangle(1.02, 1.82, u, v + 0.09), GLASS, 0.045)
    panel(wall, rectangle(0.08, 1.82, u, v + 0.09), FRAME, 0.06)


def volume(front, ring, eaves, color, pitch, gables=()):
    prism(front, ring, FOOT, 2.5, color, lid=False)
    prism(front, ring, 2.5, eaves, color)
    if pitch:
        pitched_roof(front, grow(ring, -0.3), eaves + 0.35, pitch, overhang=0, gables=gables, row=2.6)


def small_window(wall, width, height, u, v, rise=0, bars=(2, 2), border=0):
    outline = segmental_arch(width, height, rise, u, v, sides=3) if rise else rectangle(width, height, u, v)
    sash_window(wall, outline, bars, FRAME, GLASS, border=border)


def carved_window(wall, width, height, u, v, hood=True):
    """A segmental window under a wide carved lintel with a keystone."""
    small_window(wall, width, height, u, v, 0.22, (3, 2), 0.16)
    if hood:
        outer = segmental_arch(width + 1, 0.95, 0.24, u, v + height - 0.42, sides=3)
        inner = segmental_arch(width + 0.32, height + 0.16, 0.24, u, v, sides=3)
        crown = [(x, z) for x, z in outer if z > v + height - 0.4]
        crown_inner = [(x, z) for x, z in inner if z > v + height - 0.4]
        for (a, b), (c, d) in zip(zip(crown, crown[1:]), zip(crown_inner, crown_inner[1:])):
            wall.face([(x, -0.13, z) for x, z in (a, b, d, c)], GRANITE_LIGHT)
            wall.face([(a[0], -0.13, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], -0.13, b[1])], GRANITE_LIGHT)
        keystone(wall, u, v + height)
    left, right = u - width / 2 - 0.25, u + width / 2 + 0.25
    panel(wall, rectangle(width + 0.5, 0.14, u, v - 0.16), GRANITE_LIGHT, 0.14)
    wall.face([(left, 0, v - 0.16), (right, 0, v - 0.16), (right, -0.14, v - 0.16), (left, -0.14, v - 0.16)], GRANITE_LIGHT)
    wall.face([(left, -0.14, v - 0.02), (right, -0.14, v - 0.02), (right, 0, v - 0.02), (left, 0, v - 0.02)], GRANITE_LIGHT)


def keystone(wall, u, v):
    panel(wall, [(u - 0.14, v), (u + 0.14, v), (u + 0.24, v + 0.75), (u - 0.24, v + 0.75)], GRANITE_LIGHT, 0.24)
    wall.face([(u + 0.14, -0.24, v), (u + 0.14, 0, v), (u + 0.24, 0, v + 0.75), (u + 0.24, -0.24, v + 0.75)], GRANITE_LIGHT)
    wall.face([(u - 0.14, 0, v), (u - 0.14, -0.24, v), (u - 0.24, -0.24, v + 0.75), (u - 0.24, 0, v + 0.75)], GRANITE_LIGHT)


def banding(wall, length, axes, top):
    """Plinth, dentilled string course, cornice and the joints of the ground floor."""
    ledge(wall, 0, length, 0, PLINTH - 0.25, 0.22, STONE)
    ledge(wall, 0, length, PLINTH - 0.25, 0.25, 0.3)
    ledge(wall, 0, length, FIRST, 0.16, 0.16)
    ledge(wall, 0, length, FIRST + 0.42, 0.14, 0.12)
    for i in range(int(length / 1.1)):
        panel(wall, rectangle(0.5, 0.2, 0.55 + i * 1.1, FIRST + 0.19), GRANITE_LIGHT, 0.07)
    ledge(wall, 0, length, top - 0.62, 0.22, 0.2)
    ledge(wall, 0, length, top - 0.1, 0.4, 0.6)
    ledge(wall, 0, length, top + 0.3, 0.75, 0.12, STONE)
    ledge(wall, 0, length, top + 1.05, 0.16, 0.22)
    for z in (2.35, 3.1, 3.85, 4.6, 5.35):
        start = 0
        for u in [*axes, length + 1.1]:
            end = min(u - 1.1, length)
            if end - start > 0.2:
                panel(wall, rectangle(end - start, 0.06, (start + end) / 2, z), JOINTS, 0.02)
            start = u + 1.1


def storeys(wall, length, axes, top, attic):
    width = 1.7
    banding(wall, length, axes, top)
    for u in axes:
        carved_window(wall, width, 2.75, u, 2.95)
        carved_window(wall, width, 2.95, u, 8.2)
        if attic == "pairs":
            for x in (-0.42, 0.42):
                small_window(wall, 0.52, 1.6, u + x, 13.2, 0, (1, 2), 0.12)
        elif attic:
            small_window(wall, 1.45, 1.7, u, 13, 0.2, (2, 2), 0.16)
            block(wall, rectangle(1.9, 0.14, u, 12.8), GRANITE_LIGHT, 0.14)
    for before, after in zip(axes, axes[1:]):
        u = (before + after) / 2
        half = min(0.42, (after - before - width) / 2 - 0.35)
        if half > 0.2:
            block(wall, rectangle(half * 2, 2, u, 8.2), STONE, 0.1)
            ledge(wall, u - half - 0.08, u + half + 0.08, 10.2, 0.3, 0.2)
        if not attic:
            block(wall, [(u - 0.12, 11.6), (u + 0.12, 11.6), (u + 0.18, 12.6), (u - 0.18, 12.6)], GRANITE_LIGHT, 0.18)
            box(wall, (u - 0.3, -0.34, top + 0.3), (u + 0.3, 0.1, top + 1.45), GRANITE_LIGHT)


def crest(wall, u, v, half):
    """The carved piece over the middle of a corner block."""
    for side in (-1, 1):
        box(wall, (u + side * half - 0.42, -0.42, v), (u + side * half + 0.42, 0.25, v + 1.15), GRANITE_LIGHT)
    outline = [(u - half + 0.42, v), (u + half - 0.42, v), (u + half - 0.42, v + 0.45), (u + 0.5, v + 0.95), (u + 0.4, v + 1.5), (u - 0.4, v + 1.5), (u - 0.5, v + 0.95), (u - half + 0.42, v + 0.45)]
    block(wall, outline, STONE, 0.2)
    wall.face([(x, 0, z) for x, z in reversed(outline)], STONE)
    block(wall, [(u, v + 0.25), (u + 0.38, v + 0.6), (u + 0.38, v + 1.25), (u - 0.38, v + 1.25), (u - 0.38, v + 0.6)], GRANITE_LIGHT, 0.34)


def main_front(front):
    left_axes = [LEFT_END / 2 + (i - 1) * 2.9 for i in range(3)]
    storeys(front, LEFT_END, left_axes, TALL, "pairs")
    crest(front, LEFT_END / 2, TALL + 1.2, 1.9)
    right = front.at(RIGHT_END)
    width = LENGTH - RIGHT_END
    storeys(right, width, [width / 2 + (i - 1) * 2.9 for i in range(3)], TALL - 0.5, "pairs")
    crest(right, width / 2, TALL + 0.7, 1.9)
    for start, end in ((LEFT_END, MIDDLE - CENTRE_HALF), (MIDDLE + CENTRE_HALF, RIGHT_END)):
        wing = front.at(start, 0.35)
        length = end - start
        storeys(wing, length, [length / 2 + (i - 2) * 3.02 for i in range(5)], WING, "")
    centrepiece(front.at(MIDDLE, 0))


def centrepiece(wall):
    """Three doors under a tall arched window, between two rusticated towers and below the royal arms."""
    for side in (-1, 1):
        tower = wall.at(side * 6.65)
        half = 1.7
        box(tower, (-half, -0.55, FOOT), (half, 0.3, 16.2), STONE)
        face = tower.at(-half, -0.55)
        banding(face, half * 2, [half], 16.2)
        for z in (7.6, 8.35, 9.1, 9.85, 10.6, 11.35, 12.1):
            for u in (0.45, half * 2 - 0.45):
                panel(face, rectangle(0.9, 0.06, u, z), JOINTS, 0.02)
        for x in (-half, half):
            flank = tower.at(x, -0.55 if x > 0 else 0, 0, 90 if x > 0 else -90)
            for z, height, reach in ((0, PLINTH, 0.25), (FIRST, 0.5, 0.15), (16.1, 0.4, 0.6), (17.25, 0.16, 0.22)):
                ledge(flank, 0, 0.55, z, height, reach)
        ledge(face, 0, half * 2, 12.7, 0.35, 0.3)
        carved_window(face, 0.95, 2.75, half, 2.95)
        carved_window(face, 0.95, 2.95, half, 8.2)
        panel(face, rectangle(1.8, 1.3, half, 13.6), GRANITE_LIGHT, 0.06)
        crest(face, half, 17.4, 1.35)
        for x in (-1.75, 0.95):
            beam(tower, (x + 0.4, -0.6, 7.6), (x + 0.4 + 0.05, -1.7, 10.9), 0.06, WHITE, sides=5)
        flag(tower, -1.3, ("e8ecee", "7fa9d0", "e8ecee"))
        flag(tower, 1.4, ("a93328", "d9a92e", "a93328") if side < 0 else ("2f4a8c",) * 3)
    half = CENTRE_HALF - 3.4
    ledge(wall, -half, half, 15.4, 0.22, 0.2)
    ledge(wall, -half, half, 15.9, 0.4, 0.45)
    ledge(wall, -half, half, 16.3, 0.75, 0.1, STONE)
    ledge(wall, -half, half, 17.05, 0.16, 0.2)
    ledge(wall, -half, -2.2, 12.5, 0.18, 0.16)
    ledge(wall, 2.2, half, 12.5, 0.18, 0.16)
    for i, z in enumerate((0, 0.17)):
        box(wall, (-half, -1.5 + i * 0.4, FOOT), (half, 0, z + 0.17), GRANITE_LIGHT)
    for u, width, height in ((-3.55, 2.1, 5), (0, 3.4, 5.25), (3.55, 2.1, 5)):
        portal(wall, u, width, height)
    for side in (-1, 1):
        u = side * 3.45
        small_window(wall, 1.75, 3.35, u, 8.3, 0.45, (1, 1), 0.2)
        for x in (-0.32, 0.32):
            beam(wall, (u + x, -0.1, 8.35), (u + x, -0.1, 10.7), 0.075, WHITE, sides=6)
        box(wall, (u - 0.85, -0.16, 10.7), (u + 0.85, 0, 10.9), GRANITE_LIGHT, underside=True)
        block(wall, segmental_arch(2.5, 0.5, 0.42, u, 11.85), GRANITE_LIGHT, 0.2)
        vent = rectangle(1.15, 0.85, u, 13.3)
        opening(wall, vent, GRANITE_LIGHT, FRAME, border=0.18, reach=0.1)
        shaft(wall, side * 2.12)
        block(wall, rectangle(0.45, 1.6, side * 4.72, 6.2), GRANITE_LIGHT, 0.3)
        roll(wall, side * 4.72, 7.9, 0.5, 0.45)
    great_window(wall)
    block(wall, [(-2.3, 6.1), (2.3, 6.1), (2.3, 6.9), (0.9, 7.6), (0.9, 8.1), (-0.9, 8.1), (-0.9, 7.6), (-2.3, 6.9)], STONE, 0.14)
    for side in (-1, 1):
        pieces = [(side * 0.95, 7.5), (side * 2.2, 6.85), (side * 2.2, 7.15), (side * 0.95, 7.85)]
        block(wall, pieces if side < 0 else pieces[::-1], GRANITE_LIGHT, 0.32)
        block(wall, rectangle(0.36, 1.1, side * 0.85, 7.25), GRANITE_LIGHT, 0.4)
    block(wall, rectangle(1.4, 0.3, 0, 7.8), GRANITE_LIGHT, 0.36)
    coat_of_arms(wall.at(0, -0.12), 0, 14.4, 1.9)
    gable = [(-1.95, 16.3), (1.95, 16.3), (1.95, 17.3), (1.35, 17.5), (1.15, 18.1), (1.1, 19), (0.62, 19), (0.55, 19.35), (-0.55, 19.35), (-0.62, 19), (-1.1, 19), (-1.15, 18.1), (-1.35, 17.5), (-1.95, 17.3)]
    block(wall, gable, STONE, 0.4)
    wall.face([(x, 0.05, z) for x, z in reversed(gable)], STONE)
    for x in (-0.86, 0.86):
        for offset in (-0.15, 0, 0.15):
            block(wall, rectangle(0.09, 1.7, x + offset, 17.3), GRANITE_LIGHT, 0.5)
    block(wall, [(0, 17.3), (0.4, 17.7), (0.4, 18.6), (-0.4, 18.6), (-0.4, 17.7)], GRANITE_LIGHT, 0.52)


def portal(wall, u, width, height):
    arch = segmental_arch(width, height - 0.3, 0.32, u, 0.32)
    opening(wall, arch, GRANITE_LIGHT, DOOR, border=0.3, reach=0.2)
    for x in (-0.25, 0.25):
        leaf = u + x * width
        for z, tall in ((0.6, 0.75), (1.55, 1.6), (3.3, 0.5)):
            block(wall, rectangle(width * 0.34, tall, leaf, z), srgb("8c4330"), 0.09)
        panel(wall, rectangle(width * 0.42, 0.55, leaf, 4.12), srgb("b08d72"), 0.06)
    panel(wall, rectangle(0.06, height - 1.4, u, 0.32), srgb("4c1d14"), 0.07)
    panel(wall, rectangle(width, 0.1, u, 3.95), srgb("4c1d14"), 0.08)
    ledge(wall, u - width / 2 - 0.25, u + width / 2 + 0.25, 5.95, 0.22, 0.2)
    block(wall, rectangle(0.45, 0.75, u, height + 0.05), GRANITE_LIGHT, 0.34)


def shaft(wall, u):
    """One of the two pilasters that climb from the doors to the pinnacles."""
    box(wall, (u - 0.42, -0.55, FOOT), (u + 0.42, 0, 1.5), GRANITE_LIGHT)
    box(wall, (u - 0.34, -0.42, 1.5), (u + 0.34, 0, 6.6), STONE)
    block(wall.at(0, -0.42), circle(0.27, 10, u, 5.4), GRANITE_LIGHT, 0.08)
    box(wall, (u - 0.44, -0.6, 6.6), (u + 0.44, 0, 7.9), GRANITE_LIGHT, underside=True)
    roll(wall, u, 8.15, 0.8, 0.65)
    box(wall, (u - 0.32, -0.34, 8.4), (u + 0.32, 0, 16.3), STONE)
    for x in (-0.16, 0, 0.16):
        panel(wall, rectangle(0.07, 2, u + x, 12.9), GRANITE_LIGHT, 0.38)
    box(wall, (u - 0.42, -0.5, 10.9), (u + 0.42, 0, 11.25), GRANITE_LIGHT, underside=True)
    block(wall.at(0, -0.34), circle(0.36, 10, u, 15.5), GRANITE_LIGHT, 0.14)
    box(wall, (u - 0.38, -0.5, 16.3), (u + 0.38, 0.2, 18), GRANITE_LIGHT)
    lathe(wall.at(u, -0.15), [(0.42, 18), (0.3, 18.25), (0.36, 18.6), (0.48, 18.75), (0.48, 18.9), (0.26, 18.95), (0.3, 19.2), (0, 19.25)], 8, GRANITE_LIGHT)


def roll(wall, u, v, width, depth):
    """A stone scroll seen end on, like a rolled mat."""
    side = [(-depth * 0.55 + depth * 0.5 * y, v + depth * 0.5 * z) for y, z in circle(1, 8)]
    for x, turned in ((u - width / 2, True), (u + width / 2, False)):
        wall.face([(x, y, z) for y, z in (side[::-1] if turned else side)], GRANITE_LIGHT)
    for (y0, z0), (y1, z1) in edges(side):
        wall.face([(u - width / 2, y0, z0), (u + width / 2, y0, z0), (u + width / 2, y1, z1), (u - width / 2, y1, z1)], GRANITE_LIGHT)


def great_window(wall):
    """Three tall lights and three arched ones above, separated by stone."""
    outline = segmental_arch(3.3, 4.5, 1.35, 0, 8.3, sides=10)
    opening(wall, outline, GRANITE_LIGHT, GLASS, border=0.35, reach=0.26)
    for x in (-0.68, 0.68):
        box(wall, (x - 0.17, -0.2, 8.3), (x + 0.17, 0, 12.5), GRANITE_LIGHT)
    box(wall, (-1.65, -0.18, 11), (1.65, 0, 11.3), GRANITE_LIGHT, underside=True)
    panel(wall, circle(0.2, 8, 0, 9.9), FRAME, 0.06)
    for u, width in ((-1.24, 0.75), (0, 1), (1.24, 0.75)):
        glazing(wall, width, 2.7, u, 8.3, (1, 1), FRAME, bar=0.07)


def flag(tower, x, stripes):
    for i, color in enumerate(stripes):
        left, right = x + i * 0.22, x + (i + 1) * 0.22
        cloth = [(left, -1.75, 9.5 - i * 0.12), (right, -1.75, 9.35 - i * 0.12), (right, -1.72, 10.5 - i * 0.2), (left, -1.72, 10.75 - i * 0.2)]
        tower.face(cloth, srgb(color))
        tower.face(cloth[::-1], srgb(color))


def alameda_front(wall):
    """Two corner blocks of four windows around seven plainer bays with a full third storey."""
    storeys(wall, 11, [1.7 + i * 2.55 for i in range(4)], ALAMEDA, "pairs")
    crest(wall, 5.5, ALAMEDA + 1.2, 2.4)
    middle = wall.at(11, 0)
    storeys(middle, 28.4, [28.4 * (i + 0.5) / 7 for i in range(7)], ALAMEDA, "arched")
    last = wall.at(39.4, -0.3)
    box(last, (0, 0, FOOT), (11.4, 0.35, ALAMEDA), STONE)
    storeys(last, 11.4, [1.7 + i * 2.55 for i in range(4)], ALAMEDA, "pairs")
    crest(last, 5.5, ALAMEDA + 1.2, 2.4)


def south_front(front):
    wall, length = along(front, (62.8, 58.6), (43.9, 68.2))
    storeys(wall, length, [length * (i + 0.7) / 6.4 for i in range(6)], ALAMEDA, "pairs")
    end, length = along(front, (43.9, 68.2), (40.5, 61.7))
    storeys(end, length, [length / 2], ALAMEDA, "")


def corner_tower(front):
    middle = front.at(*TOWER)
    ring = [(TOWER[0] + x, TOWER[1] + y) for x, y in circle(TOWER_RADIUS, 22)]
    prism(front, ring, FOOT, 2.5, STONE, lid=False)
    prism(front, ring, 2.5, ALAMEDA, STONE, lid=False)
    r = TOWER_RADIUS
    profile = [(r + 0.22, FOOT), (r + 0.22, PLINTH - 0.25), (r + 0.3, PLINTH - 0.2), (r + 0.3, PLINTH), (r, PLINTH)]
    lathe(middle, profile, 22, STONE)
    lathe(middle, [(r, FIRST), (r + 0.18, FIRST), (r + 0.18, FIRST + 0.5), (r, FIRST + 0.55)], 22, GRANITE_LIGHT)
    lathe(middle, [(r, 15.2), (r + 0.75, 15.7), (r + 0.75, 16), (r + 0.95, 16.1), (r + 0.95, 16.4), (r + 0.6, 16.5), (r + 0.6, 17.35), (r + 0.2, 17.35), (r + 0.2, 16.6), (2.9, 16.6)], 22, GRANITE_LIGHT)
    lathe(middle, [(2.95, 16.6), (2.95, 20.6), (3.1, 20.6), (3.1, 20.85), (3.5, 21.1), (3.5, 21.4), (3.15, 21.5), (3.15, 22.4), (3.25, 22.45), (3.25, 22.65), (2.9, 22.65), (2.9, 21.7), (0, 21.8)], 22, STONE)
    # The free half of the tower looks away from both wings, towards the corner of the Alameda.
    facing = 45
    for turn in (-52, 0, 52):
        wide = 2.1 if turn == 0 else 1.05
        lower = around(front, TOWER, r + (0.13 if turn == 0 else 0.02), facing + turn)
        for low, high in ((0, 5.2), (7.75, 12), (12.9, 14.8)):
            box(lower, (-wide / 2 - 0.1, 0, low), (wide / 2 + 0.1, 0.6, high), STONE)
        carved_window(lower, wide, 3.9, 0, 7.9)
        for x in (-0.42, 0.42) if turn == 0 else (0,):
            small_window(lower, 0.55, 1.7, x, 13, 0, (1, 2), 0.12)
        if turn == 0:
            door = lower.at(0, -0.3)
            box(door, (-1.45, 0, 0), (1.45, 0.6, 4.8), STONE)
            opening(door, segmental_arch(2.2, 4, 0.3, 0, 0.5), GRANITE_LIGHT, DOOR, border=0.35, reach=0.2)
            for x in (-0.52, 0.52):
                for z, tall in ((0.8, 0.9), (2, 1.4)):
                    block(door, rectangle(0.75, tall, x, z), srgb("8c4330"), 0.12)
        else:
            carved_window(lower, 1.05, 2.75, 0, 2.95)
    for i in range(3):
        low = around(front, TOWER, r, facing)
        box(low, (-2 - i * 0.35, -0.8 - 0.38 * i, FOOT), (2 + i * 0.35, 0.6, 0.5 - i * 0.17), GRANITE_LIGHT)
    for turn in (-26, 26, -78, 78):
        bracket = around(front, TOWER, r - 0.05, facing + turn)
        box(bracket, (-0.35, -0.7, 14.8), (0.35, 0, 15.75), GRANITE_LIGHT, underside=True)
        box(bracket, (-0.28, -0.35, 12.6), (0.28, 0, 14.8), GRANITE_LIGHT, underside=True)
    for i in range(8):
        upper = around(front, TOWER, 2.93, facing + i * 45)
        small_window(upper, 1.35, 2.7, 0, 17.4, 0.25, (2, 2), 0.16)
        merlon = around(front, TOWER, 3.15, facing + 22.5 + i * 45)
        box(merlon, (-0.32, -0.2, 21.45), (0.32, 0.3, 22.95), GRANITE_LIGHT)
