"""What children climb, swing and slide on, in wood with coloured panels."""
from math import cos, pi, sin

from shapes.limbs import pipe, torus
from shapes.outlines import circle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, lathe
from shapes.walls import along

WOOD, WOOD_PALE, PINE = srgb("8a5230"), srgb("b27d4a"), srgb("c49a55")
GREEN, YELLOW, RED, BLUE = srgb("1f5a50"), srgb("d8a928"), srgb("b5352c"), srgb("3d7fb0")
STEEL, ROPE, RUBBER = srgb("c3c9cc"), srgb("3f6a6e"), srgb("2a2c2e")
ORANGE = srgb("e0762c")
CAP_RED = srgb("b8402f")


def post(model, x, y, top, bottom=-0.3):
    beam(model, (x, y, bottom), (x, y, top), 0.13, WOOD, sides=8)


def two_sided(model, points, color):
    model.face(points, color)
    model.face(points[::-1], color)


def slide(model, height, reach):
    """Goes down towards -y from a platform that high."""
    path = [(0, height), (-0.35, height), (-reach * 0.72, 0.42), (-reach, 0.3)]
    for (y0, z0), (y1, z1) in zip(path, path[1:]):
        two_sided(model, [(-0.24, y0, z0), (-0.24, y1, z1), (0.24, y1, z1), (0.24, y0, z0)], STEEL)
        for x in (-0.24, 0.24):
            two_sided(model, [(x, y0, z0), (x, y1, z1), (x, y1, z1 + 0.18), (x, y0, z0 + 0.18)], BLUE)
    beam(model, (0, -reach + 0.1, 0.28), (0, -reach + 0.1, 0), 0.08, STEEL)


def swing(model, width, seats, height=2.4):
    """Two wooden legs at each end and a steel bar. The seats hang along x."""
    half = width / 2
    beam(model, (-half - 0.1, 0, height), (half + 0.1, 0, height), 0.11, STEEL, sides=8)
    for side in (-1, 1):
        for y in (-0.95, 0.95):
            beam(model, (side * (half + 0.25), y, -0.1), (side * half, 0, height + 0.08), 0.13, WOOD_PALE, sides=6)
    for i in range(seats):
        x = -half + width * (i + 0.5) / seats
        for dx in (-0.22, 0.22):
            beam(model, (x + dx, 0, height), (x + dx, 0.06, 0.5), 0.018, STEEL, sides=3, caps=False)
        box(model, (x - 0.24, -0.06, 0.46), (x + 0.24, 0.16, 0.5), RUBBER, underside=True)


def nest_swing(model):
    """One wide round seat of ropes."""
    swing(model, 2.9, 0)
    torus(model, (0, 0, 0.5), 0.55, 0.05, RUBBER, sides=16)
    for i in range(5):
        offset = -0.4 + i * 0.2
        half = (0.3 - offset * offset) ** 0.5
        beam(model, (offset, -half, 0.49), (offset, half, 0.49), 0.02, ROPE, sides=3, caps=False)
        beam(model, (-half, offset, 0.49), (half, offset, 0.49), 0.02, ROPE, sides=3, caps=False)
    for x in (-0.4, 0.4):
        for y in (-0.38, 0.38):
            beam(model, (x, y, 0.5), (x * 1.6, 0, 2.4), 0.018, STEEL, sides=3, caps=False)


def pirate_ship(model):
    """Its prow looks towards -y. A deck on posts, a cabin, the mast and a slide on the left side."""
    deck = 1.35
    half, stern, bow = 1.15, 3.2, -1.6
    tip, rail = -4.1, 2.35
    for side in (-1, 1):
        x = side * half
        hull = [(x, bow, 0.35), (0, tip + 0.9, 0.02), (0, tip, rail + 0.55), (x, bow, rail)]
        two_sided(model, hull, WOOD)
        for share in (0.3, 0.55, 0.8):
            low, high = 0.35 + (rail - 0.35) * share, 0.02 + (rail + 0.53) * share
            end = tip + 0.9 - 0.9 * share
            beam(model, (x * 1.02, bow, low), (side * 0.02, end, high), 0.03, srgb("6d3f25"), sides=3, caps=False)
        beam(model, (x, bow, rail), (0, tip, rail + 0.55), 0.14, GREEN)
        for y in (bow, 0, 1.6, stern):
            post(model, x, y, rail + 0.1 if y != 1.6 else 3.4)
        if side > 0:
            planks(model, x, bow, stern, deck)
        else:
            planks(model, x, bow, 0, deck)
            planks(model, x, 1.6, stern, deck)
    anchor(model)
    box(model, (-half, bow, deck - 0.1), (half, stern, deck), WOOD_PALE, underside=True)
    planks_across(model, stern, half, deck)
    cabin(model, half, 1.6, stern)
    beam(model, (0, 0.6, 0), (0, 0.6, 6.6), 0.2, WOOD_PALE, sides=8, end_thickness=0.12)
    beam(model, (-1.5, 0.6, 5.3), (1.5, 0.6, 5.3), 0.12, WOOD_PALE, sides=6)
    beam(model, (-0.9, 0.6, 3.9), (0.9, 0.6, 3.9), 0.1, WOOD_PALE, sides=6)
    for x in (-half, half):
        for y in (bow, stern):
            beam(model, (x, y, rail), (0, 0.6, 5.3), 0.025, ROPE, sides=3, caps=False)
    slide(model.at(-half, 0.8, 0, -90), deck, 3.1)
    net(model.at(half, 0.1))


def planks(model, x, start, end, deck):
    """A railing of upright boards, yellow with a few green ones."""
    count = round((end - start) / 0.17)
    for i in range(count):
        y = start + (end - start) * (i + 0.5) / count
        two_sided(model, [(x, y - 0.06, deck - 0.05), (x, y + 0.06, deck - 0.05), (x, y + 0.06, deck + 0.85), (x, y - 0.06, deck + 0.85)], GREEN if i % 6 == 2 else YELLOW)
    beam(model, (x, start, deck + 0.9), (x, end, deck + 0.9), 0.1, GREEN)


def planks_across(model, y, half, deck):
    side = model.at(0, y, 0, 90)
    planks(side, 0, -half, half, deck)


def anchor(model):
    """Painted on both sides of the prow."""
    bow, tip = -1.6, -4.1
    for left, right in (((-1.15, bow), (0, tip)), ((0, tip), (1.15, bow))):
        wall, length = along(model, left, right, 1.6)
        for a, b in (((0, 0.35), (0, -0.35)), ((-0.18, 0.18), (0.18, 0.18)), ((-0.3, -0.12), (0, -0.38)), ((0.3, -0.12), (0, -0.38))):
            beam(wall, (length / 2 + a[0], -0.08, a[1]), (length / 2 + b[0], -0.08, b[1]), 0.06, RED)


def cabin(model, half, front, back):
    """A dark roof that leans over the stern."""
    two_sided(model, [(-half - 0.25, front - 0.35, 3.3), (half + 0.25, front - 0.35, 3.3), (half + 0.25, back + 0.35, 3.75), (-half - 0.25, back + 0.35, 3.75)], srgb("3a3f42"))
    for x in (-half, half):
        post(model, x, back, 3.7)
    wall = model.at(0, front)
    box(wall, (-half, -0.05, 2.5), (half, 0.05, 3.3), GREEN, underside=True)
    wall.face([(x, -0.06, 2.9 + z) for x, z in circle(0.26, 12)], WHITE)


def net(model):
    """Ropes up to the deck on the +x side."""
    for i in range(6):
        y = -1.2 + i * 0.5
        beam(model, (1.3, y, 0), (0.05, y * 0.9, 1.4), 0.025, ROPE, sides=3, caps=False)
    for i in range(1, 5):
        share = i / 5
        beam(model, (1.3 - 1.25 * share, -1.2 + 0.1 * share, 1.4 * share), (1.3 - 1.25 * share, 1.3 - 0.1 * share, 1.4 * share), 0.025, ROPE, sides=3, caps=False)


def slide_tower(model, roof=RED):
    """A lookout with a small roof, a flag and a slide towards -y."""
    deck = 1.5
    for x in (-0.6, 0.6):
        for y in (-0.6, 0.6):
            post(model, x, y, 3.0)
    box(model, (-0.65, -0.65, deck - 0.08), (0.65, 0.65, deck), WOOD_PALE, underside=True)
    two_sided(model, [(-0.95, -0.9, 2.95), (0.95, -0.9, 2.95), (0.95, 0.9, 3.35), (-0.95, 0.9, 3.35)], roof)
    for x in (-0.6, 0.6):
        two_sided(model, [(x, -0.6, deck), (x, 0.6, deck), (x, 0.6, deck + 0.75), (x, -0.6, deck + 0.75)], WHITE if x < 0 else RED)
    beam(model, (0.6, 0.6, 3.0), (0.6, 0.6, 4.1), 0.06, WOOD_PALE)
    two_sided(model, [(0.6, 0.6, 3.75), (0.25, 0.5, 3.85), (0.0, 0.6, 3.75), (0.2, 0.55, 4.0), (0.6, 0.6, 4.05)], ORANGE)
    slide(model.at(0, -0.6), deck, 2.9)
    for side in (-0.4, 0.4):
        beam(model, (side, 1.7, 0), (side, 0.65, deck), 0.08, WOOD)
    for i in range(1, 6):
        share = i / 6
        box(model, (-0.4, 1.7 - 1.05 * share - 0.08, deck * share - 0.03), (0.4, 1.7 - 1.05 * share + 0.08, deck * share + 0.02), WOOD_PALE, underside=True)


def balance_trail(model):
    """Eleven metres along x: a ramp, a beam, a bridge of ropes, planks and a wavy red rail."""
    box_ramp(model, -5.5, -3.9, 0, 0.55, WOOD_PALE)
    for x in (-3.9, -2.2, 0.2, 2.4, 4.0):
        for y in (-0.55, 0.55):
            post(model, x, y, 1.45)
    box(model, (-3.9, -0.12, 0.45), (-2.2, 0.12, 0.55), BLUE, underside=True)
    for y in (-0.55, 0.55):
        beam(model, (-2.2, y, 0.5), (0.2, y, 0.5), 0.05, WOOD)
        beam(model, (0.2, y, 1.2), (2.4, y, 1.2), 0.06, GREEN)
    for i in range(9):
        x = -2.1 + i * 0.27
        beam(model, (x, -0.55, 0.5), (x + 0.1, 0.55, 0.5), 0.025, ROPE, sides=3, caps=False)
        beam(model, (x, 0.55, 0.5), (x + 0.1, -0.55, 0.5), 0.025, ROPE, sides=3, caps=False)
    box(model, (0.2, -0.5, 0.45), (2.4, 0.5, 0.55), WOOD_PALE, underside=True)
    pipe(model, [(2.4 + 0.32 * i, -0.55, 1.1 + 0.14 * sin(i * pi / 2)) for i in range(6)], 0.03, RED, sides=5)
    box_ramp(model, 5.5, 4.0, 0, 0.55, BLUE)
    box(model, (2.4, -0.12, 0.45), (4.0, 0.12, 0.55), WOOD_PALE, underside=True)


def box_ramp(model, low_x, high_x, low, high, color):
    two_sided(model, [(low_x, -0.5, low + 0.03), (high_x, -0.5, high), (high_x, 0.5, high), (low_x, 0.5, low + 0.03)], color)


def play_ring(model, radius=3.55):
    """A round of posts with game boards and nets on a blue pad with coloured edges."""
    pad(model, radius)
    lathe(model, [(0.95, 0.04), (0.95, 0.3), (0.8, 0.42), (0, 0.5)], 18, WHITE)
    sides, reach = 10, radius - 0.55
    corners = [(reach * cos(2 * pi * i / sides), reach * sin(2 * pi * i / sides)) for i in range(sides)]
    for x, y in corners:
        post(model, x, y, 1.35)
    for i, (a, b) in enumerate(zip(corners, [*corners[1:], corners[0]])):
        if i in (2, 7):
            continue
        two_sided(model, [(*a, 0.55), (*b, 0.55), (*b, 1.15), (*a, 1.15)], WHITE if i % 2 else YELLOW)


def pad(model, radius, height=0.05):
    """Soft blue flooring a hand above the lawn, with an edge in reds and blues."""
    sides = 24
    for i in range(sides):
        a, b = 2 * pi * i / sides, 2 * pi * (i + 1) / sides
        color = (srgb("b3625c"), srgb("8fa9c8"), srgb("6f8fbb"), srgb("c9c4c4"))[i // 2 % 4]
        for inner, outer, fill in ((0, radius - 0.5, srgb("5d83b5")), (radius - 0.5, radius, color)):
            points = [(r * cos(t), r * sin(t), height) for r, t in ((inner, a), (outer, a), (outer, b), (inner, b))]
            model.face(points[1:] if inner == 0 else points, fill)
        model.face([(radius * cos(a), radius * sin(a), -0.3), (radius * cos(b), radius * sin(b), -0.3), (radius * cos(b), radius * sin(b), height), (radius * cos(a), radius * sin(a), height)], color)


def mushroom(model, height):
    """A stump to sit on, under a red cap."""
    lathe(model, [(0.1, 0), (0.1, height - 0.1)], 8, srgb("5b4330"))
    lathe(model, [(0.22, height - 0.12), (0.24, height - 0.05), (0.15, height + 0.06), (0, height + 0.1)], 10, CAP_RED)


def stump(model, height=0.32):
    lathe(model, [(0.16, 0), (0.16, height), (0, height)], 10, srgb("3a3330"))


def spring_toy(model, color):
    lathe(model, [(0.12, 0), (0.09, 0.12), (0.12, 0.24), (0.09, 0.36), (0.1, 0.42)], 8, STEEL)
    box(model, (-0.14, -0.42, 0.42), (0.14, 0.42, 0.56), color, underside=True)
    two_sided(model, [(0, -0.42, 0.5), (0, -0.12, 0.5), (0, -0.2, 0.98), (0, -0.5, 0.9)], color)
    beam(model, (-0.2, -0.22, 0.78), (0.2, -0.22, 0.78), 0.03, STEEL)


def picket_fence(wall, length):
    """New pine boards with round tops, a metre high, on a frame whose x runs along the fence."""
    for v in (0.28, 0.7):
        beam(wall, (0, 0.03, v), (length, 0.03, v), 0.07, PINE, caps=False)
    count = max(1, round(length / 0.19))
    for i in range(count):
        u = length * (i + 0.5) / count
        outline = [(u - 0.05, 0.04), (u + 0.05, 0.04), (u + 0.05, 0.92), (u, 0.98), (u - 0.05, 0.92)]
        wall.face([(x, -0.02, z) for x, z in outline], PINE)
        wall.face([(x, 0.0, z) for x, z in reversed(outline)], PINE)
    for u in (0, length):
        box(wall, (u - 0.05, -0.05, -0.3), (u + 0.05, 0.07, 1.08), WOOD_PALE)
