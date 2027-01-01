"""The offices of the Garda Civil, an L of two storeys with a ribbon of windows under a roof slab that sticks out."""
from mathutils import Vector

from shapes.outlines import rectangle
from shapes.palette import GLASS, IRON, WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.walls import along, panel

# Clockwise as seen from above, from the south end of the river front. Heights are metres above the sea.
PLAN = [(-614.93, -540.74), (-579.66, -634.8), (-601.71, -643.07), (-628.65, -571.42), (-650.19, -579.5), (-658.58, -557.13)]
# The same with the walk in front of the river side, which stands on its own granite wall.
BASE = [(-612.73, -539.92), (-577.46, -633.98), *PLAN[2:]]
FLOOR, ROOF, SLAB = 6.55, 13.9, 0.35
OVERHANG = 1.7
RIBBON, RIBBON_HEIGHT = 10.9, 1.45
CLADDING, JOINT = srgb("c9cac6"), srgb("b2b4b1")
SLAB_COLOR, GRAVEL = srgb("a9a7a0"), srgb("a8a59c")
BLIND, FRAME = srgb("aebac0"), srgb("8d9294")
AQUA = srgb("93b3ad")
GRANITE, GRANITE_JOINT = srgb("8f8c84"), srgb("75726b")
METAL = srgb("c7cccd")


def draw(model, site, ground, chance):
    foot = -ground.foot
    corners = [site.local(*point) for point in PLAN]
    sides = [along(model, a, b, foot) for a, b in zip(corners, corners[1:] + corners[:1])]
    for i, (wall, length) in enumerate(sides):
        wall.face([(0, 0, 2.5), (length, 0, 2.5), (length, 0, ROOF), (0, 0, ROOF)], CLADDING)
        for k in range(1, 9):
            strip(wall, 0, length, FLOOR + k * 0.8, 0.03, JOINT, 0.012)
        if i == 0:
            river_front(wall, chance)
        elif i == 1:
            for u in (4, 9, 14, 19):
                window(wall, u, RIBBON + 0.3, 2.2, 0.8, chance)
                window(wall, u, FLOOR + 1, 1, 1.1, chance)
        else:
            ribbon(wall, 1.5, length - 1.5, chance)
            for k in range(int(length // 4.5)):
                window(wall, 2.6 + k * 4.5, FLOOR + 0.9, 1.1, 1.3, chance)
    roof(model.at(0, 0, foot), sides)


def strip(wall, start, end, v, height, color, reach):
    panel(wall, [(start, v), (end, v), (end, v + height), (start, v + height)], color, reach)


def river_front(wall, chance):
    ribbon(wall, 1.5, 84, chance)
    for u in (89, 94):
        window(wall, u, RIBBON + 0.3, 1.8, 0.8, chance)
    for u in (11, 14.2, 17.5, 21, 24.3, 27.8, 31, 59.5, 63, 67.5, 71.5, 75.5, 79.5, 83.5):
        window(wall, u, FLOOR + 0.95, 1, 1.15, chance)
    for u in (38, 45.3, 52.6):
        panel(wall, rectangle(6.5, 2.5, u, FLOOR + 0.1), FRAME, 0.03)
        for k in range(4):
            panel(wall, rectangle(1.5, 2.3, u - 2.4 + k * 1.6, FLOOR + 0.2), AQUA if k else GLASS, 0.05)
    # Doors under a low canopy at the south end.
    panel(wall, rectangle(7.6, 2.5, 4.6, FLOOR), FRAME, 0.03)
    for k in range(5):
        panel(wall, rectangle(1.35, 2.3, 1.7 + k * 1.45, FLOOR + 0.08), GLASS, 0.05)
    box(wall, (0, -2, FLOOR + 2.65), (9.4, 0, FLOOR + 2.9), SLAB_COLOR, underside=True)
    box(wall, (9, -1.9, FLOOR), (9.3, 0, FLOOR + 2.65), CLADDING)
    # The granite wall along the road, with the walk behind its rail.
    wall.face([(0, -2, FLOOR), (99, -2, FLOOR), (99, 0, FLOOR), (0, 0, FLOOR)], srgb("a39e94"))
    for start, end, top in ((0, 57, FLOOR + 0.05), (57, 64, FLOOR + 1.5), (64, 99, FLOOR + 0.35)):
        box(wall, (start, -2.35, 2), (end, -2, top), GRANITE)
        for k in range(1, 6):
            if 3.6 + k * 0.5 < top:
                strip(wall, start, end, 3.6 + k * 0.5, 0.04, GRANITE_JOINT, 2.37)
        for k in range(int(start) + 1, int(end), 2):
            panel(wall, rectangle(0.04, top - 3.6, k + 0.5, 3.6), GRANITE_JOINT, 2.37)
    for v in (0.5, 1):
        beam(wall, (0, -2.15, FLOOR + v), (57, -2.15, FLOOR + v), 0.05, IRON, caps=False)
    for k in range(39):
        beam(wall, (k * 1.5, -2.15, FLOOR), (k * 1.5, -2.15, FLOOR + 1), 0.05, IRON, caps=False)


def ribbon(wall, start, end, chance):
    """Windows side by side in groups, some with their blinds down."""
    count = max(1, round((end - start) / 7.4))
    group = (end - start) / count
    for i in range(count):
        left = start + i * group + 0.25
        width = group - 0.5
        panel(wall, [(left, RIBBON), (left + width, RIBBON), (left + width, RIBBON + RIBBON_HEIGHT), (left, RIBBON + RIBBON_HEIGHT)], FRAME, 0.03)
        for k in range(5):
            part = width / 5
            color = chance.choice((GLASS, GLASS, BLIND))
            panel(wall, rectangle(part - 0.1, RIBBON_HEIGHT - 0.14, left + (k + 0.5) * part, RIBBON + 0.07), color, 0.05)


def window(wall, u, v, width, height, chance):
    panel(wall, rectangle(width, height, u, v), FRAME, 0.03)
    panel(wall, rectangle(width - 0.12, height - 0.12, u, v + 0.06), chance.choice((GLASS, GLASS, BLIND)), 0.05)


def roof(at, sides):
    """The slab reaches over every wall. Machines and three lattice masts stand along its middle."""
    outline = []
    for (wall, length), (before, reach) in zip(sides, sides[-1:] + sides[:-1]):
        outline.append(_meet(before, wall))
    prism(at, outline, ROOF, ROOF + SLAB, SLAB_COLOR, lid=False, underside=True)
    at.face([(x, y, ROOF + SLAB) for x, y in outline], GRAVEL)
    river = sides[0][0]
    box(river, (24, 8.5, ROOF), (81, 11.3, ROOF + 1.9), METAL)
    for start, end, near, far, top in ((20, 27, 5.5, 14, 2.6), (68, 74, 9, 17, 1.7), (84, 95, 8, 10.5, 2.3), (31, 37, 24, 30, 2.3)):
        box(river, (start, near, ROOF), (end, far, ROOF + top), METAL)
    for u, v in ((16, 9), (49, 7.2), (79, 7)):
        mast(river.at(u, v, ROOF + SLAB))


def _meet(before, wall):
    """Where the eaves of two neighbouring walls cross, as the model's own coordinates."""
    (ax, ay), (bx, by) = ((side.frame @ _point(0, -OVERHANG))[:2] for side in (before, wall))
    (adx, ady), (bdx, bdy) = ((side.frame.to_3x3() @ _point(1, 0))[:2] for side in (before, wall))
    t = ((bx - ax) * bdy - (by - ay) * bdx) / (adx * bdy - ady * bdx)
    return ax + adx * t, ay + ady * t


def _point(x, y):
    return Vector((x, y, 0))


def mast(at, height=8.5, half=0.3):
    feet = [(half, 0), (-half * 0.5, half * 0.87), (-half * 0.5, -half * 0.87)]
    for x, y in feet:
        beam(at, (x, y, 0), (x, y, height), 0.07, WHITE, sides=3, caps=False)
    rungs = 12
    for i in range(rungs):
        for k in range(3):
            (x0, y0), (x1, y1) = feet[k], feet[(k + 1) % 3]
            beam(at, (x0, y0, height * i / rungs), (x1, y1, height * (i + 1) / rungs), 0.035, WHITE, sides=3, caps=False)
