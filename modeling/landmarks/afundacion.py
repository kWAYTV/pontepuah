"""The seat of Afundación, once the savings bank: a stone front that ends in a clock tower under the statue of Teucro, and
behind it a body of blue glass over Praza de San Xosé.

The fronts follow photos. The heights are laser measurements shared out by the proportions of the photos."""
from math import cos, pi, sin

from shapes.balusters import flat_balustrade
from shapes.facades import column, corbel, ledge, sash_window
from shapes.model import Model
from shapes.outlines import anticlockwise, circle, grow, rectangle, round_arch
from shapes.palette import WHITE, srgb
from shapes.printed import printed
from shapes.solids import beam, box, ellipsoid, prism
from shapes.walls import along, block, panel
from sites.site import Site

MIDDLE = (-129.75, 204.3)
"""On the tower, under the feet of Teucro."""
STONE_RING = [(-121.53, 255.73), (-110.59, 236.07), (-126.32, 204.64), (-127.93, 201.42), (-131.53, 201.45), (-133.3, 204.35), (-139.59, 214.68)]
GLASS_RING = [(-159.63, 246.02), (-123.87, 256.61), (-121.2, 247), (-140.22, 214.27)]
SITE = Site(x=MIDDLE[0], z=MIDDLE[1], references=["9276601NG2997N"], collision=[STONE_RING, [(-156.9, 245.2), (-124.3, 254.9), (-121.2, 247), (-139.8, 216.6)]])

FOOT = -5
GROUND, NOBLE, ATTIC, ROOF = 5.0, 5.6, 15.1, 18.4
LANTERN, CLOCK, TOP = 22.3, 27.0, 27.9
GLASS_FOOT, GLASS_TOP = 6.3, 22.6
STONE = srgb("c6bca6")
PALE = srgb("d6cdb9")
SHADE = srgb("9d937f")
DARK = srgb("2e383b")
PANE = srgb("48656c")
SKY = (srgb("3b6ea8"), srgb("356499"), srgb("447bb6"), srgb("2f5a8c"))
MULLION = srgb("9fc0dc")


def build():
    model = Model()
    ring = anticlockwise(SITE.ring(STONE_RING))
    prism(model, ring, FOOT, ROOF, STONE)
    for reach, low, high, color in ((0.18, FOOT, 0.7, SHADE), (0.14, GROUND, GROUND + 0.35, PALE), (0.45, ATTIC - 0.35, ATTIC, PALE), (0.22, ATTIC - 0.6, ATTIC - 0.35, STONE), (0.5, ROOF - 0.3, ROOF, PALE)):
        prism(model, grow(ring, reach), low, high, color, underside=True)
    side = {name: along(model, SITE.local(*a), SITE.local(*b)) for name, a, b in SIDES}
    long_front(*side["east"])
    short_front(*side["west"])
    for name in ("left", "front", "right"):
        tower_face(*side[name], name == "front")
    tower_top(model)
    glass_body(model)
    return {"afundacion": model}


SIDES = [(name, STONE_RING[i], STONE_RING[i + 1]) for name, i in (("east", 1), ("left", 2), ("front", 3), ("right", 4), ("west", 5))]


def pane(wall, u, sill, width, height, panes=(1, 1), border=0.0):
    sash_window(wall, rectangle(width, height, u, sill), panes, DARK, PANE, bar=0.07, border=border, stone=PALE)


def courses(wall, start, end, low, high, spacing=0.62):
    """Deep joints between the rows of stone."""
    count = round((high - low) / spacing)
    for i in range(1, count):
        v = low + (high - low) * i / count
        panel(wall, [(start, v - 0.025), (end, v - 0.025), (end, v + 0.025), (start, v + 0.025)], SHADE, 0.012)


def narrow_bay(wall, u):
    """A column of small windows between rows of deep joints."""
    courses(wall, u - 1.1, u + 1.1, 0.8, ATTIC - 0.7)
    pane(wall, u, 1.0, 1.05, 3.4, (1, 2))
    for sill, height in ((6.5, 1.9), (9.5, 1.3), (12.1, 1.3)):
        pane(wall, u, sill, 0.85, height, border=0.14)
    pane(wall, u, ATTIC + 0.75, 0.75, 1.1, border=0.12)


def plain_bays(wall, stops):
    """Balcony doors under a cornice, two rows of windows in flat frames, and the small ones of the attic."""
    for u in stops:
        pane(wall, u, 0.9, 2.3, 3.6, (2, 2), 0.1)
        pane(wall, u, NOBLE + 0.15, 1.55, 2.75, (2, 1), 0.28)
        ledge(wall, u - 1.25, u + 1.25, 8.95, 0.2, 0.32, PALE)
        pane(wall, u, 9.9, 1.55, 1.35, border=0.24)
        pane(wall, u, 12.35, 1.45, 1.25, border=0.22)
        pane(wall, u, ATTIC + 0.75, 1.05, 1.1, border=0.16)
    stone_balcony(wall, stops[0] - 1.4, stops[-1] + 1.4, stops)


def stone_balcony(wall, start, end, stops):
    box(wall, (start, -0.95, NOBLE - 0.25), (end, 0, NOBLE), PALE, underside=True)
    flat_balustrade(wall, start + 0.1, end - 0.1, -0.8, NOBLE, 0.95, 0.27, PALE)
    gaps = [(a + b) / 2 for a, b in zip(stops, stops[1:])]
    for u in (start + 0.3, *gaps, end - 0.3):
        corbel(wall, u, NOBLE - 0.25, 0.75, PALE, 0.5, 0.7)


def giant_bays(wall, stops, spacing):
    """Glass three storeys high between pairs of round columns."""
    start, end = stops[0] - spacing / 2, stops[-1] + spacing / 2
    panel(wall, [(start, NOBLE), (end, NOBLE), (end, ATTIC - 0.65), (start, ATTIC - 0.65)], SHADE, 0.01)
    for u in stops:
        pane(wall, u, 0.9, spacing * 0.52, 3.6, (1, 2), 0.1)
        pane(wall, u, NOBLE + 0.1, spacing * 0.5, ATTIC - 0.9 - NOBLE, (1, 1))
        pane(wall.at(0, -0.03), u, NOBLE + 0.1, spacing * 0.5, 2.5, (2, 2))
        pane(wall, u, ATTIC + 0.75, 0.85, 1.1, border=0.14)
    for i in range(len(stops) + 1):
        u = start + i * spacing
        for shift in ((-0.24, 0.24) if 0 < i < len(stops) else (0.24,) if i == 0 else (-0.24,)):
            column(wall, u + shift, -0.18, NOBLE, ATTIC - 0.6 - NOBLE, 0.21, PALE, 10)
    stone_balcony(wall, start - 0.3, end + 0.3, stops)


def long_front(wall, length):
    plain_bays(wall, (2.0, 4.9, 7.8))
    narrow_bay(wall, 10.35)
    plain_bays(wall, (12.9, 15.8, 18.7))
    narrow_bay(wall, 21.5)
    giant_bays(wall, (24.4, 27.3, 30.2), 2.9)
    narrow_bay(wall, 33.0)
    printed(wall, "Afundación", 15.1, 3.6, 0.26, WHITE, 0.09)
    terrace(wall, 0.2, length - 3.2)


def short_front(wall, length):
    narrow_bay(wall, 1.3)
    giant_bays(wall, (3.5, 5.5, 7.5), 2.0)
    pane(wall, 10.5, 0.9, 2.4, 3.6, (2, 1), 0.1)
    for sill, height in ((6.5, 1.9), (9.6, 1.4), (12.2, 1.3), (ATTIC + 0.75, 1.1)):
        pane(wall, 10.5, sill, 1.9, height)
    terrace(wall, 3.4, length)


def terrace(wall, start, end):
    """The balustrade of the roof, with the shrubs that grow behind it."""
    flat_balustrade(wall, start, end, 0.25, ROOF, 0.95, 0.36, PALE)
    greens = [srgb(tone) for tone in ("4c7a35", "3f6a2f", "5c8a40")]
    count = int((end - start) / 1.15)
    for i in range(count):
        size = 0.55 + 0.22 * sin(i * 2.3)
        ellipsoid(wall, (start + 0.6 + i * 1.15, 1.05, ROOF + 0.55 + size * 0.6), (0.75, 0.5, size), greens[i % 3], rings=4, sides=7)


def tower_face(wall, length, has_door):
    middle = length / 2
    courses(wall, 0.1, length - 0.1, 0.8, ATTIC - 0.7)
    if has_door:
        pane(wall, middle, 0.1, 1.9, 4.2, (2, 3), 0.28)
        box(wall, (middle - 1, -0.12, 2.95), (middle + 1, 0, 3.55), DARK, underside=True)
        printed(wall, "Afundación", middle - 0.82, 3.13, 0.24, WHITE, 0.13)
        pane(wall, middle, NOBLE + 0.15, 1.4, ATTIC - 1.3 - NOBLE, (1, 1), 0.25)
        pane(wall.at(0, -0.03), middle, NOBLE + 0.15, 1.4, 2.5, (2, 2))
        for level in (NOBLE, ATTIC):
            box(wall, (middle - 1.45, -0.85, level - 0.22), (middle + 1.45, 0, level), PALE, underside=True)
            flat_balustrade(wall, middle - 1.4, middle + 1.4, -0.72, level, 0.9, 0.27, PALE)
            for u in (middle - 1.1, middle + 1.1):
                corbel(wall, u, level - 0.22, 0.65, PALE, 0.35, 0.6)
        pane(wall, middle, ATTIC + 0.1, 1.15, 2.2, (2, 1), 0.2)
    else:
        for side in (0.35, length - 0.35):
            block(wall, rectangle(0.45, ATTIC - 0.8 - NOBLE, side, NOBLE), PALE, 0.08)


def tower_top(model):
    """Two eight-sided storeys, the upper one with the clock, and a balustrade around the statue."""
    turn = along(model, SITE.local(*STONE_RING[3]), SITE.local(*STONE_RING[4]))[0]
    plan = turn.at(1.8, 3.25)
    wide, half = 3.25, 1.8
    octagon = [(wide, half), (half, wide), (-half, wide), (-wide, half), (-wide, -half), (-half, -wide), (half, -wide), (wide, -half)]
    upper = grow(octagon, -0.2)
    for ring, low, high, color in (
        (octagon, ROOF, LANTERN, STONE), (grow(octagon, 0.3), LANTERN - 0.3, LANTERN, PALE), (grow(octagon, 0.15), LANTERN - 0.5, LANTERN - 0.3, STONE),
        (upper, LANTERN, CLOCK, STONE), (grow(upper, 0.12), LANTERN, LANTERN + 0.35, PALE), (grow(upper, 0.38), CLOCK - 0.3, CLOCK, PALE), (grow(upper, 0.2), CLOCK - 0.5, CLOCK - 0.3, STONE),
    ):
        prism(plan, ring, low, high, color, underside=True)
    for i in range(8):
        wall, length = along(plan, octagon[i], octagon[(i + 1) % 8])
        above, short = along(plan, upper[i], upper[(i + 1) % 8])
        for u in (0.22, length - 0.22):
            block(wall, rectangle(0.28, LANTERN - 1 - ROOF, u, ROOF + 0.4), PALE, 0.07)
        for u in (0.25, short - 0.25):
            block(above, rectangle(0.28, CLOCK - 1 - LANTERN, u, LANTERN + 0.45), PALE, 0.07)
        flat_balustrade(above, 0.05, short - 0.05, 0.05, CLOCK, TOP - CLOCK, 0.27, PALE)
        if i == FRONT:
            pane(wall, length / 2, ROOF + 1.1, 1.0, 1.0, border=0.42)
            block(wall, [(length / 2 - 0.85, ROOF + 2.65), (length / 2 + 0.85, ROOF + 2.65), (length / 2 + 0.3, ROOF + 3.15), (length / 2 - 0.3, ROOF + 3.15)], PALE, 0.14)
            clock(above.at(short / 2, 0, (LANTERN + CLOCK) / 2 + 0.05))
        elif i % 2 == 0:
            panel(wall, round_arch(0.8, 2.1, length / 2, ROOF + 0.9), DARK, 0.03)
    box(plan, (-0.9, -1.3, CLOCK), (0.9, 0.5, TOP + 0.9), PALE)


FRONT = 5
"""The side of the octagon that looks where the tower's door does."""


def clock(wall):
    """A square of pale green glass with bars for the hours."""
    size = 1.05
    panel(wall, rectangle(size * 2 + 0.24, size * 2 + 0.24, 0, -size - 0.12), PALE, 0.08)
    panel(wall, rectangle(size * 2, size * 2, 0, -size), srgb("8fc4c6"), 0.1)
    for i in range(12):
        a = i * pi / 6
        beam(wall, (0.72 * sin(a), -0.13, 0.72 * cos(a)), (0.94 * sin(a), -0.13, 0.94 * cos(a)), 0.08, WHITE)
    for hour, long in ((10 / 12 + 1 / 72, 0.55), (10 / 60, 0.76)):
        a = hour * 2 * pi
        beam(wall, (0, -0.15, 0), (long * sin(a), -0.15, long * cos(a)), 0.09, WHITE)
    panel(wall, circle(0.1, 10), WHITE, 0.2)


def glass_body(model):
    ring = anticlockwise(SITE.ring(GLASS_RING))
    base = anticlockwise(SITE.ring([(-156.9, 245.2), (-124.3, 254.9), (-121.2, 247), (-139.8, 216.6)]))
    prism(model, base, FOOT, GLASS_FOOT, STONE, lid=False)
    prism(model, ring, GLASS_FOOT, GLASS_TOP, SKY[0], underside=True)
    prism(model, grow(ring, 0.05), GLASS_FOOT - 0.12, GLASS_FOOT + 0.1, srgb("b8bdc0"), underside=True)
    prism(model, grow(ring, 0.05), GLASS_TOP - 0.1, GLASS_TOP + 0.15, srgb("b8bdc0"))
    prism(model, grow(ring, -3), GLASS_TOP, GLASS_TOP + 1.6, srgb("8b9196"))
    for a, b in ((GLASS_RING[0], GLASS_RING[1]), (GLASS_RING[3], GLASS_RING[0])):
        curtain(*along(model, SITE.local(*a), SITE.local(*b)))
    square, length = along(model, SITE.local(*GLASS_RING[0]), SITE.local(*GLASS_RING[1]))
    box(square, (length - 2.2, -0.12, FOOT), (length, 1.5, GLASS_TOP + 0.2), STONE)
    for a, b, signs in (((-156.9, 245.2), (-124.3, 254.9), True), ((-139.8, 216.6), (-156.9, 245.2), False)):
        shop_windows(*along(model, SITE.local(*a), SITE.local(*b)), signs)


def curtain(wall, length):
    """Panes of slightly different blues between thin bars."""
    columns, rows = round(length / 2.2), 11
    wide, high = length / columns, (GLASS_TOP - GLASS_FOOT) / rows
    for i in range(columns):
        for k in range(rows):
            tone = SKY[(i * 5 + k * 3 + (i * k) % 7) % 4]
            panel(wall, rectangle(wide - 0.06, high - 0.06, (i + 0.5) * wide, GLASS_FOOT + k * high + 0.03), tone, 0.03)
    panel(wall, rectangle(length, GLASS_TOP - GLASS_FOOT, length / 2, GLASS_FOOT), MULLION, 0.015)


def shop_windows(wall, length, has_signs):
    count = round(length / 4.6)
    for i in range(count):
        u = length * (i + 0.5) / count
        pane(wall, u, 0.1, 1.9, 5.3, (1, 2))
        if has_signs:
            box(wall, (u - 1, -0.14, 2.7), (u + 1, 0, 3.3), WHITE, underside=True)
            printed(wall, "ABANCA", u - 0.72, 2.87, 0.26, srgb("3a4f8f"), 0.15)
