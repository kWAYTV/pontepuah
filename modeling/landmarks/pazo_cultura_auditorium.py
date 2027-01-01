"""The drum of the Pazo da Cultura: a cylinder of green slate cut by a straight wall towards the square, on a skirt of leaning glass, with the local police under it."""
from math import acos, cos, degrees, radians, sin, sqrt
from random import Random

from shapes.lettering import lettering
from shapes.outlines import rectangle
from shapes.palette import CONCRETE, GRANITE, IRON, WHITE, srgb
from shapes.slates import JOINT, SLATE, slate_wall
from shapes.solids import beam, box
from shapes.walls import around, panel
from sites.walkway import Walkway

MIDDLE = (560.3, -501.3)
# The cut faces the square. Angles run anticlockwise from the east.
CUT_ANGLE, CUT_REACH = 205.4, 11.3
BASE, TOP = 15.5, 30.8
WIDE, NARROW = 22.3, 21.7
CUT_FOOT, EDGE_LOW = 24.2, 18.6
SKIRT_FOOT, SKIRT_REACH = 8.2, 24.9
TIERS = ((8.2, 10.7), (10.7, 13.2), (13.2, 15.5))
TALL_TOP, TALL_END = 17.4, -34
HALF_CUT = degrees(acos(CUT_REACH / NARROW))
SKIRT_START, SKIRT_END = CUT_ANGLE + HALF_CUT - 360, CUT_ANGLE - HALF_CUT
TERRACE = 13.1
UNDERCROFT, YARD_REACH, STREET = 19.6, 26.5, 4.15
COLUMNS = [-80, -62, -44, -26, -8, 12, 34]
POLICE_DOOR = -40

RUST = srgb("7a4331")
FRAME = srgb("6d3527")
STAINED = [srgb("8a6a4c"), srgb("7c715d")]
SKY = [srgb("86a5cc"), srgb("7d9cc4"), srgb("93b0d4")]
DARK = [srgb("41504c"), srgb("38464a"), srgb("4c5b50")]
GREEN = [srgb("6a8a80"), srgb("5b7c76"), srgb("7f9c92")]
BLIND = [srgb("c3cfcb"), srgb("b4c3c0")]
ASPHALT = srgb("6f6f6d")
BROWN = srgb("5d4641")
POLICE_BLUE = srgb("1e3f8c")
COPPER_GREEN = srgb("7c958a")
# Angle and sill of the slots in the slate.
SLOTS = [(-24, 23.6), (22, 20.6), (-5, 18.6), (15, 18.3), (33, 17.7), (-9, 16.1), (33, 15.6), (50, 17.1), (50, 15.6), (12, 16.1), (72, 19.5), (88, 17.2), (104, 21)]


def footprint():
    """The closed ground under the drum: full width towards the square, set back where cars pass under it."""
    towards_square = [_world(WIDE, CUT_ANGLE - HALF_CUT + i * 2 * HALF_CUT / 10) for i in range(11)]
    return [*towards_square, *[_world(UNDERCROFT, SKIRT_START + 2 + i * (SKIRT_END - SKIRT_START - 4) / 20) for i in range(21)]]


def column_feet():
    return [_world(SKIRT_REACH - 1, angle) for angle in COLUMNS]


def walkways(site, ground):
    """The covered parking, level with the street."""
    walkway = Walkway(site, _world, -ground.foot)
    for a, b in _yard():
        walkway.floor((UNDERCROFT, a, STREET), (YARD_REACH, a, STREET), (YARD_REACH, b, STREET), (UNDERCROFT, b, STREET))


def _yard():
    step = (SKIRT_END - 8 - SKIRT_START) / 16
    return [(SKIRT_START + i * step, SKIRT_START + (i + 1) * step) for i in range(16)]


def _world(radius, angle):
    return round(MIDDLE[0] + radius * cos(radians(angle)), 2), round(MIDDLE[1] - radius * sin(radians(angle)), 2)


def _round(radius, angle, height):
    return radius * cos(radians(angle)), radius * sin(radians(angle)), height


def _width(height):
    return WIDE + (NARROW - WIDE) * (height - BASE) / (TOP - BASE)


def draw(at):
    """`at` stands on the axis of the drum with heights above the sea."""
    drum(at)
    cut(at)
    skirt(at)
    undercroft(at)
    roof(at)


def rim(angle):
    """How high the slate reaches: the roof towards the square slopes down from the cut."""
    off = (angle - CUT_ANGLE + 180) % 360 - 180
    if abs(off) >= HALF_CUT:
        return TOP
    reach = NARROW * cos(radians(off)) - CUT_REACH
    return CUT_FOOT - reach * (CUT_FOOT - EDGE_LOW) / (NARROW - CUT_REACH)


def drum(at):
    chance = Random(7)
    square = [(CUT_ANGLE - HALF_CUT, CUT_ANGLE + HALF_CUT, 24, TERRACE - 0.6), (SKIRT_START, SKIRT_END, 46, BASE)]
    for first, last, sides, foot in square:
        rows = round((TOP - foot) / 0.96)
        for side in range(sides):
            a, b = (first + (last - first) * (side + i) / sides for i in (0, 1))
            towards_square = sides == 24
            for row in range(rows):
                low, high = foot + (TOP - foot) * row / rows, foot + (TOP - foot) * (row + 1) / rows
                if towards_square:
                    limit_a, limit_b = rim(a + 0.01), rim(b - 0.01)
                    if min(limit_a, limit_b) <= low:
                        if max(limit_a, limit_b) <= low:
                            break
                    tops = min(high, max(limit_a, low)), min(high, max(limit_b, low))
                else:
                    tops = high, high
                stained = towards_square and side in (12, 13) and row > 2 or side % 11 == 5 and row > rows - 9 and towards_square
                color = chance.choice(STAINED) if stained and chance.random() < 0.6 else chance.choice(SLATE)
                slab = [_round(_width(low) + 0.07, a, low), _round(_width(low) + 0.07, b, low), _round(_width(tops[1]), b, tops[1]), _round(_width(tops[0]), a, tops[0])]
                corners = [p for i, p in enumerate(slab) if p != slab[i - 1]]
                if tops[0] <= low + 0.01:
                    corners = slab[:3]
                elif tops[1] <= low + 0.01:
                    corners = [slab[0], slab[1], slab[3]]
                at.face(corners, color)
                if min(tops) <= low + 0.01:
                    continue
                # The lower edge of every slab throws a line of shade.
                at.face([_round(_width(low), a, low - 0.05), _round(_width(low), b, low - 0.05), _round(_width(low) + 0.075, b, low + 0.01), _round(_width(low) + 0.075, a, low + 0.01)], JOINT)
    for angle, sill in SLOTS:
        wall = around(at, (0, 0), _width(sill + 1), angle, 0)
        box(wall, (-0.52, -0.14, sill - 0.08), (0.52, 0.5, sill + 1.9), FRAME, underside=True)
        panel(wall, rectangle(0.8, 1.72, 0, sill + 0.02), DARK[1], 0.15)


def cut(at):
    """The straight wall, and the slope of slate that falls from its foot to the curve."""
    wall = around(at, (0, 0), CUT_REACH, CUT_ANGLE, 0)
    half = sqrt(NARROW**2 - CUT_REACH**2)
    slate_wall(wall, -half, half, CUT_FOOT - 0.1, TOP, (1.05, 1.65), Random(3))
    for side in (-1, 1):
        angle = CUT_ANGLE + side * HALF_CUT
        edge = [(*_turn(CUT_REACH, side * half), height) for height in (CUT_FOOT - 0.1, TOP)]
        cheek = [edge[0], _round(_width(CUT_FOOT) + 0.08, angle, CUT_FOOT - 0.1), _round(NARROW + 0.08, angle, TOP), edge[1]]
        at.face(cheek, SLATE[0])
        at.face(cheek[::-1], SLATE[0])
    strips = 24
    chance = Random(9)
    for i in range(strips):
        a, b = (CUT_ANGLE - HALF_CUT + 2 * HALF_CUT * (i + k) / strips for k in (0, 1))
        foot = [(CUT_REACH, (_width(CUT_FOOT) + 0.05) * sin(radians(angle - CUT_ANGLE))) for angle in (a, b)]
        turned = [(*_turn(x, y), CUT_FOOT) for x, y in foot]
        slope = [turned[0], _round(_width(rim(a)) + 0.05, a, rim(a)), _round(_width(rim(b)) + 0.05, b, rim(b)), turned[1]]
        at.face(slope, chance.choice(SLATE))


def _turn(x, y):
    c, s = cos(radians(CUT_ANGLE)), sin(radians(CUT_ANGLE))
    return x * c - y * s, x * s + y * c


def _skirt(height):
    return _width(BASE) + 0.15 + (SKIRT_REACH - _width(BASE) - 0.15) * max(0, BASE - height) / (BASE - SKIRT_FOOT)


def skirt(at):
    chance = Random(5)
    sides = 48
    step = (SKIRT_END - SKIRT_START) / sides
    tones = (SKY, DARK, GREEN)
    for side in range(sides):
        a = SKIRT_START + side * step
        tall = a + step / 2 < TALL_END
        tiers = [*zip(TIERS, tones), *([((BASE, TALL_TOP), BLIND)] if tall else [])]
        for (low, high), colors in tiers:
            colors = BLIND if tall and low == TIERS[2][0] and chance.random() < 0.5 else colors
            pane(at, a, a + step, low, high, chance.choice(colors), 0)
            for k in range(3):
                edge = a + step * k / 3
                pane(at, edge - 0.1, edge + 0.1, low, high, FRAME, 0.05)
            pane(at, a, a + step, high - 0.12, high + 0.06, FRAME, 0.07)
        pane(at, a, a + step, SKIRT_FOOT, SKIRT_FOOT + 0.14, FRAME, 0.07)
        crown = TALL_TOP if tall else BASE
        at.face([_round(_skirt(crown) + 0.07, a, crown + 0.06), _round(_skirt(crown) + 0.07, a + step, crown + 0.06), _round(_width(crown) - 0.1, a + step, crown + 0.06), _round(_width(crown) - 0.1, a, crown + 0.06)], RUST)
    # Rusty cheeks close the ends and the step of the skirt.
    for angle, low, high, turned in ((SKIRT_START, SKIRT_FOOT, TALL_TOP, False), (SKIRT_END, SKIRT_FOOT, BASE, True), (SKIRT_START + step * 25, BASE, TALL_TOP, True)):
        cheek = [_round(_width(BASE) - 0.5, angle, low), _round(_skirt(low) + 0.08, angle, low), _round(_skirt(BASE) + 0.08, angle, max(BASE, low + 0.1)), _round(_skirt(high) + 0.08, angle, high), _round(_width(BASE) - 0.5, angle, high)]
        at.face(cheek[::-1] if turned else cheek, RUST)


def pane(at, a, b, low, high, color, reach):
    at.face([_round(_skirt(low) + reach, a, low), _round(_skirt(low) + reach, b, low), _round(_skirt(high) + reach, b, high), _round(_skirt(high) + reach, a, high)], color)


def undercroft(at):
    """A slab on posts over the parking of the police, with their door in the brown wall behind."""
    sides = 30
    step = (SKIRT_END - SKIRT_START) / sides
    edge = SKIRT_REACH + 0.9
    for side in range(sides):
        a, b = SKIRT_START + side * step, SKIRT_START + (side + 1) * step
        at.face([_round(UNDERCROFT, a, 0), _round(UNDERCROFT, b, 0), _round(UNDERCROFT, b, 7.6), _round(UNDERCROFT, a, 7.6)], BROWN)
        at.face([_round(edge, a, 7.6), _round(edge, b, 7.6), _round(edge, b, SKIRT_FOOT), _round(edge, a, SKIRT_FOOT)], CONCRETE)
        at.face([_round(edge, a, SKIRT_FOOT), _round(edge, b, SKIRT_FOOT), _round(SKIRT_REACH - 1, b, SKIRT_FOOT), _round(SKIRT_REACH - 1, a, SKIRT_FOOT)], CONCRETE)
        at.face([_round(UNDERCROFT, a, 7.6), _round(UNDERCROFT, b, 7.6), _round(edge, b, 7.6), _round(edge, a, 7.6)], GRANITE)
    for a, b in _yard():
        at.face([_round(UNDERCROFT, a, STREET), _round(YARD_REACH, a, STREET), _round(YARD_REACH, b, STREET), _round(UNDERCROFT, b, STREET)], ASPHALT)
    for angle in COLUMNS:
        post = around(at, (0, 0), SKIRT_REACH - 1, angle, 0)
        box(post, (-0.2, -0.2, 0), (0.2, 0.2, 7.6), CONCRETE)
    wall = around(at, (0, 0), UNDERCROFT * cos(radians(step / 2)), SKIRT_START + step * (round((POLICE_DOOR - SKIRT_START) / step - 0.5) + 0.5), 0)
    ground = STREET
    panel(wall, rectangle(3.3, 2.75, 0, ground), FRAME, 0.05)
    for u in (-0.78, 0.78):
        panel(wall, rectangle(1.4, 2.35, u, ground + 0.1), DARK[1], 0.07)
        panel(wall, rectangle(0.06, 1.1, u * 0.25, ground + 0.7), WHITE, 0.09)
    sign = wall.at(0, -0.12)
    box(wall, (-1.9, -0.12, ground + 2.72), (1.9, 0, ground + 3.35), POLICE_BLUE, underside=True)
    lettering(sign, "POLICIA LOCAL", 0, ground + 2.9, 0.3, WHITE, 0.02)
    # The same name hangs from the edge of the slab, where drivers can read it.
    fascia = around(at, (0, 0), edge, POLICE_DOOR, 0)
    box(fascia, (-3.1, -0.15, 7.45), (3.1, 0.3, 8.35), POLICE_BLUE, underside=True)
    lettering(fascia.at(0, -0.15), "POLICIA LOCAL", 0, 7.66, 0.48, WHITE, 0.02)


def roof(at):
    """A flat slab, and a hollow with a red floor behind the eastern curve. The mast of the police stands on it."""
    ring = []
    for i in range(30):
        angle = SKIRT_START + (SKIRT_END - SKIRT_START) * i / 29
        ring.append(_round(NARROW, angle, TOP))
    at.face(ring, COPPER_GREEN)
    hollow = [_round(NARROW - 1, angle, TOP + 0.02) for angle in (-48, -25, 0, 25, 48)]
    at.face(hollow, srgb("a86a5c"))
    mast = at.at(6, 9, TOP)
    for px, py in ((0.25, 0), (-0.2, 0.2), (-0.2, -0.2)):
        beam(mast, (px, py, 0), (px * 0.3, py * 0.3, 5.6), 0.07, IRON)
    for z in (1.4, 2.8, 4.2):
        box(mast, (-0.3, -0.3, z), (0.3, 0.3, z + 0.06), IRON, underside=True)
    beam(mast, (0, 0, 5.4), (0, 0, 7.4), 0.05, WHITE)
