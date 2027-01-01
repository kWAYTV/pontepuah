"""Casa do Concello: the 1880 city hall on Praza de España, white walls framed in granite under a clock."""
from math import cos, pi, sin

from shapes.masonry import balustrade, cornice, finial, string_course
from shapes.model import Model
from shapes.outlines import arc, circle, edges, rectangle, round_arch
from shapes.palette import GLASS, GRANITE, GRANITE_DARK, GRANITE_LIGHT, IRON, PLASTER, WOOD, srgb
from shapes.roofs import hip_roof
from shapes.solids import beam, box, lathe, loft
from shapes.walls import along, block, opening, panel, wall_frames, walls
from sites.site import Site, footprint

(PLAN,) = footprint("concello")
SITE = Site(x=-208, z=-114, references=["9180702NG2998S"], collision=[PLAN])

FLOOR, EAVES, PLINTH = 5.8, 11, 1.2
ZINC = srgb("9aa3a6")
DIAL = srgb("f3f0e6")
CENTER_WIDTH = 7.4


def build():
    hall = Model()
    ring = SITE.ring(PLAN)
    walls(hall, ring, EAVES, PLASTER)
    string_course(hall, ring, -1.5, PLINTH + 1.5, 0.2, GRANITE_DARK)
    string_course(hall, ring, FLOOR - 0.3, 0.6, 0.2)
    cornice(hall, ring, EAVES, 0.7, 0.6)
    front, width = along(hall, SITE.local(-224.6, -111.2), SITE.local(-202.8, -97.4))
    for wall, length in wall_frames(hall, ring):
        quoins(wall, length)
        is_front = abs(length - width) < 0.01 and wall.frame == front.frame
        spots = front_windows(length) if is_front else [length * (i + 0.5) / 6 for i in range(6)]
        windows(wall, spots)
    parapet(hall, ring)
    hip_roof(hall, ring, EAVES + 0.7, 2.6, 8, overhang=-1, color=ZINC)
    centerpiece(front.at(width / 2))
    return {"concello": hall}


def front_windows(length):
    return [u for i in range(3) for u in (2.3 + 2.95 * i, length - 2.3 - 2.95 * i)]


def quoins(wall, length):
    for u in (0.55, length - 0.55):
        block(wall, rectangle(1.1, EAVES - PLINTH, u, PLINTH), GRANITE, 0.12)


def windows(wall, spots):
    for u in spots:
        for sill in (1.75, FLOOR + 1.0):
            opening(wall, round_arch(1.15, 2.9, u, sill, sides=4), GRANITE_LIGHT, GLASS, border=0.32, reach=0.2)
            block(wall, rectangle(0.4, 0.5, u, sill + 2.95), GRANITE_LIGHT, 0.32)
            block(wall, rectangle(2, 0.2, u, sill - 0.55), GRANITE_LIGHT, 0.3)
            panel(wall, rectangle(1.8, 0.4, u, sill - 0.4), GRANITE, 0.14)


def parapet(hall, ring):
    for a, b in edges(ring[::-1]):
        balustrade(hall, a, b, EAVES + 0.7, height=1, spacing=0.75)
        finial(hall, *a, EAVES + 1.6, 2)


def centerpiece(front):
    """The granite bay with columns, balcony and clock. x = 0 is its middle."""
    half = CENTER_WIDTH / 2
    box(front, (-half, -0.6, -1.5), (half, 0.4, EAVES + 0.7), GRANITE)
    face = front.at(0, -0.6)
    opening(face, round_arch(2.2, 4.7, 0, 0.2), GRANITE_LIGHT, WOOD, border=0.4, reach=0.25)
    opening(face, round_arch(2, 3.3, 0, FLOOR + 1), GRANITE_LIGHT, GLASS, border=0.4, reach=0.25)
    for u in (-3.05, -1.95, 1.95, 3.05):
        column(face.at(u, -0.55), 0.9, FLOOR - 1.1)
        column(face.at(u, -0.35), FLOOR + 0.5, EAVES - FLOOR - 0.6)
    box(face, (-half, -1.1, FLOOR - 0.3), (half, 0, FLOOR + 0.2), GRANITE_LIGHT, underside=True)
    balustrade(face, (-half, -1), (half, -1), FLOOR + 0.2, height=1, spacing=0.45)
    box(face, (-half - 0.2, -0.8, EAVES - 0.1), (half + 0.2, 0, EAVES + 0.7), GRANITE_LIGHT, underside=True)
    box(face, (-half, -0.4, EAVES + 0.7), (half, 0.5, EAVES + 1.9), GRANITE)
    panel(face.at(0, -0.4), rectangle(5.4, 0.55, 0, EAVES + 1.05), GRANITE_DARK)
    clock(face.at(0, 0, EAVES + 1.9))
    for u in (-half + 0.3, half - 0.3):
        finial(face, u, 0, EAVES + 1.9, 1.7)


def column(at, bottom, height):
    box(at, (-0.36, -0.36, bottom - 0.9), (0.36, 0.36, bottom), GRANITE_LIGHT)
    lathe(at.at(z=bottom), [(0.3, 0), (0.25, 0.15), (0.22, height - 0.4), (0.36, height - 0.15), (0.36, height)], 8, GRANITE_LIGHT)


def clock(top):
    outline = [(-2.5, 0), (2.5, 0), (2.1, 0.6), (1.6, 0.9), *arc(1.5, 10, 0, pi, 0, 1.6), (-1.6, 0.9), (-2.1, 0.6)]
    loft(top, [[(u, 0.4, v) for u, v in outline], [(u, -0.4, v) for u, v in outline]], GRANITE, start_cap=True, end_cap=True)
    face = top.at(0, -0.4)
    opening(face, circle(0.95, 16, 0, 1.6), GRANITE_LIGHT, DIAL, border=0.28, reach=0.15)
    for angle, length in ((55, 0.75), (150, 0.55)):
        tip = (length * cos(angle * pi / 180), -0.08, 1.6 + length * sin(angle * pi / 180))
        beam(face, (0, -0.08, 1.6), tip, 0.09, IRON)
    finial(top, 0, 0, 3.05, 1.3)
