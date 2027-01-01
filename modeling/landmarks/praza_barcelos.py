"""The Praza de Barcelos around its fountain: kerbs and walls of the lawns, the curved seats, the old lamps, the plants and the houses over the
stairs of the car park. Everything stands where the aerial photo shows it.
"""
from math import cos, pi, radians, sin
from random import Random

from mathutils import Vector

from landmarks.car_park_stairs import covered_flight, stair_house
from landmarks.red_terrace import POSTS, TABLES, red_terrace
from monuments.stonework import boulder
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import beam, ellipsoid, lathe
from sites.ground import Ground
from sites.kerb import kerb
from sites.site import Site

SITE = Site(x=320, z=0, references=["9679701NG2997N"])
GROUND = Ground("praza-barcelos", SITE)

LAWNS = [
    ([(280.8, -13.7), (299, -19), (295, -8.3)], 0.22),
    ([(325, -39.5), (334, -39.5), (341.5, -36.5), (350, -34), (352, -27), (352, -23), (345, -25.3), (332, -28), (320.8, -28.3)], 0.42),
    ([(349.8, -15.5), (357.5, -12.6), (351.5, -1), (345.6, 9.6), (341.9, 8.5)], 0.3),
    ([(277.4, -5.5), (280.1, -4.9), (271, 21.7), (267, 20)], 0.15),
    ([(288.4, -2.9), (292.5, -0.7), (282.6, 25.2), (279.1, 24.6)], 0.15),
    ([(289, 31), (292, 23), (297.5, 18.5), (306, 15), (316, 19), (320.5, 29), (319.5, 40.5)], 0.2),
    ([(337, 20), (343, 24.3), (347, 35.5), (345.5, 39), (331.7, 35)], 0.2),
]
# The pits of the young trees, in rows between the benches.
PITS = [
    (281, -20.8), (286.7, -22.3), (291.5, -23.9), (307.3, -28.2), (315.5, -29.4), (300.6, -18.4), (306.1, -19.8), (314.6, -21.3), (319, -21.6),
    (323.4, -21.6), (327, -21.6), (331.6, -21.6), (335.2, -20.9), (340.4, -20.4), (344, -19),
]
# Middle, length and depth of the houses over the stairs. Their doors look north, towards the convent.
STAIRS = [((316.5, 8.4), 8.9, 5.4), ((338.2, 41.3), 6.0, 4.4), ((361.5, -21.9), 5.0, 4.6), ((260, 11), 6.2, 3.6), ((282.1, -50.6), 5.6, 3.6)]
DOORS_LOOK = -70
# Behind the west house the stairs go on: start, width and length.
FLIGHT = ((257.7, 12.1), 2.6, 5.4)
# The café at number 29, which is the square itself.
TERRACE, TERRACE_LOOKS, CAFE = (259.8, -2.1), 180, "Meu"
LAMPS = [(315.8, -16.4), (332.3, -16.5), (348.6, -13), (344, -0.2), (314.3, 15.6), (331, 25.6), (298.6, -4.2), (288.5, 27.6), (322.8, -33), (272.6, -14.6)]
SEATS = ((331.5, -3.5), 8.6, ((-163, -139), (-135, -111), (-107, -83), (-79, -55), (-51, -27)))
CYPRESSES = [(277.1, -2.7), (275.1, 2.1), (273.4, 6.7), (271.6, 11.2), (270, 15.8)]
PALMS = [((311.5, 17.2), 4.2), ((345.5, -30.6), 3.4)]
AGAVES = [(338.5, -27.9), (343.5, -27), (327, -30.3), (355.2, -11.6)]
BUSHES = [
    ((303.6, 31.1), 1.0, "dark"), ((309.8, 31.4), 1.05, "dark"), ((304.2, 35.4), 0.8, "green"), ((309.5, 34.9), 0.75, "red"), ((340.2, 32.4), 1.9, "dark"),
    ((345.2, 26.9), 0.7, "gold"), ((323.5, -37.2), 0.8, "green"), ((328.8, -30.5), 0.7, "gold"), ((348.6, -31.3), 1.1, "dark"), ((296.8, -13.2), 0.6, "gold"),
    ((283.8, -14), 0.55, "red"), ((352.6, -9.4), 0.9, "red"), ((349, -4.2), 0.8, "gold"), ((293, 27.6), 0.9, "red"), ((318.3, 27), 0.9, "gold"),
]
LEAVES = {"dark": srgb("2f4a25"), "green": srgb("4d6b2c"), "gold": srgb("b3a532"), "red": srgb("7a3330")}

STONE, STONE_PALE, SETT = srgb("a69f90"), srgb("bdb7a9"), srgb("7f7a70")
SOIL, WOOD = srgb("5d4934"), srgb("7a5638")
IRON, LAMP_GLASS = srgb("1f2a26"), srgb("e9e6da")
CYPRESS, TRUNK = srgb("2c4227"), srgb("6b4f38")
AGAVE, AGAVE_EDGE = srgb("6d8a6a"), srgb("c9c27a")


def solids():
    """What people bump into: the houses, the lamps, the seats and the trunks."""
    rings = []
    for middle, width, depth in STAIRS:
        rings.append(turned_box(middle, width, depth + 0.3))
    (x, z), width, length = FLIGHT
    turn = radians(DOORS_LOOK + 180)
    rings.append(turned_box((x + cos(turn) * length / 2, z + sin(turn) * length / 2), width, length))
    x, z = TERRACE
    for spots, half in ((POSTS, 0.08), (TABLES, 0.4)):
        rings += [square_around((x - v, z - u), half) for u, v in spots]
    middle, radius, parts = SEATS
    for start, end in parts:
        angles = [radians(start + (end - start) * i / 2) for i in range(3)]
        rings.append([(middle[0] + r * cos(a), middle[1] + r * sin(a)) for r, turn in ((radius - 0.25, angles), (radius + 0.25, angles[::-1])) for a in turn])
    rings += [square_around(point, 0.14) for point in LAMPS]
    rings += [square_around(point, 0.45) for point in CYPRESSES]
    rings += [square_around(point, 0.25) for point, _ in PALMS]
    return [[(round(x, 2), round(z, 2)) for x, z in ring] for ring in rings]


def turned_box(middle, width, depth):
    turn = radians(DOORS_LOOK + 90)
    corners = [(-width / 2, -depth / 2), (width / 2, -depth / 2), (width / 2, depth / 2), (-width / 2, depth / 2)]
    return [(middle[0] + u * cos(turn) - v * sin(turn), middle[1] + u * sin(turn) + v * cos(turn)) for u, v in corners]


def square_around(point, half):
    x, z = point
    return [(x - half, z - half), (x + half, z - half), (x + half, z + half), (x - half, z + half)]


SITE.collision = solids()


def build():
    model = Model()
    for ring, height in LAWNS:
        kerb(model, GROUND, ring, height, 0.28, STONE_PALE)
    for pit in PITS:
        tree_pit(GROUND.stand(model, *pit))
    for middle, width, depth in STAIRS:
        stair_house(GROUND.stand(model, *middle, DOORS_LOOK), width, depth)
    start, width, length = FLIGHT
    covered_flight(GROUND.stand(model, *start, DOORS_LOOK), width, length)
    red_terrace(GROUND.stand(model, *TERRACE, TERRACE_LOOKS), CAFE)
    seats(model)
    for lamp in LAMPS:
        old_lamp(GROUND.stand(model, *lamp))
    for i, tree in enumerate(CYPRESSES):
        cypress(GROUND.stand(model, *tree), 5.6 + 0.5 * (i % 3))
    for point, height in PALMS:
        palm(GROUND.stand(model, *point), height)
    for point in AGAVES:
        agave(GROUND.stand(model, *point))
    for point, size, kind in BUSHES:
        bush(GROUND.stand(model, *point), size, LEAVES[kind], int(point[0] * 10))
    return {"praza-barcelos": model}


def tree_pit(model):
    """A round bed edged with setts."""
    lathe(model, [(0.95, -0.3), (0.95, 0.24), (0.78, 0.24), (0.78, 0.16)], 16, SETT)
    lathe(model, [(0.79, 0.16), (0, 0.26)], 16, SOIL)


def seats(model):
    """Five low stone benches on an arc behind the fountain."""
    middle, radius, parts = SEATS
    for start, end in parts:
        steps = 5
        rings = []
        for i in range(steps + 1):
            a = radians(start + (end - start) * i / steps)
            points = [(middle[0] + r * cos(a), middle[1] + r * sin(a)) for r in (radius - 0.24, radius + 0.24)]
            foot = GROUND.at(*points[0])
            rings.append([(*SITE.local(*points[k]), foot + z) for k, z in ((0, -0.2), (0, 0.46), (1, 0.46), (1, -0.2))])
        for a, b in zip(rings, rings[1:]):
            for k in range(3):
                model.face([a[k], a[k + 1], b[k + 1], b[k]], STONE_PALE if k == 1 else STONE)
        model.face(rings[0][::-1], STONE)
        model.face(rings[-1], STONE)


def old_lamp(model):
    """A fluted iron post with a four-sided lantern."""
    lathe(model, [(0.17, 0), (0.17, 0.5), (0.1, 0.62), (0.075, 0.9), (0.055, 2.9), (0.085, 2.95), (0.05, 3.05), (0.05, 3.2)], 10, IRON)
    lathe(model, [(0.11, 3.2), (0.19, 3.72)], 6, LAMP_GLASS)
    for i in range(6):
        a = i * pi / 3
        beam(model, (0.115 * cos(a), 0.115 * sin(a), 3.2), (0.195 * cos(a), 0.195 * sin(a), 3.72), 0.02, IRON, sides=3, caps=False)
    lathe(model, [(0.12, 3.15), (0.12, 3.21)], 6, IRON)
    lathe(model, [(0.23, 3.7), (0.23, 3.76), (0.13, 3.9), (0.1, 3.95), (0.03, 4.05), (0, 4.12)], 10, IRON)


def bush(model, size, color, seed):
    """Leaves on a dark ball, each lying a little its own way."""
    chance = Random(seed)
    middle, radii = (0, 0, size * 0.5), (size * 0.88, size * 0.88, size * 0.72)
    ellipsoid(model, middle, radii, tuple(channel * 0.45 for channel in color), rings=6, sides=10)
    for _ in range(round(150 * size + 60)):
        turn, lift = chance.uniform(0, 2 * pi), chance.uniform(-0.25, 1)
        flat = (1 - lift * lift) ** 0.5
        out = Vector((flat * cos(turn), flat * sin(turn), lift))
        root = Vector(middle) + Vector(r * o for r, o in zip(radii, out)) * chance.uniform(0.98, 1.1)
        normal = (out + Vector(chance.uniform(-0.5, 0.5) for _ in range(3))).normalized()
        across = normal.orthogonal().normalized()
        along, reach = normal.cross(across), chance.uniform(0.09, 0.15)
        shade = chance.uniform(0.75, 1.25)
        model.face([root + across * reach, root + along * reach * 0.6, root - across * reach, root - along * reach * 0.6], tuple(min(1, c * shade) for c in color))


def cypress(model, height):
    beam(model, (0, 0, -0.1), (0, 0, 0.5), 0.16, TRUNK, sides=6)
    boulder(model, [((0, 0, height * 0.42), (0.46, 0.46, height * 0.4)), ((0, 0, height * 0.72), (0.27, 0.27, height * 0.28))], 260, CYPRESS, grain=0.09, rough=0.1, size=0.22)


def palm(model, height):
    limb(model, [((0, 0, -0.2), 0.26, 0.26), ((0.03, 0, height * 0.5), 0.17, 0.17), ((0, 0.04, height), 0.2, 0.2)], TRUNK, sides=8)
    for i in range(14):
        turn, lift = 2 * pi * i / 14, 0.9 if i % 2 else 0.35
        leaf(model, (0, 0.04, height), turn, 2.1, lift, 0.24, LEAVES["green"] if i % 3 else CYPRESS)


def agave(model):
    for i in range(13):
        leaf(model, (0, 0, 0.12), 2.4 * i, 0.65 + 0.05 * (i % 4), 0.55 + 0.06 * (13 - i), 0.08, AGAVE if i % 3 else AGAVE_EDGE)


def leaf(model, root, turn, reach, lift, width, color):
    """A long blade that rises and then hangs."""
    x, y, z = root
    spine = [(x + cos(turn) * reach * t, y + sin(turn) * reach * t, z + lift * 4 * t * (0.72 - t * 0.6)) for t in (0, 0.3, 0.65, 1)]
    halves = (width * 0.6, width, width * 0.8, 0.01)
    across = (-sin(turn), cos(turn))
    sides = [[(px + across[0] * half * k, py + across[1] * half * k, pz) for k in (-1, 1)] for (px, py, pz), half in zip(spine, halves)]
    for (a, b), (c, d) in zip(sides, sides[1:]):
        model.face([a, c, d, b], color)
        model.face([b, d, c, a], color)
