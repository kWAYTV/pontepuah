"""Edificio Castelao, the museum's sixth building: slabs of granite between bands of frosted glass, the glazed entrance court, and the stretch of town wall kept along its north side."""
from math import cos, sin

from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import anticlockwise, edges, rectangle
from shapes.palette import IRON, WHITE, srgb
from shapes.rubble import rubble_wall
from shapes.solids import beam, box, ellipsoid, prism
from shapes.upright import Upright
from shapes.walls import along, panel
from sites.corridor import corridor
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway

# Every ring is given in game coordinates.
NORTH_BLOCK = [(153.5, -309.8), (155.1, -317.7), (189.9, -309.7), (208.6, -314), (208.5, -298), (151.3, -299)]
BARS = [
    [(155.9, -299.5), (161.3, -299), (160.2, -283.2), (155.2, -283.5)],
    [(164.9, -299), (175.3, -299), (174.2, -282.2), (163.8, -282.7)],
    [(178.9, -299), (188.7, -299), (187.6, -281.1), (177.8, -281.8)],
    [(192.3, -299), (208.5, -299), (208.5, -280.2), (191.2, -281.4)],
]
WEST_WING = [(149.6, -278.6), (151.3, -299.2), (156.2, -299.2), (155.1, -277.1)]
SOUTH_RANGE = [(154.4, -267.9), (155.1, -277.3), (159.8, -275.7), (191.2, -273.5), (194.4, -273.3), (193.8, -265.2)]
SOUTH_STEP = [(149, -269.2), (149.7, -279), (155.2, -277.2), (154.6, -267), (193.9, -265.4), (193.7, -263.5), (162.8, -265.6)]
MIDDLE = [(155, -277), (155.6, -300), (191.5, -300), (190.9, -273.4)]
PORCH = [(190.9, -273.4), (191.4, -281.6), (194.9, -281.4), (194.4, -273.2)]
COURT = [(194.4, -273.3), (194.9, -281.2), (208.5, -280.2), (208.5, -262.6), (193.7, -263.5)]
RAMP = [(205.6, -262.8), (206.4, -277), (208.4, -276.9), (208.4, -262.6)]
OLD_WALL = [(158, -319.6), (175, -315.7), (189.5, -312.2)]
CONTAINERS = [
    [(162.8, -315.5), (163.2, -321.7), (167.2, -321.4), (166.8, -314.5)],
    [(189.9, -309.9), (190.5, -320), (201.5, -319.4), (201.1, -312.1)],
]


SITE = Site(
    x=202,
    z=-272,
    references=["9581401NG2998S"],
    collision=[NORTH_BLOCK, *BARS, WEST_WING, SOUTH_RANGE, SOUTH_STEP, MIDDLE, RAMP, *CONTAINERS, *corridor(OLD_WALL, 0.75)],
)
GROUND = Ground("edificio-castelao", SITE)

# Heights are metres above the sea.
FOOT = -1
LEVEL = 5.3
TOP = 24.4
STRIPS = (9.4, 14.1, 18.8, 23.5)
STRIP = 0.85
STONE = srgb("a9a59b")
JOINT = srgb("6f6c66")
PINK = srgb("a8917c")
FROSTED = srgb("a9c3c1")
CLEAR = srgb("5f8584")
PALE = srgb("d6ded9")
STEEL = srgb("8f9290")
ROOF = srgb("8d8b85")
LAWN = srgb("5f8f3e")
LEAVES = srgb("7d9a45")
BARK = srgb("5d4a3b")


def walkways():
    """The paved court and the covered way to the door."""
    walkway = Walkway(SITE, lambda x, z: (x, z), LEVEL - GROUND.foot)
    for ring in (COURT, PORCH):
        walkway.floor(*[(x, z, 0) for x, z in ring])


walkways()


def build():
    model = Model()
    plan = model.at(0, 0, -GROUND.foot)
    for ring in (NORTH_BLOCK, BARS[3]):
        clad(plan, ring, TOP)
    for ring in BARS[:3]:
        prism(plan, place(ring), FOOT, TOP - 0.05, STONE, lid=False)
        lid(plan, ring, TOP - 0.3)
    clad(plan, WEST_WING, 19.6)
    clad(plan, SOUTH_STEP, 14.9)
    prism(plan, place(MIDDLE), FOOT, 12.5, ROOF)
    glass_wing(plan)
    rough_base(plan)
    entrance(plan)
    court(plan)
    town_wall(plan)
    return {"edificio-castelao": model}


def place(ring):
    return [SITE.local(x, z) for x, z in ring]


def lid(plan, ring, level):
    prism(plan, place(ring), level - 0.05, level, ROOF)


def clad(plan, ring, top):
    """Upright slabs with open joints, cut by continuous bands of frosted glass."""
    points = place(ring)
    prism(plan, points, FOOT, top, STONE, lid=False)
    lid(plan, ring, top - 0.4)
    for start, end in edges(anticlockwise(points)):
        wall, length = along(plan, start, end)
        if length < 3:
            continue
        for low in STRIPS:
            if low + STRIP <= top + 0.05:
                panel(wall, rectangle(length, STRIP, length / 2, low), FROSTED, 0.03)
                for z in (low - 0.06, low + STRIP):
                    panel(wall, rectangle(length, 0.06, length / 2, z), JOINT, 0.04)
        count = round(length / 1.35)
        for i in range(1, count):
            panel(wall, rectangle(0.04, top - 2, length * i / count, 2), JOINT, 0.035)


def glass_wing(plan):
    """Three glazed galleries over the entrance, hung one above the other."""
    points = place(SOUTH_RANGE)
    prism(plan, points, FOOT, TOP, PALE, lid=False)
    lid(plan, SOUTH_RANGE, TOP - 0.4)
    corner, turn, inner = SITE.local(193.75, -264.5), SITE.local(194.4, -273.3), SITE.local(194.9, -281.4)
    galleries(*along(plan, corner, turn), LEVEL)
    over_porch, length = along(plan, turn, inner)
    galleries(over_porch, length, 9.5)
    over_porch.face([(0, 0, 9.5), (length, 0, 9.5), (length, 0, TOP), (0, 0, TOP)], PALE)
    prism(plan, place(PORCH), 9.3, 9.5, IRON, underside=True)
    lid(plan, PORCH, TOP - 0.4)
    prism(plan, place([(155, -266.2), (193.75, -264.4), (193.85, -266), (155, -268.5)]), 14.5, TOP, STONE)
    front, length = along(plan, SITE.local(155, -266.2), SITE.local(193.75, -264.4))
    for low in STRIPS[2:]:
        panel(front, rectangle(length, STRIP, length / 2, low), FROSTED, 0.03)
    for i in range(1, 28):
        panel(front, rectangle(0.04, TOP - 14.9, length * i / 28, 14.9), JOINT, 0.035)


def galleries(wall, length, bottom):
    panel(wall, rectangle(length, TOP - bottom, length / 2, bottom), CLEAR, 0.05)
    for low in (9.45, 14.15, 18.85, 23.6):
        if low >= bottom - 0.1:
            box(wall, (0, -0.55, low), (length, 0, low + 0.22), STEEL, underside=True)
            panel(wall, rectangle(length, 0.9, length / 2, low + 0.25), PALE, 0.07)
    columns = max(1, round(length / 4.3))
    for i in range(columns + 1):
        u = 0.25 + (length - 0.5) * i / columns
        panel(wall, rectangle(0.5, TOP - bottom, u, bottom), PALE, 0.06)
    outer = wall.at(0, -0.5)
    count = round(length / 1.45)
    for i in range(count + 1):
        beam(outer, (length * i / count, 0, max(bottom, 5.3)), (length * i / count, 0, 23.7), 0.05, FROSTED, sides=3, caps=False)


def rough_base(plan):
    """Below the first band the north side is split granite."""
    for start, end in (((189.9, -309.7), (155.1, -317.7)), ((208.6, -314), (189.9, -309.7))):
        wall, length = along(plan, SITE.local(*start), SITE.local(*end))
        panel(wall, rectangle(length, 6, length / 2, FOOT + 2), PINK, 0.05)
        count = round(length / 1.7)
        for i in range(count):
            u = length * i / count
            panel(wall, rectangle(0.04, 6, u, FOOT + 2), JOINT, 0.06)
            panel(wall, rectangle(length / count, 0.04, u + length / count / 2, 4.2 + (i * 7 % 5) * 0.55), JOINT, 0.06)
        if length > 25:
            for u, v, width, height, color in ((11, 4.9, 2.4, 2.3, FROSTED), (13.6, 3.4, 1.6, 1.2, IRON), (20, 6.9, 1.2, 2.3, CLEAR)):
                panel(wall, rectangle(width + 0.16, height + 0.16, u, v - 0.08), STEEL, 0.07)
                panel(wall, rectangle(width, height, u, v), color, 0.08)
    for ring in CONTAINERS:
        prism(plan, place(ring), 4.6, 7.3, STEEL, underside=True)


def entrance(plan):
    wall, length = along(plan, SITE.local(191.2, -281.4), SITE.local(208.5, -280.2))
    for word, u in (("EDIFICIO", length - 1.55), ("CASTELAO", length - 0.75)):
        lettering(Upright(wall, u, 12.2), word, 0, 0, 0.6, srgb("5a5854"), 0.08)
    panel(wall, rectangle(2.6, 3, 5.4, LEVEL + 0.5), srgb("9c2f2a"), 0.07)
    panel(wall, rectangle(1, 1.3, 5.1, LEVEL + 1.4), srgb("d8c9a8"), 0.08)
    panel(wall, rectangle(3.2, 3, 9.4, LEVEL + 0.5), srgb("d9d3c1"), 0.07)
    panel(wall, rectangle(1.5, 1.7, 9.2, LEVEL + 1.2), srgb("3c5a78"), 0.08)
    door, length = along(plan, SITE.local(190.95, -273.4), SITE.local(191.4, -281.5))
    door.face([(0, 0, LEVEL - 1), (length, 0, LEVEL - 1), (length, 0, 9.4), (0, 0, 9.4)], CLEAR)
    for i in range(6):
        panel(door, rectangle(0.09, 4.1, length * i / 5, LEVEL), STEEL, 0.03)
    panel(door, rectangle(length, 0.1, length / 2, LEVEL + 2.5), STEEL, 0.03)


def court(plan):
    ring = place(COURT)
    prism(plan, ring, 3, LEVEL, srgb("b9b5aa"))
    prism(plan, place(PORCH), 3, LEVEL, srgb("a7a399"))
    paving, length = along(plan, SITE.local(193.75, -263.6), SITE.local(208.4, -262.7))
    for i in range(1, 9):
        v = i * 1.95
        joint = [(0.9 + v * 0.02, v, LEVEL + 0.015), (11.7, v, LEVEL + 0.015), (11.7, v + 0.14, LEVEL + 0.015), (0.9 + v * 0.02, v + 0.14, LEVEL + 0.015)]
        paving.face(joint, LAWN)
    for u0, v0, u1, v1 in ((6.5, 12.6, 14, 16.8), (3.2, 7.9, 6.4, 9.6), (7.5, 2.2, 11.5, 5.6)):
        paving.face([(u0, v0, LEVEL + 0.03), (u1, v0, LEVEL + 0.03), (u1, v1, LEVEL + 0.03), (u0, v1, LEVEL + 0.03)], LAWN)
    for (a, b) in edges(RAMP):
        wall, length = along(plan, SITE.local(*a), SITE.local(*b))
        box(wall, (0, 0, 3), (length, 0.2, LEVEL + 1), STONE)
    plan.face([(*p, LEVEL + 0.05) for p in place(RAMP)][::-1], IRON)
    for x, z, height, lean in ((197.6, -271.6, 17, 0.4), (199.6, -277.6, 19, -0.3), (202.6, -266.2, 16, 0.5)):
        ginkgo(plan.at(*SITE.local(x, z), LEVEL), height, lean)
    cubes(plan.at(*SITE.local(203.6, -276.6), LEVEL))


def ginkgo(at, height, lean):
    """The tall trees that were here before the museum."""
    beam(at, (0, 0, -0.4), (lean, 0, height * 0.8), 0.62, BARK, sides=6, end_thickness=0.2)
    for i, reach in enumerate((1.5, 2, 1.7, 1.1)):
        level = height * (0.5 + 0.14 * i)
        side = 0.7 * (1 if i % 2 else -1)
        ellipsoid(at, (lean * level / height + side, side * 0.6, level), (reach, reach * 0.9, height * 0.09), LEAVES, rings=4, sides=7)


def cubes(at):
    """The sculpture of two leaning cubes drawn with white bars."""
    for x, y, size, tilt in ((-1.1, 0, 1.5, 0.5), (0.9, 0.5, 1.7, 0.75)):
        corner = lambda a, b, c: (x + size * (a * cos(tilt) - c * sin(tilt)), y + size * b, size * (a * sin(tilt) + c * cos(tilt)) + 0.05)
        points = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
        for p in points:
            for q in points:
                if p < q and sum(abs(i - j) for i, j in zip(p, q)) == 1:
                    beam(at, corner(*p), corner(*q), 0.09, WHITE, sides=3, caps=False)


def town_wall(plan):
    """What is left of the medieval wall, with the steel rail that guards it."""
    line = [SITE.local(x, z) for x, z in reversed(OLD_WALL)]
    for start, end in zip(line, line[1:]):
        wall, length = along(plan, start, end)
        rubble_wall(wall.at(0, -0.75), length, 1.5, 1.5, lambda u: 3.75 + 0.35 * sin(u * 0.55) + 0.12 * sin(u * 2.3), seed=3)
        guard = wall.at(0, -2.1)
        for i in range(round(length / 2) + 1):
            u = min(length, i * 2)
            beam(guard, (u, 0, 1.5), (u, 0, 3.95), 0.07, STEEL, sides=4, caps=False)
        beam(guard, (0, 0, 3.95), (length, 0, 3.95), 0.13, STEEL, sides=4)
