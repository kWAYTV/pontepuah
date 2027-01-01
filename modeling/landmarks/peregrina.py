"""Santuario da Virxe Peregrina: a scallop-shaped chapel behind a tall convex facade with twin towers."""
from math import cos, pi, radians, sin

from shapes.domes import dome, lantern
from shapes.masonry import balustrade, belfry, cornice, finial, iron_cross
from shapes.model import Model
from shapes.outlines import circle, edges, rectangle, round_arch
from shapes.palette import GLASS, GRANITE, GRANITE_LIGHT, OPENING, PLASTER, WOOD
from shapes.roofs import tent_roof
from shapes.shell import scallop
from shapes.solids import box, ellipsoid, lathe, prism
from shapes.walls import around, block, opening, panel, wall_frames, walls
from sites.site import Site, footprint

CHOIR, NAVE, FACADE = footprint("peregrina")
SITE = Site(x=59, z=21, references=["9478301NG2997N"])

ROTUNDA, ROTUNDA_RADIUS, ROTUNDA_TOP = (0.1, 0.1), 7.75, 17.5
CURVE, CURVE_RADIUS, FRONT = (-0.1, 0), 11.15, 187.5
FIRST_CORNICE, SECOND_CORNICE = 13.8, 19.8
CHOIR_TOP = 12
TOWER_ANGLE = 30
FOUNTAIN_BACK = (45.5, 22.8)
FOUNTAIN = [(43.8, 20.3), (45.9, 20), (46.6, 25.2), (44.5, 25.5)]
SITE.collision = [CHOIR, NAVE, FACADE, FOUNTAIN]


def build():
    chapel = Model()
    rotunda(chapel)
    choir(chapel)
    facade(chapel)
    for side in (-1, 1):
        tower(chapel, FRONT + side * TOWER_ANGLE)
    steps(chapel)
    fountain(chapel)
    return {"peregrina": chapel}


def rotunda(chapel):
    ring = circle(ROTUNDA_RADIUS, 24, *ROTUNDA)
    walls(chapel, ring, ROTUNDA_TOP, GRANITE)
    for i, (wall, length) in enumerate(wall_frames(chapel, ring)):
        for bottom, top in ((1.6, 8.4), (9.2, 15.9)):
            panel(wall, rectangle(length - 0.42, top - bottom, length / 2, bottom), PLASTER)
        if i % 4 == 2:
            opening(wall, rectangle(1.1, 1.7, length / 2, 12.6), GRANITE_LIGHT, reach=0.2)
    cornice(chapel, ring, ROTUNDA_TOP, 0.6, 0.55)
    rail = circle(ROTUNDA_RADIUS + 0.25, 24, *ROTUNDA)
    for i, (a, b) in enumerate(edges(rail)):
        balustrade(chapel, a, b, ROTUNDA_TOP + 0.6, height=1.1, spacing=0.7)
        if i % 2 == 0:
            finial(chapel, *a, ROTUNDA_TOP + 1.4, 1.7)
    crown = chapel.at(*ROTUNDA, ROTUNDA_TOP + 0.6)
    lathe(crown, [(5.4, 0), (5.4, 1.3), (5.7, 1.4), (5.7, 1.7), (5.2, 1.7)], 16, GRANITE)
    dome(crown.at(0, 0, 1.7), 5.2, 2.6)
    lantern(crown.at(0, 0, 4.1), 1.35, 5.2)


def choir(chapel):
    ring = SITE.ring(CHOIR)
    walls(chapel, ring, CHOIR_TOP, GRANITE)
    for wall, length in wall_frames(chapel, ring):
        if length > 1.5:
            panel(wall, rectangle(length - 0.6, 4.4, length / 2, 1.4), PLASTER)
            panel(wall, rectangle(length - 0.6, 4.4, length / 2, 6.8), PLASTER)
        if length > 3.5:
            opening(wall, rectangle(1.1, 1.6, length / 2, 8.2), GRANITE_LIGHT)
    outside = SITE.ring(point for point in CHOIR if point[0] >= 68 or not 14.6 < point[1] < 26.3)
    cornice(chapel, outside, CHOIR_TOP, 0.45, 0.4)
    tent_roof(chapel, outside, CHOIR_TOP + 0.45, 3, apex=(6, 0.3))


def curve(radius, low, high, sides):
    """Points along the facade's curve, as angles from its middle."""
    turns = [radians(FRONT + low + (high - low) * i / sides) for i in range(sides + 1)]
    return [(CURVE[0] + radius * cos(t), CURVE[1] + radius * sin(t)) for t in turns]


def facade(chapel):
    lower = SITE.ring(FACADE)
    walls(chapel, lower, FIRST_CORNICE, GRANITE)
    front = [*curve(CURVE_RADIUS, -41, 41, 14), *reversed(curve(7.4, -40, 40, 4))]
    cornice(chapel, front, FIRST_CORNICE, 0.7, 0.6)
    upper = [*curve(CURVE_RADIUS - 0.45, -38, 38, 12), *reversed(curve(7.6, -37, 37, 4))]
    prism(chapel, upper, FIRST_CORNICE + 0.7, SECOND_CORNICE, GRANITE)
    cornice(chapel, upper, SECOND_CORNICE, 0.6, 0.5)
    pilasters(chapel)
    entrance(chapel)
    pediment(chapel)


def pilasters(chapel):
    for angle in (-37, -24, -11, 11, 24, 37):
        wall = around(chapel, CURVE, CURVE_RADIUS, FRONT + angle)
        block(wall, rectangle(1.3, 1.6, 0, 0), GRANITE_LIGHT, 0.5)
        block(wall, rectangle(0.9, FIRST_CORNICE - 2.3, 0, 1.6), GRANITE_LIGHT, 0.35)
        block(wall, rectangle(1.15, 0.7, 0, FIRST_CORNICE - 0.7), GRANITE_LIGHT, 0.5)
        high = around(chapel, CURVE, CURVE_RADIUS - 0.45, FRONT + angle)
        block(high, rectangle(0.75, SECOND_CORNICE - FIRST_CORNICE - 0.7, 0, FIRST_CORNICE + 0.7), GRANITE_LIGHT, 0.35)


def entrance(chapel):
    door = around(chapel, CURVE, CURVE_RADIUS, FRONT)
    opening(door, round_arch(2, 4.2, 0, 0.3), GRANITE_LIGHT, WOOD, border=0.4, reach=0.4)
    block(door, rectangle(3.4, 0.35, 0, 5.1), GRANITE_LIGHT, 0.6)
    opening(door, rectangle(1.5, 2, 0, 7), GRANITE_LIGHT, GLASS, reach=0.3)
    for angle in (-17.5, 17.5):
        side = around(chapel, CURVE, CURVE_RADIUS, FRONT + angle)
        opening(side, rectangle(0.9, 1.3, 0, 7.4), GRANITE_LIGHT, GLASS)
        opening(side, round_arch(0.9, 1.9, 0, 3), GRANITE_LIGHT)
    for angle in (-17.5, 0, 17.5):
        niche(around(chapel, CURVE, CURVE_RADIUS - 0.45, FRONT + angle, FIRST_CORNICE + 1.6))


def niche(wall):
    """A saint standing in a shell-headed recess."""
    opening(wall, round_arch(1.1, 2.7), GRANITE_LIGHT, OPENING, border=0.28, reach=0.28)
    ellipsoid(wall, (0, -0.12, 0.95), (0.3, 0.18, 0.85), GRANITE_LIGHT, rings=5, sides=7)
    ellipsoid(wall, (0, -0.14, 1.95), (0.17, 0.16, 0.2), GRANITE_LIGHT, rings=4, sides=6)


def pediment(chapel):
    base = SECOND_CORNICE + 0.6
    steps = [(-19, 0.7), (-13, 1.9), (-6.5, 2.9), (0, 3.3), (6.5, 2.9), (13, 1.9), (19, 0.7)]
    for (low, rise_low), (high, rise_high) in zip(steps, steps[1:]):
        near, far = curve(CURVE_RADIUS - 0.5, low, high, 1), curve(CURVE_RADIUS - 1.4, low, high, 1)
        tops = (base + rise_low, base + rise_high)
        front = [(*near[0], base), (*near[1], base), (*near[1], tops[1]), (*near[0], tops[0])]
        back = [(*far[1], base), (*far[0], base), (*far[0], tops[0]), (*far[1], tops[1])]
        lid = [front[3], front[2], back[3], back[2]]
        chapel.face(front, GRANITE)
        chapel.face(back, GRANITE)
        chapel.face(lid, GRANITE_LIGHT)
    middle = around(chapel, CURVE, CURVE_RADIUS - 0.5, FRONT, base)
    ellipsoid(middle, (0, 0.4, 4.3), (0.42, 0.36, 1), GRANITE_LIGHT, rings=5, sides=8)
    ellipsoid(middle, (0, 0.4, 5.45), (0.24, 0.24, 0.27), GRANITE_LIGHT, rings=4, sides=6)
    for angle in (-15, 15):
        finial(chapel, *curve(CURVE_RADIUS - 0.95, angle, angle, 1)[0], base + 1.3, 1.6)


def tower(chapel, angle):
    middle = (CURVE[0] + 9.1 * cos(radians(angle)), CURVE[1] + 9.1 * sin(radians(angle)))
    shaft = chapel.at(*middle, 0, angle + 90)
    half = 1.75
    box(shaft, (-half, -half, FIRST_CORNICE), (half, half, SECOND_CORNICE + 0.6), GRANITE)
    belfry(shaft, half - 0.1, SECOND_CORNICE + 0.6, 4.4)
    top = shaft.at(0, 0, SECOND_CORNICE + 5.45)
    for x, y in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        finial(top, x * 1.6, y * 1.6, 0, 1.3)
    lathe(top, [(1.35, 0), (1.3, 1.3), (1.55, 1.4), (1.55, 1.6), (1.3, 1.6)], 8, GRANITE, start=pi / 8)
    dome(top.at(0, 0, 1.6), 1.3, 1.5, 8, GRANITE_LIGHT, steps=4)
    lathe(top.at(0, 0, 3), [(0.4, 0), (0.4, 0.7), (0.55, 0.8), (0.15, 1.2), (0, 1.5)], 6, GRANITE_LIGHT)
    iron_cross(top, 0, 0, 4.4, 1.3)


def steps(chapel):
    for i in range(3):
        ring = [*curve(CURVE_RADIUS + 1.8 - 0.45 * i, -22, 22, 8), CURVE]
        prism(chapel, ring, -1.5, 0.15 * (i + 1), GRANITE_LIGHT)


def fountain(chapel):
    """The scallop fountain that stands in front of the door."""
    wall = chapel.at(*SITE.local(*FOUNTAIN_BACK), 0, FRONT + 90)
    box(wall, (-2.7, 0, -1.5), (2.7, 0.5, 1.5), GRANITE)
    box(wall, (-2.9, -0.1, 1.5), (2.9, 0.6, 1.72), GRANITE_LIGHT, underside=True)
    for u in (-2.6, 2.6):
        finial(wall, u, 0.25, 1.72, 1)
    scallop(wall.at(0, 0, 0.55), 0.95, GRANITE_LIGHT)
    basin = wall.at(0, -0.1, 0)
    lathe(basin, [(1.5, -0.5), (1.6, 0.45), (1.4, 0.45), (1.4, 0.3), (0, 0.3)], 12, GRANITE_LIGHT)
