"""The stone walls that hold up the esplanade of the Recinto Feiral above the park, the ramps and the lower car parks."""
from math import ceil, hypot
from random import Random

from shapes.outlines import signed_area
from shapes.palette import srgb
from shapes.walls import along
from sites.corridor import corridor
from sites.walkway import Walkway

# Lines in game coordinates with the height of the coping, metres above the sea. The held ground is on the left.
WALLS = [
    [(376, -642.4, 9), (338.3, -661.5, 9.9), (326, -632, 9.2), (318.5, -614, 7.6), (312, -598.5, 5.9)],
    [(340.3, -642, 9.6), (328, -616, 9.2), (318, -595, 8.9), (312.5, -584, 8.6)],
    [(376, -642.4, 9), (367.3, -631.4, 9)],
    [(320.5, -547.6, 8.3), (345, -536.5, 8.6), (372, -523.5, 8.8), (400, -509.5, 9)],
    [(341, -524.4, 5.9), (375, -506, 7.7), (405, -490.5, 8.9), (436, -474.5, 9.8), (460, -470, 10.3), (483.5, -466, 10.7), (484.6, -455.6, 10.8), (501.7, -454.2, 11)],
]
# The way down from the yard behind the hall to the avenue: pairs of points on the outer and the inner edge.
RAMP = [((338.3, -661.5, 9), (352, -636, 9)), ((330.5, -643, 8.95), (340.3, -642, 8.95)), ((326, -632, 8.3), (335.8, -632.5, 8.3)), ((318.5, -614, 6.8), (327.2, -614.3, 6.8)), ((312, -598.5, 5.3), (319.7, -598.7, 5.3))]
YARD = [(338.3, -661.5, 9), (352, -636, 9), (367.3, -631.4, 9), (376, -642.4, 9)]
HALF = 0.4
FOOT = 1.5
STONES = [srgb("8d8271"), srgb("7f7566"), srgb("99907f"), srgb("746c60")]
PAVING = srgb("96837a")
LEDGE = srgb("a59b89")
SHADOW = srgb("554e45")
COURSE = 0.58


def solids():
    return [ring for line in WALLS for ring in corridor([(x, z) for x, z, _ in line], HALF)]


def walkways(site, ground):
    walkway = Walkway(site, lambda x, z: (x, z), -ground.foot)
    for ring in paving():
        walkway.floor(*ring)


def paving():
    ramp = [(a, b, d, c) for (a, b), (c, d) in zip(RAMP, RAMP[1:])]
    return [*ramp, YARD]


def draw(model, site):
    chance = Random(4)
    for ring in paving():
        points = [(*site.local(x, z), height) for x, z, height in ring]
        model.face(points if signed_area([(x, y) for x, y, _ in points]) > 0 else points[::-1], PAVING)
    for line in WALLS:
        for (x0, z0, h0), (x1, z1, h1) in zip(line, line[1:]):
            start, end = site.local(x0, z0), site.local(x1, z1)
            length = hypot(end[0] - start[0], end[1] - start[1])
            dx, dy = (end[0] - start[0]) / length, (end[1] - start[1]) / length
            stretch(along(model, (start[0] - dx * 0.35, start[1] - dy * 0.35), (end[0] + dx * 0.35, end[1] + dy * 0.35))[0], length + 0.7, h0, h1, chance)


def stretch(wall, length, first, last, chance):
    """Rough courses, every third one pushed out as a long ledge."""
    def top(u):
        return first + (last - first) * u / length

    for side in (-1, 1):
        face = wall if side < 0 else wall.at(length, 0, 0, 180)

        def rim(u):
            return top(u if side < 0 else length - u)

        pieces = max(1, ceil(length / 7))
        for i in range(pieces):
            a, b = length * i / pieces, length * (i + 1) / pieces
            face.face([(a, -HALF, FOOT), (b, -HALF, FOOT), (b, -HALF, rim(b)), (a, -HALF, rim(a))], chance.choice(STONES))
        for k in range(1, 10):
            drop = k * COURSE
            ledge = k % 3 == 2
            height = 0.3 if ledge else 0.05
            face.face(
                [(0, -HALF - 0.03, rim(0) - drop), (length, -HALF - 0.03, rim(length) - drop), (length, -HALF - 0.03, rim(length) - drop + height), (0, -HALF - 0.03, rim(0) - drop + height)],
                LEDGE if ledge else SHADOW,
            )
            shift = chance.uniform(0.5, 3)
            while shift < length and not ledge:
                face.face([(shift, -HALF - 0.025, rim(shift) - drop), (shift + 0.06, -HALF - 0.025, rim(shift) - drop), (shift + 0.06, -HALF - 0.025, rim(shift) - drop + COURSE), (shift, -HALF - 0.025, rim(shift) - drop + COURSE)], SHADOW)
                shift += chance.uniform(4, 8)
    wall.face([(0, -HALF, top(0)), (length, -HALF, top(length)), (length, HALF, top(length)), (0, HALF, top(0))], LEDGE)
    for u, ring in ((0, (HALF, -HALF)), (length, (-HALF, HALF))):
        wall.face([(u, ring[0], FOOT), (u, ring[1], FOOT), (u, ring[1], top(u)), (u, ring[0], top(u))], STONES[1])
