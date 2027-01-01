"""Igrexa de San Bartolomeu: a Jesuit baroque church with a columned facade between two bell towers."""
from math import pi

from shapes.domes import dome, lantern
from shapes.masonry import belfry, cornice, finial, iron_cross
from shapes.model import Model
from shapes.outlines import circle, rectangle, round_arch
from shapes.palette import GLASS, GRANITE, GRANITE_DARK, GRANITE_LIGHT, OPENING, WOOD
from shapes.roofs import gable_roof, lean_to_roof
from shapes.solids import box, ellipsoid, lathe, loft, prism
from shapes.walls import along, block, opening, walls
from sites.site import Site, footprint

(PLAN,) = footprint("san-bartolomeu")
SITE = Site(x=154, z=-241, references=["9581403NG2998S"], collision=[PLAN])

WIDTH, LENGTH = 21, 41.4
TOWER = 4.9
LOWER, UPPER = 10.2, 16.2
AISLE_TOP, NAVE_TOP = 9, 14
NAVE = (5, 16)
CROSSING = 29


def build():
    church = Model()
    front, _ = along(church, SITE.local(142.5, -220.4), SITE.local(163.5, -220))
    body(front)
    crossing(front)
    facade(front)
    for middle in (TOWER / 2, WIDTH - TOWER / 2):
        tower(front.at(middle, TOWER / 2))
    return {"san-bartolomeu": church}


def body(front):
    walls(front, [(0, 1), (WIDTH, 1), (WIDTH + 1, LENGTH), (1, LENGTH)], AISLE_TOP, GRANITE)
    left, right = NAVE
    box(front, (left, 1, AISLE_TOP), (right, LENGTH, NAVE_TOP), GRANITE)
    gable_roof(front.at((left + right) / 2, 1, 0, 90), LENGTH - 1, right - left, NAVE_TOP, NAVE_TOP + 3)
    length = LENGTH - TOWER
    lean_to_roof(front.at(left, LENGTH, 0, -90), length, AISLE_TOP, 11.5, left - 0.5)
    lean_to_roof(front.at(right, TOWER, 0, 90), length, AISLE_TOP, 11.5, left + 0.5)
    for i in range(6):
        y = 8 + 6 * i
        for side in (front.at(0.5, y, 0, -90), front.at(WIDTH + 0.5, y, 0, 90)):
            opening(side, rectangle(1.2, 2.2, 0, 5), GRANITE_LIGHT, GLASS, reach=0.7)
        for side in (front.at(left, y, 0, -90), front.at(right, y, 0, 90)):
            opening(side, rectangle(1.2, 1.4, 0, 12), GRANITE_LIGHT, GLASS)


def crossing(front):
    left, right = NAVE
    middle = front.at((left + right) / 2, CROSSING)
    box(middle, (-6, -6, NAVE_TOP - 3), (6, 6, 17.4), GRANITE)
    cornice(middle, rectangle(12, 12, 0, -6), 17.4, 0.5, 0.4)
    lathe(middle, [(5.4, 17.9), (5.4, 19.6), (5.8, 19.7), (5.8, 20.1), (5.2, 20.1)], 8, GRANITE_LIGHT, start=pi / 8)
    dome(middle.at(0, 0, 20.1), 5.2, 3.4, 8)
    lantern(middle.at(0, 0, 23.3), 1.1, 3.8)


def facade(front):
    box(front, (0, 0, -1.5), (WIDTH, 1.2, LOWER), GRANITE)
    box(front, (TOWER, 0.3, LOWER), (WIDTH - TOWER, 1.2, UPPER), GRANITE)
    box(front, (0, -0.9, -1.5), (WIDTH, 0, 1.3), GRANITE_DARK)
    columns(front)
    box(front, (-0.2, -1.1, LOWER), (WIDTH + 0.2, 1.4, LOWER + 0.5), GRANITE_LIGHT, underside=True)
    box(front, (-0.4, -1.4, LOWER + 0.5), (WIDTH + 0.4, 1.6, LOWER + 0.8), GRANITE_LIGHT, underside=True)
    box(front, (TOWER - 0.2, -0.4, UPPER), (WIDTH - TOWER + 0.2, 1.4, UPPER + 0.5), GRANITE_LIGHT, underside=True)
    entrance(front)
    gable(front)


def columns(front):
    for u in (0.8, 4.2, 5.6, 8.0, 13.0, 15.4, 16.8, 20.2):
        at = front.at(u, -0.55, 1.3)
        profile = [(0.5, 0), (0.5, 0.25), (0.4, 0.35), (0.34, 7.7), (0.55, 8.3), (0.55, 8.9)]
        lathe(at, profile, 10, GRANITE_LIGHT)
    for u in (5.6, 8.0, 13.0, 15.4):
        block(front.at(0, 0.3), rectangle(0.8, UPPER - LOWER - 0.8, u, LOWER + 0.8), GRANITE_LIGHT, 0.35)


def entrance(front):
    middle = WIDTH / 2
    box(front, (middle - 1.6, -0.95, -1.5), (middle + 1.6, 0, 1.31), GRANITE)
    opening(front.at(0, -0.96), rectangle(2.2, 1.2, middle, 0.1), GRANITE_LIGHT, WOOD, border=0.2, reach=0.1)
    opening(front, rectangle(2.2, 4, middle, 1.3), GRANITE_LIGHT, WOOD, border=0.4, reach=0.35)
    block(front, [(middle - 1.9, 5.9), (middle + 1.9, 5.9), (middle, 6.8)], GRANITE_LIGHT, 0.5)
    for u in (2.5, 6.8, 14.2, 18.5):
        opening(front, rectangle(1, 1.9, u, 3), GRANITE_LIGHT, GLASS)
        opening(front, round_arch(1, 2.1, u, 6.8), GRANITE_LIGHT, OPENING)
    opening(front, round_arch(1, 2.2, middle, 7.2), GRANITE_LIGHT, OPENING)
    ellipsoid(front, (middle, -0.12, 8), (0.28, 0.18, 0.75), GRANITE_LIGHT, rings=5, sides=7)
    upper = front.at(0, 0.3)
    opening(upper, rectangle(2, 2.6, middle, 12), GRANITE_LIGHT, GLASS, border=0.35, reach=0.3)
    for u in (6.8, 14.2):
        opening(upper, round_arch(1, 2.2, u, 12), GRANITE_LIGHT, OPENING)


def gable(front):
    """The curved pediment with the royal arms."""
    middle, base = WIDTH / 2, UPPER + 0.5
    outline = [(-5.6, 0), (5.6, 0), (5.2, 1.0), (3.4, 1.5), (2.4, 2.9), (1.2, 3.6), (0, 3.8)]
    outline += [(-u, v) for u, v in reversed(outline[2:-1])]
    points = [(middle + u, base + v) for u, v in outline]
    loft(front, [[(u, 0.9, v) for u, v in points], [(u, 0.1, v) for u, v in points]], GRANITE, start_cap=True, end_cap=True)
    arms = circle(1.1, 12, middle, base + 1.7)
    block(front.at(0, 0.1), arms, GRANITE_LIGHT, 0.3)
    for u in (-5.3, -3.2, 3.2, 5.3):
        finial(front, middle + u, 0.5, base + (1 if abs(u) > 4 else 1.7), 1.5)
    finial(front, middle, 0.5, base + 3.7, 1.4)
    iron_cross(front, middle, 0.5, base + 5, 1.2)


def tower(middle):
    half = TOWER / 2
    prism(middle, rectangle(TOWER, TOWER, 0, -half), AISLE_TOP, UPPER - 0.4, GRANITE)
    cornice(middle, rectangle(TOWER, TOWER, 0, -half), UPPER - 0.4, 0.5, 0.45)
    for turn in (0, 90, 180, 270):
        opening(middle.at(turn=turn).at(0, -half), rectangle(1.1, 2, 0, 12), GRANITE_LIGHT, GLASS)
    belfry(middle, half - 0.35, UPPER + 0.1, 4.6)
    top = middle.at(0, 0, UPPER + 5.15)
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        finial(top, x * 1.9, y * 1.9, 0, 1.3)
    dome(top, 1.95, 1.9, 8, GRANITE_LIGHT, steps=4)
    lathe(top.at(0, 0, 1.8), [(0.55, 0), (0.55, 0.9), (0.75, 1), (0.2, 1.5), (0, 1.9)], 6, GRANITE_LIGHT)
    iron_cross(top, 0, 0, 3.6, 1.2)
