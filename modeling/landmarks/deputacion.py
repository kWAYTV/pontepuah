"""Pazo da Deputación Provincial: four fronts on the Alameda, the main one with its pediment, balcony and wide steps."""
from math import asin, cos, pi, sin

from shapes.balusters import flat_balustrade
from shapes.facades import coat_of_arms, ledge, quoins, sash_window
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import arc, circle, rectangle, round_arch
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, IRON, WHITE, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import ashlar
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, plan_of, solid

# u runs along the main front as seen from the square, v into the building.
world = plan_of((-313.9, 55.7), (-348.2, 85.8))
WIDTH, DEPTH = 45.6, 43.8
OUTLINE = [(0, 0), (WIDTH, 0), (WIDTH, DEPTH), (0, DEPTH)]
CENTRE = WIDTH / 2
STEPS, RISER = 9, 0.17
REAR_STEPS = 9


def main_step(i):
    """The outline of the main steps, wider and rounder towards the square."""
    half, reach, curve = 7 + 0.62 * i, 2.1 + 0.42 * i, 2 + 0.62 * i
    right = [(CENTRE + half - curve + curve * cos(a * pi / 8), -0.6 - (reach - 0.6) * sin(a * pi / 8)) for a in range(5)]
    return [(CENTRE + half, 0), *right, *[(2 * CENTRE - u, v) for u, v in reversed(right)], (CENTRE - half, 0)]


SITE = Site(x=-316.6, z=87.2, references=["9078801NG2997N"], collision=[solid(world, OUTLINE)])
GROUND = Ground("deputacion", SITE)

# Heights are metres above the sea.
FOOT = 15.5
SQUARE = 18.45
FLOOR = SQUARE + STEPS * RISER
REAR = 17.9
REAR_RISER = (FLOOR - REAR) / REAR_STEPS
BAND = FLOOR + 6.65
UPPER = BAND + 0.35
EAVES = FLOOR + 13.3
ATTIC = FLOOR + 16.4
PAVILION = 8.3
GLASS = srgb("6d7c86")
DEEP_GLASS = srgb("39444b")
WINDOW_WIDTH, WINDOW_HEIGHT = 1.35, 2.9
FLAGS = (("f2f2f0", "2a4d9b"), ("c0332b", "e3b23a", "c0332b"), ("f4f4f2", "7fb6dd", "f4f4f2"), ("23408f",))


def walkways():
    """The steps to the main door and the straight flight to the rear one."""
    walkway = Walkway(SITE, world, -GROUND.foot)
    top, bottom = main_step(0), main_step(STEPS)
    for a, b in zip(top[1:], top[2:-1]):
        walkway.floor((CENTRE, 0, FLOOR), (*a, FLOOR), (*b, FLOOR))
    walkway.floor((CENTRE, 0, FLOOR), (*top[0], FLOOR), (*top[1], FLOOR))
    walkway.floor((CENTRE, 0, FLOOR), (*top[-2], FLOOR), (*top[-1], FLOOR))
    for (a, b), (c, d) in zip(zip(top, top[1:]), zip(bottom, bottom[1:])):
        walkway.floor((*a, FLOOR), (*c, SQUARE), (*d, SQUARE))
        walkway.floor((*a, FLOOR), (*d, SQUARE), (*b, FLOOR))
    near, far = DEPTH + 1.6, DEPTH + 1.6 + REAR_STEPS * 0.36
    left, right = CENTRE - 5, CENTRE + 5
    walkway.floor((left, DEPTH, FLOOR), (right, DEPTH, FLOOR), (right, near, FLOOR), (left, near, FLOOR))
    walkway.floor((left, near, FLOOR), (right, near, FLOOR), (right, far, REAR), (left, far, REAR))
    for u in (left, right):
        walkway.rail((u, DEPTH, FLOOR), (u, near, FLOOR), (u, far, REAR))


walkways()


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*world(0, 0)), SITE.local(*world(10, 0)), -GROUND.foot)
    prism(plan, OUTLINE, FOOT, EAVES, GRANITE, lid=False)
    inner = [(0.9, 0.9), (WIDTH - 0.9, 0.9), (WIDTH - 0.9, DEPTH - 0.9), (0.9, DEPTH - 0.9)]
    pitched_roof(plan, inner, EAVES + 0.1, 0.4, overhang=0.2, row=2, height=3.4)
    prism(plan, inner, EAVES - 0.3, EAVES + 0.02, GRANITE_DARK)
    skylights(plan)
    fronts = [along(plan, a, b) for a, b in zip(OUTLINE, [*OUTLINE[1:], OUTLINE[0]])]
    for wall, length in fronts:
        mouldings(wall, length)
        for start in (0, length - PAVILION):
            pavilion(wall.at(start))
    main_front(fronts[0][0])
    side_front(fronts[1][0], DEPTH)
    rear_front(fronts[2][0])
    side_front(fronts[3][0], DEPTH)
    return {"deputacion": model}


def mouldings(wall, length):
    ledge(wall, 0, length, FOOT, FLOOR - 0.25 - FOOT, 0.14, GRANITE)
    ledge(wall, 0, length, FLOOR - 0.25, 0.2, 0.2)
    ledge(wall, 0, length, BAND, 0.3, 0.38)
    ledge(wall, 0, length, BAND - 0.75, 0.12, 0.1)
    ledge(wall, 0, length, EAVES - 1.1, 0.14, 0.12)
    ledge(wall, 0, length, EAVES, 0.32, 0.62)
    count = round(length / 0.75)
    for i in range(count):
        panel(wall, rectangle(0.24, 0.26, length * (i + 0.5) / count, EAVES - 0.28), GRANITE_LIGHT, 0.3)
    ashlar(wall, 0.9, length - 0.9, FLOOR + 0.2, BAND - 0.8, course=0.95, block=2.6)


def pavilion(wall):
    """A corner of the building: quoins, one window on each floor and a curved pediment."""
    for low, high in ((FLOOR, BAND - 0.75), (UPPER, EAVES - 1.1)):
        quoins(wall, 0, low, high, GRANITE_LIGHT, 1, 0.55, 1, 0.7, 0.05)
        quoins(wall, PAVILION, low, high, GRANITE_LIGHT, -1, 0.55, 0.9, 0.65, 0.05)
    half, rise = PAVILION / 2 + 0.3, 2.3
    radius = (half**2 + rise**2) / (2 * rise)
    middle, base = PAVILION / 2, EAVES + 0.32
    low = base + rise - radius
    swing = asin(half / radius)
    outer = arc(radius, 9, pi / 2 - swing, pi / 2 + swing, middle, low)
    inner = arc(radius - 0.38, 9, pi / 2 - swing * 0.93, pi / 2 + swing * 0.93, middle, low)
    thick = 0.8
    wall.face([(u, 0, max(v, base)) for u, v in outer], GRANITE)
    wall.face([(u, thick, max(v, base)) for u, v in reversed(outer)], GRANITE)
    for a, b, c, d in zip(outer, outer[1:], inner, inner[1:]):
        wall.face([(a[0], -0.55, a[1]), (a[0], thick, a[1]), (b[0], thick, b[1]), (b[0], -0.55, b[1])][::-1], GRANITE_DARK)
        wall.face([(c[0], -0.55, max(c[1], base)), (a[0], -0.55, a[1]), (b[0], -0.55, b[1]), (d[0], -0.55, max(d[1], base))], GRANITE_LIGHT)
        wall.face([(d[0], 0, max(d[1], base)), (c[0], 0, max(c[1], base)), (c[0], -0.55, max(c[1], base)), (d[0], -0.55, max(d[1], base))], GRANITE_LIGHT)
    panel(wall, circle(0.55, 10, middle, base + 1), GRANITE_LIGHT, 0.06)
    panel(wall, circle(0.34, 8, middle, base + 1), GRANITE_DARK, 0.08)


def crowned_window(wall, u, v):
    """A white sash window under a cornice with a carved shell."""
    top = v + WINDOW_HEIGHT
    sash_window(wall, rectangle(WINDOW_WIDTH, WINDOW_HEIGHT, u, v), (2, 3), WHITE, GLASS, 0.1, 0.24)
    panel(wall, rectangle(WINDOW_WIDTH + 0.7, 0.75, u, v - 0.8), GRANITE_LIGHT, 0.05)
    box(wall, (u - 1.02, -0.2, v - 0.14), (u + 1.02, 0, v), GRANITE_LIGHT)
    for side in (-1, 1):
        panel(wall, rectangle(0.2, 0.75, u + side * 0.98, top - 0.45), GRANITE_LIGHT, 0.16)
    box(wall, (u - 1.2, -0.36, top + 0.3), (u + 1.2, 0, top + 0.46), GRANITE_LIGHT, underside=True)
    low = top + 0.46
    crest = [(u - 0.95, low), (u + 0.95, low), (u + 0.8, low + 0.26), (u + 0.35, low + 0.24), (u, low + 0.62), (u - 0.35, low + 0.24), (u - 0.8, low + 0.26)]
    panel(wall, crest, GRANITE_DARK, 0.16)


def windows(wall, middles, balconies=()):
    for u in middles:
        crowned_window(wall, u, FLOOR + 1.15)
        crowned_window(wall, u, UPPER + 1.05)
    for u in balconies:
        box(wall, (u - 1.7, -0.55, UPPER - 0.15), (u + 1.7, 0, UPPER + 0.05), GRANITE_LIGHT, underside=True)
        flat_balustrade(wall, u - 1.6, u + 1.6, -0.42, UPPER + 0.05, 0.95, 0.36)


def main_front(wall):
    windows(wall, (3.95, 10.3, 14.1, WIDTH - 14.1, WIDTH - 10.3, WIDTH - 3.95), (3.95, WIDTH - 3.95))
    half = 6.4
    left, right = CENTRE - half, CENTRE + half
    box(wall, (left, -0.35, FOOT), (right, 0, EAVES + 0.32), GRANITE)
    face = wall.at(0, -0.35)
    ledge(face, left - 0.15, right + 0.15, EAVES, 0.36, 0.68)
    ledge(face, left - 0.1, right + 0.1, EAVES - 1.1, 0.14, 0.12)
    arches = (CENTRE - 3.9, CENTRE, CENTRE + 3.9)
    for u in arches:
        fan_door(face, u, FLOOR, 2.65, 4.75, DEEP_GLASS)
        fan_door(face, u, UPPER + 0.1, 2.1, 4.6, GLASS)
    for u in (CENTRE - 5.85, CENTRE - 1.95, CENTRE + 1.95, CENTRE + 5.85):
        pillar(face, u, FLOOR, BAND - 1)
        pillar(face, u, UPPER + 0.1, EAVES - 1.1)
    for word, u in (("DEPUTACION", arches[0]), ("PROVINCIAL", arches[1]), ("PONTEVEDRA", arches[2])):
        lettering(face, word, u, BAND - 0.62, 0.36, WHITE, 0.14)
    box(face, (left - 0.7, -1.5, BAND + 0.05), (right + 0.7, 0, UPPER + 0.1), GRANITE_LIGHT, underside=True)
    flat_balustrade(face, left - 0.6, right + 0.6, -1.36, UPPER + 0.1, 1.05, 0.42)
    for end, turn in ((left - 0.6, -90), (right + 0.6, 90)):
        flat_balustrade(face.at(end, 0 if turn < 0 else -1.36, 0, turn), 0, 1.36, 0, UPPER + 0.1, 1.05, 0.42)
    for u, stripes in zip((CENTRE - 3.9, CENTRE - 1.2, CENTRE + 1.6, CENTRE + 4.4), FLAGS):
        flag(face.at(u, -1.45), stripes)
    attic(face)
    for i in range(STEPS, 0, -1):
        ring = main_step(i)
        level = SQUARE + (STEPS - i) * RISER
        outer(wall, ring, main_step(i - 1), level, level - RISER if i < STEPS else FOOT, GRANITE_DARK if i % 2 else GRANITE)
    prism(wall, main_step(0), FLOOR - RISER, FLOOR, GRANITE_LIGHT)


def outer(wall, ring, inside, level, bottom, color):
    """One curved step: its tread as far as the next one, and its front."""
    for a, b, c, d in zip(ring, ring[1:], inside, inside[1:]):
        wall.face([(*b, level), (*a, level), (*c, level), (*d, level)], color)
        wall.face([(*b, bottom), (*a, bottom), (*a, level), (*b, level)], color)


def fan_door(wall, u, v, width, height, glass):
    """A round-headed opening with a white fan of ironwork."""
    outline = round_arch(width, height, u, v, sides=8)
    block(wall, round_arch(width + 0.7, height + 0.35, u, v, sides=8), GRANITE_LIGHT, 0.1)
    panel(wall, outline, WHITE, 0.112)
    spring = v + height - width / 2
    panel(wall, rectangle(width - 0.16, spring - v - 0.12, u, v), glass, 0.125)
    panel(wall, rectangle(0.09, spring - v - 0.12, u, v), WHITE, 0.138)
    for i in range(6):
        middle, r = pi * (i + 0.5) / 6, width / 2
        petal = [(0.35 * r, middle), (0.86 * r, middle - 0.2), (0.86 * r, middle + 0.2)]
        panel(wall, [(u + reach * cos(a), spring + 0.04 + reach * sin(a)) for reach, a in petal], DEEP_GLASS, 0.125)


def pillar(wall, u, bottom, top):
    box(wall, (u - 0.5, -0.34, bottom), (u + 0.5, 0, bottom + 0.45), GRANITE_LIGHT)
    box(wall, (u - 0.38, -0.24, bottom + 0.45), (u + 0.38, 0, top - 0.6), GRANITE)
    for x in (-0.2, 0, 0.2):
        panel(wall, rectangle(0.07, top - bottom - 1.5, u + x, bottom + 0.7), GRANITE_DARK, 0.25)
    box(wall, (u - 0.48, -0.34, top - 0.6), (u + 0.48, 0, top), GRANITE_LIGHT, underside=True)


def flag(at, stripes):
    """A flag on a leaning pole, seen from both sides."""
    beam(at, (0, 0, UPPER + 0.5), (0, -0.7, UPPER + 5.4), 0.07, WHITE, sides=4, caps=False)
    for i, color in enumerate(stripes):
        width, high = 1.5 / len(stripes), UPPER + 5.1 - i * 0.25
        a, b = i * width, (i + 1) * width
        cloth = [(a, -0.66 + 0.1 * i, high - 2.4), (b, -0.6 + 0.1 * i, high - 2.65), (b, -0.6 + 0.1 * i, high - 0.5), (a, -0.66 + 0.1 * i, high)]
        at.face(cloth, srgb(color))
        at.face(cloth[::-1], srgb(color))


def attic(face):
    """The storey of round windows under the great pediment, with its roof running back."""
    half, back = 6.15, 14
    box(face, (CENTRE - half, 0.25, EAVES + 0.3), (CENTRE + half, back, ATTIC), GRANITE)
    wall = face.at(0, 0.25)
    for u in (CENTRE - 3.8, CENTRE, CENTRE + 3.8):
        middle = EAVES + 1.65
        panel(wall, circle(1.15, 14, u, middle), GRANITE_LIGHT, 0.05)
        panel(wall, circle(0.92, 14, u, middle), GRANITE_DARK, 0.065)
        panel(wall, circle(0.66, 12, u, middle), WHITE, 0.08)
        for i in range(8):
            angle = 2 * pi * i / 8
            panel(wall, circle(0.17, 5, u + 0.42 * cos(angle), middle + 0.42 * sin(angle)), GLASS, 0.095)
    for u in (CENTRE - 5.7, CENTRE - 1.9, CENTRE + 1.9, CENTRE + 5.7):
        panel(wall, rectangle(0.7, ATTIC - EAVES - 0.75, u, EAVES + 0.42), GRANITE_LIGHT, 0.08)
    pediment(wall, CENTRE, half + 0.5, ATTIC, 3.1)
    pitched_roof(face, [(CENTRE - half, 0.3), (CENTRE + half, 0.3), (CENTRE + half, back + 3), (CENTRE - half, back + 3)], ATTIC + 0.1, 0.42, overhang=0.35, gables=(0,), row=2, wall=GRANITE)
    coat_of_arms(wall, CENTRE, ATTIC + 1.35, 1.7)
    lathe(wall.at(CENTRE, 0.1, ATTIC + 3.35), [(0.35, 0), (0.3, 0.3), (0.55, 0.65), (0.35, 0.9), (0.12, 1.25), (0, 1.3)], 7, GRANITE_LIGHT)


def pediment(wall, u, half, base, rise):
    """A triangle of stone behind a projecting cornice."""
    box(wall, (u - half, -0.5, base - 0.3), (u + half, 0, base), GRANITE_LIGHT, underside=True)
    panel(wall, [(u - half + 0.2, base), (u + half - 0.2, base), (u, base + rise - 0.1)], GRANITE, 0.03)
    for side in (-1, 1):
        low, high = (u + side * half, base), (u, base + rise)
        strip = [low, high, (high[0], high[1] + 0.34), (low[0], low[1] + 0.34)]
        strip = strip if side < 0 else strip[::-1]
        panel(wall, strip, GRANITE_LIGHT, 0.5)
        top = [(low[0], -0.5, low[1] + 0.34), (high[0], -0.5, high[1] + 0.34), (high[0], 0.4, high[1] + 0.34), (low[0], 0.4, low[1] + 0.34)]
        under = [(low[0], 0, low[1]), (high[0], 0, high[1]), (high[0], -0.5, high[1]), (low[0], -0.5, low[1])]
        for piece in (top, under):
            wall.face(piece if side < 0 else piece[::-1], GRANITE_DARK)
        end = [(low[0], -0.5, base), (low[0], -0.5, base + 0.34), (low[0], 0.4, base + 0.34), (low[0], 0.4, base)]
        wall.face(end if side < 0 else end[::-1], GRANITE_LIGHT)


def side_front(wall, length):
    windows(wall, (PAVILION / 2, length - PAVILION / 2, *[PAVILION + (length - 2 * PAVILION) * (i + 0.5) / 7 for i in range(7)]))


def rear_front(wall):
    """The quieter front on the gardens, with three narrow arches under a small pediment."""
    windows(wall, (4.1, 10.9, 15.2, WIDTH - 15.2, WIDTH - 10.9, WIDTH - 4.1))
    half = 5
    box(wall, (CENTRE - half, -0.3, FOOT), (CENTRE + half, 0, EAVES + 0.32), GRANITE)
    face = wall.at(0, -0.3)
    ledge(face, CENTRE - half - 0.1, CENTRE + half + 0.1, EAVES, 0.36, 0.66)
    for u, width, height in ((CENTRE - 3.1, 1.25, 3.9), (CENTRE, 2, 4.4), (CENTRE + 3.1, 1.25, 3.9)):
        fan_door(face, u, FLOOR, width, height, WHITE if width > 1.5 else GLASS)
        fan_door(face, u, UPPER + 0.1, width, height, GLASS)
    for u in (CENTRE - 4.55, CENTRE - 1.75, CENTRE + 1.75, CENTRE + 4.55):
        pillar(face, u, UPPER + 0.1, EAVES - 1.1)
    box(face, (CENTRE - half - 0.3, -1.2, BAND + 0.05), (CENTRE + half + 0.3, 0, UPPER + 0.1), GRANITE_LIGHT, underside=True)
    flat_balustrade(face, CENTRE - half - 0.2, CENTRE + half + 0.2, -1.07, UPPER + 0.1, 1.05, 0.42)
    for end, turn in ((CENTRE - half - 0.2, -90), (CENTRE + half + 0.2, 90)):
        flat_balustrade(face.at(end, 0 if turn < 0 else -1.07, 0, turn), 0, 1.07, 0, UPPER + 0.1, 1.05, 0.42)
    pediment(face, CENTRE, half + 0.4, EAVES + 0.36, 2.2)
    pitched_roof(face, [(CENTRE - half, 0.3), (CENTRE + half, 0.3), (CENTRE + half, 9), (CENTRE - half, 9)], EAVES + 0.36, 0.42, overhang=0.2, gables=(0,), row=2, wall=GRANITE)
    lathe(face.at(CENTRE, 0.1, EAVES + 2.8), [(0.3, 0), (0.45, 0.5), (0.2, 0.9), (0, 1.1)], 6, GRANITE_LIGHT)
    box(wall, (CENTRE - 5, -1.6, FOOT), (CENTRE + 5, 0, FLOOR), GRANITE_LIGHT)
    for i in range(1, REAR_STEPS + 1):
        front = -1.6 - i * 0.36
        box(wall, (CENTRE - 5, front, FOOT), (CENTRE + 5, front + 0.36, FLOOR - i * REAR_RISER), GRANITE_DARK if i % 2 else GRANITE)
    for u in (CENTRE - 5, CENTRE + 5):
        for high in (0.55, 1):
            beam(wall, (u, -0.3, FLOOR + high), (u, -1.6, FLOOR + high), 0.05, IRON, sides=4, caps=False)
            beam(wall, (u, -1.6, FLOOR + high), (u, -4.8, REAR + high), 0.05, IRON, sides=4, caps=False)


def skylights(plan):
    """The glass over the assembly room and the two courts."""
    top = EAVES + 3.4
    at = plan.at(24, 30, top)
    points = [(6.2 * cos(2 * pi * i / 16), 4.7 * sin(2 * pi * i / 16)) for i in range(16)]
    prism(at, points, -0.5, 0.7, WHITE, lid=False)
    for a, b in zip(points, [*points[1:], points[0]]):
        at.face([(*a, 0.7), (*b, 0.7), (0, 0, 2.2)], GLASS)
    for u in (13, 34):
        box(plan, (u - 3, 23, top - 0.4), (u + 3, 32, top + 0.5), WHITE)
        pitched_roof(plan, [(u - 3, 23), (u + 3, 23), (u + 3, 32), (u - 3, 32)], top + 0.5, 0.3, overhang=0.05, colors=(GLASS, GLASS), row=9)
