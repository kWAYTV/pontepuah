"""Basílica de Santa María a Maior: a plateresque west front like a carved altarpiece, crested walls and a square tower."""

from shapes.masonry import buttress, cornice, cresting, finial, pinnacle, stone_cross
from shapes.model import Model
from shapes.outlines import circle, rectangle, round_arch
from shapes.palette import GLASS, GRANITE, GRANITE_DARK, GRANITE_LIGHT, OPENING, WOOD
from shapes.roofs import gable_roof, lean_to_roof, tent_roof
from shapes.solids import box, ellipsoid, lathe, loft
from shapes.walls import along, block, opening, pierced_wall, wall_frames, walls
from sites.site import Site, footprint

CHURCH, TOWER = footprint("santa-maria")
SITE = Site(x=-265, z=-312, references=["9182101NG2998S"], collision=[CHURCH, TOWER])

# Plan in metres from the north-west corner: x towards the south along the front, y towards the apse.
NAVE = (0.3, 16.2)
NAVE_END = 33.8
CHANCEL = [(0.3, 33.8), (0.3, 38.7), (6.9, 38.6), (14.1, 39.4), (16.1, 37.3), (16.1, 33.8)]
NAVE_TOP, CHAPEL_TOP, CHANCEL_TOP, TOWER_TOP = 13, 7.5, 15.5, 22
ALTARPIECE = (4, 13.6)
ALTARPIECE_TOP = 16.5


def build():
    church = Model()
    front, _ = along(church, SITE.local(-279.3, -330.1), SITE.local(-287, -310.8))
    nave(front)
    chapels(front)
    chancel(front)
    altarpiece(front)
    tower(front)
    return {"santa-maria": church}


def nave(front):
    left, right = NAVE
    walls(front, [(left, 0), (right, 0), (right, NAVE_END), (left, NAVE_END)], NAVE_TOP, GRANITE)
    gable_roof(front.at((left + right) / 2, 0.8, 0, 90), NAVE_END - 0.8, right - left - 1.2, NAVE_TOP, NAVE_TOP + 2.6, overhang=0)
    for wall in (front.at(left, NAVE_END, 0, -90), front.at(right, 0, 0, 90)):
        cresting(wall, (0, 0), (NAVE_END, 0), NAVE_TOP, height=1.1, spacing=0.8)
        for i in range(4):
            u = 4.5 + 8.3 * i
            opening(wall, round_arch(1.4, 3.2, u, 8.8), GRANITE_LIGHT, GLASS)
            box(wall, (u + 3.7, -0.5, CHAPEL_TOP), (u + 4.5, 0, NAVE_TOP), GRANITE)
            pinnacle(wall, u + 4.1, -0.2, NAVE_TOP, 3, 0.6)


def chapels(front):
    """The low side aisles and chapels that wrap the nave."""
    south = [(16.2, 17.2), (26.4, 17.2), (26.5, 33.8), (16.2, 33.8)]
    walls(front, south, CHAPEL_TOP, GRANITE)
    lean_to_roof(front.at(16.2, 17.2, 0, 90), 16.6, CHAPEL_TOP, 10.4, 10.2)
    walls(front, [(16.2, 0), (20.8, 0), (22.2, 17.2), (16.2, 17.2)], 8.6, GRANITE)
    lean_to_roof(front.at(16.2, 0, 0, 90), 17.2, 8.6, 10.6, 5.2)
    walls(front, [(-2.2, 17.1), (0.3, 17.1), (0.3, 34.3), (-2.4, 34.3)], 6.8, GRANITE)
    lean_to_roof(front.at(0.3, 34.3, 0, -90), 17.2, 6.8, 8.2, 2.6)
    for i in range(3):
        side = front.at(26.45, 19.5 + 5.7 * i, 0, 90)
        opening(side, round_arch(0.7, 2.6, 0, 2.8), GRANITE_LIGHT, GLASS)
        buttress(side, 2.8, 1, 0.9, 6.6)


def chancel(front):
    walls(front, CHANCEL, CHANCEL_TOP, GRANITE)
    band = CHANCEL[1:-1]
    for a, b in zip(band, band[1:]):
        wall, length = along(front, b, a)
        box(wall, (0, -0.25, 7.6), (length, 0, 8), GRANITE_LIGHT, underside=True)
        box(wall, (0, -0.3, CHANCEL_TOP - 0.4), (length, 0.2, CHANCEL_TOP), GRANITE_LIGHT, underside=True)
        cresting(wall, (0, 0), (length, 0), CHANCEL_TOP, height=1.2, spacing=0.7)
        if length > 5:
            opening(wall, round_arch(1.6, 3.8, length / 2, 9.2), GRANITE_LIGHT, GLASS, border=0.35)
    for x, y in CHANCEL:
        lathe(front.at(x, y), [(0.75, -1.5), (0.75, 7.8), (0.6, 8.2), (0.6, CHANCEL_TOP + 0.3), (0, CHANCEL_TOP + 0.4)], 6, GRANITE)
        pinnacle(front, x, y, CHANCEL_TOP, 4.2, 0.75)
    tent_roof(front, CHANCEL, CHANCEL_TOP, 2, overhang=-0.4)


def altarpiece(front):
    """The west front: tiers of saints between columns, a rose window and a stone crest."""
    left, right = ALTARPIECE
    middle = (left + right) / 2
    box(front, (left, -0.9, -1.5), (right, 0.8, ALTARPIECE_TOP), GRANITE)
    for u in (left, right):
        turret(front.at(u, -0.7))
    face = front.at(0, -0.9)
    for level in (5.2, 9, 12.6, ALTARPIECE_TOP - 0.45):
        box(face, (left, -0.35, level), (right, 0, level + 0.4), GRANITE_LIGHT, underside=True)
    portal(face, middle)
    saints(face, middle)
    opening(face, circle(1.15, 14, middle, 10.95), GRANITE_LIGHT, GLASS, border=0.4, reach=0.35)
    crest(front, middle)
    for u in (1.9, 15):
        opening(front, round_arch(1, 3, u, 5), GRANITE_LIGHT, GLASS)


def turret(at):
    lathe(at, [(1, -1.5), (1, 5.2), (1.15, 5.4), (0.9, 5.8), (0.9, 12.6), (1.05, 12.8), (0.85, 13.2), (0.85, ALTARPIECE_TOP), (0, ALTARPIECE_TOP)], 8, GRANITE)
    pinnacle(at, 0, 0, ALTARPIECE_TOP, 4, 0.8)


def portal(face, middle):
    opening(face, round_arch(2.3, 4, middle, 0), GRANITE_LIGHT, WOOD, border=0.55, reach=0.35)
    for u in (-3.4, -2.2, 2.2, 3.4):
        lathe(face.at(middle + u, -0.3), [(0.36, 0), (0.36, 0.9), (0.22, 1.1), (0.26, 2.4), (0.2, 4.4), (0.36, 4.9), (0.36, 5.2)], 7, GRANITE_LIGHT)


def saints(face, middle):
    tiers = [(5.65, 3.2, (-3.3, -1.1, 1.1, 3.3)), (9.45, 3, (-3.3, 3.3)), (13.05, 2.9, (-3.3, -1.1, 1.1, 3.3))]
    for sill, height, spots in tiers:
        for u in spots:
            opening(face, round_arch(1.1, height * 0.86, middle + u, sill + 0.15, sides=6), GRANITE_LIGHT, OPENING, border=0.2, reach=0.25)
            ellipsoid(face, (middle + u, -0.1, sill + 1.15), (0.3, 0.2, 0.9), GRANITE_LIGHT, rings=5, sides=6)
        for u in (-2.2, 2.2):
            lathe(face.at(middle + u, -0.18, sill), [(0.24, 0), (0.17, 0.3), (0.17, height - 0.3), (0.26, height)], 6, GRANITE_LIGHT)
    block(face, rectangle(0.35, 2.9, middle, 13.05), GRANITE_LIGHT, 0.3)


def crest(front, middle):
    left, right = ALTARPIECE
    outline = [(left + 0.9, 0), (right - 0.9, 0), (right - 1.3, 0.9), (middle + 1.7, 1.3), (middle + 1.2, 2.8), (middle, 3.6)]
    outline += [(2 * middle - u, v) for u, v in reversed(outline[2:-1])]
    slab = [[(u, y, ALTARPIECE_TOP + v) for u, v in outline] for y in (0.3, -0.5)]
    loft(front, slab, GRANITE, start_cap=True, end_cap=True)
    cresting(front, (left + 1, -0.4), (middle - 1.8, -0.4), ALTARPIECE_TOP + 0.9, height=1.3, spacing=0.6)
    cresting(front, (middle + 1.8, -0.4), (right - 1, -0.4), ALTARPIECE_TOP + 0.9, height=1.3, spacing=0.6)
    opening(front.at(0, -0.5), round_arch(1.1, 2.1, middle, ALTARPIECE_TOP + 0.6), GRANITE_LIGHT)
    stone_cross(front, middle, -0.1, ALTARPIECE_TOP + 3.5, 2)


def tower(front):
    plan = [(20.8, -1.9), (28.2, -2.1), (28.6, 7.6), (26.7, 7.8), (25.3, 10.2), (21, 10.1)]
    walls(front, plan, TOWER_TOP, GRANITE)
    for level in (7.5, 14.8):
        cornice(front, plan, level, 0.4, 0.3)
    cornice(front, plan, TOWER_TOP, 0.6, 0.45)
    stair = front.at(26.3, 7.6)
    lathe(stair, [(2.4, -1.5), (2.4, TOWER_TOP + 1.2), (2.65, TOWER_TOP + 1.4), (2.65, TOWER_TOP + 1.8), (0, TOWER_TOP + 2.2)], 10, GRANITE)
    for wall, length in wall_frames(front, plan):
        if length > 5:
            opening(wall, rectangle(1, 1.8, length / 2, 10.4), GRANITE_LIGHT)
            opening(wall, rectangle(0.9, 1.6, length / 2, 17.6), GRANITE_LIGHT)
    bell_gable(front.at(20.9, -1.7, TOWER_TOP + 0.6))


def bell_gable(base):
    """The pierced wall that holds the bells, over the west side of the tower."""
    for u in (0, 3.6):
        pierced_wall(base.at(u), 3.6, 0, 4.6, 0.9, round_arch(1.7, 3.6, 1.8, 0.4), GRANITE)
        lathe(base.at(u + 1.8, 0.45, 1.5), [(0.55, 0), (0.35, 0.7), (0, 1.1)], 6, GRANITE_DARK)
    box(base, (-0.2, -0.2, 4.6), (7.4, 1.1, 4.95), GRANITE_LIGHT, underside=True)
    pierced_wall(base.at(1.9, 0, 4.95), 3.4, 0, 2.4, 0.9, round_arch(1.1, 1.8, 1.7, 0.2), GRANITE)
    tip = [(1.9, 7.35), (5.3, 7.35), (3.6, 9)]
    loft(base, [[(u, 0.9, v) for u, v in tip], [(u, 0, v) for u, v in tip]], GRANITE_LIGHT, start_cap=True, end_cap=True)
    for u in (0.4, 6.8):
        finial(base, u, 0.45, 4.95, 1.8)
    stone_cross(base, 3.6, 0.45, 8.7, 1.6)
