"""What closes the grounds of the Garda Civil: a granite wall with the guard house, green wire fences, and the gate, which stands open."""
from shapes.lettering import lettering
from shapes.outlines import rectangle
from shapes.palette import GLASS, WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.walls import along, panel
from sites.corridor import corridor

GUARD_HOUSE = [(-641.85, -656.09), (-640.75, -659.87), (-633.82, -657.98), (-635.55, -654.36)]
# Seen from outside, from left to right.
STONE = [(-640.75, -659.87), (-653.76, -664.71), (-667.81, -668.53), (-676.42, -669.28), (-686.45, -668.46), (-695.59, -665.68), (-710.34, -657.81), (-713.97, -654.61), (-715.17, -650.32)]
WIRE = [
    [(-715.17, -650.32), (-715.3, -618.63), (-715.51, -572.07), (-609.89, -532.49)],
    [(-609.89, -532.49), (-584.06, -606.21), (-577.24, -610.65), (-565.77, -641.67), (-571.04, -643.03), (-621, -655.9)],
]
GATE = [(-621, -655.9), (-632.8, -658.95)]
SIGN_POST, FLAG_POST = (-636.5, -662), (-584, -641)
STONE_HEIGHT, WIRE_HEIGHT = 2.5, 2

GRANITE = [srgb("a39886"), srgb("958a79"), srgb("ada392")]
JOINT = srgb("7d7466")
GREEN = srgb("1f6a45")
CORPS = srgb("0f5b46")
GOLD = srgb("d9b64a")
SPAIN_YELLOW, RED = srgb("f0c419"), srgb("b02a24")


def solids():
    return [GUARD_HOUSE, *corridor(STONE, 0.25), *[ring for line in WIRE for ring in corridor(line, 0.1)], *[[(x - 0.15, z - 0.15), (x + 0.15, z - 0.15), (x + 0.15, z + 0.15), (x - 0.15, z + 0.15)] for x, z in (SIGN_POST, FLAG_POST)]]


def draw(model, site, ground):
    guard_house(model, site, ground)
    for i, (start, end) in enumerate(zip(STONE, STONE[1:])):
        stone_wall(model, site, ground, start, end, i)
    for line in WIRE:
        for start, end in zip(line, line[1:]):
            wire(model, site, ground, start, end)
    open_gate(model, site, ground)
    sign_post(model.at(*site.local(*SIGN_POST), ground.at(*SIGN_POST), 12))
    flag(model.at(*site.local(*FLAG_POST), ground.at(*FLAG_POST), 20))


def guard_house(model, site, ground):
    """Granite with a wide window next to the gate and a flat roof."""
    ring = site.ring(GUARD_HOUSE)
    foot = ground.at(-637.5, -657)
    at = model.at(0, 0, foot)
    prism(at, ring, -0.8, 2.95, GRANITE[0])
    prism(at, [(x * 1.04 - sum(p[0] for p in ring) * 0.01, y * 1.04 - sum(p[1] for p in ring) * 0.01) for x, y in ring], 2.95, 3.2, srgb("b7b8b4"), underside=True)
    street, length = along(model, ring[2], ring[1], foot)
    panel(street, rectangle(2.7, 1.5, 1.6, 1.05), WHITE, 0.03)
    panel(street, rectangle(2.5, 1.3, 1.6, 1.15), GLASS, 0.05)
    for v in (0.5, 1, 1.5, 2, 2.5):
        panel(street, [(3.2, v), (length, v), (length, v + 0.03), (3.2, v + 0.03)], JOINT, 0.02)
    gate, length = along(model, ring[3], ring[2], foot)
    panel(gate, rectangle(1, 2.1, 1.1, 0), srgb("5c4038"), 0.04)
    panel(gate, rectangle(1.6, 1.3, length - 1.1, 1.15), WHITE, 0.03)
    panel(gate, rectangle(1.45, 1.15, length - 1.1, 1.22), GLASS, 0.05)


def stone_wall(model, site, ground, start, end, index):
    low = min(ground.at(*start), ground.at(*end))
    wall, length = along(model, site.local(*start), site.local(*end), low)
    box(wall, (-0.1, -0.2, -0.6), (length + 0.1, 0.2, STONE_HEIGHT), GRANITE[index % 3])
    box(wall, (-0.1, -0.26, STONE_HEIGHT), (length + 0.1, 0.26, STONE_HEIGHT + 0.14), GRANITE[2], underside=True)
    for k in range(1, 5):
        panel(wall, [(0, k * 0.5), (length, k * 0.5), (length, k * 0.5 + 0.03), (0, k * 0.5 + 0.03)], JOINT, 0.22)
        for i in range(int(length / 1.4)):
            panel(wall, rectangle(0.03, 0.5, 0.6 + i * 1.4 + k % 2 * 0.7, k * 0.5 - 0.5), JOINT, 0.22)
    if index == 0:
        # The yellow plate of the Government next to the guard house.
        panel(wall, rectangle(2.5, 1, 2.6, 1.1), SPAIN_YELLOW, 0.24)
        panel(wall, rectangle(0.35, 0.5, 1.8, 1.35), RED, 0.25)
        for v in (1.45, 1.68):
            panel(wall, rectangle(1.2, 0.08, 2.9, v), srgb("3a3320"), 0.25)


def wire(model, site, ground, start, end):
    """Green posts and wires that follow the slope."""
    length = ((end[0] - start[0]) ** 2 + (end[1] - start[1]) ** 2) ** 0.5
    count = max(1, round(length / 4))
    points = []
    for i in range(count + 1):
        x, z = (start[k] + (end[k] - start[k]) * i / count for k in (0, 1))
        points.append((*site.local(x, z), ground.at(x, z)))
    for x, y, foot in points:
        beam(model, (x, y, foot - 0.3), (x, y, foot + WIRE_HEIGHT + 0.05), 0.09, GREEN)
    for (x0, y0, z0), (x1, y1, z1) in zip(points, points[1:]):
        for v in (0.1, 0.55, 1, 1.5, WIRE_HEIGHT):
            beam(model, (x0, y0, z0 + v), (x1, y1, z1 + v), 0.05 if v in (0.1, WIRE_HEIGHT) else 0.022, GREEN, sides=3, caps=False)


def open_gate(model, site, ground):
    """Two thick posts, and the leaf slid back along the fence."""
    a, b = (site.local(*point) for point in GATE)
    foot = ground.at(*GATE[0])
    for point in (a, b):
        box(model.at(*point, foot), (-0.12, -0.12, -0.4), (0.12, 0.12, 2.5), GREEN)
    leaf, _ = along(model, a, b, foot)
    for v in (0.15, 1.05, 2):
        beam(leaf, (-10.5, 0.3, v), (-0.2, 0.3, v), 0.07, GREEN)
    for i in range(22):
        u = -10.5 + i * 10.3 / 21
        beam(leaf, (u, 0.3, 0.15), (u, 0.3, 2), 0.035, GREEN, sides=3, caps=False)
    for i in range(3):
        beam(leaf, (-10.5 + i * 3.43, 0.3, 0.15), (-7.07 + i * 3.43, 0.3, 2), 0.05, GREEN)


def sign_post(at):
    """The green square of the corps with its sword and rods, lit at night."""
    beam(at, (0, 0, -0.3), (0, 0, 5.2), 0.14, srgb("b9bebf"), sides=6)
    box(at, (0.12, -0.12, 3.7), (1.42, 0.12, 5), CORPS, underside=True)
    for face in (at.at(0.77, -0.12), at.at(0.77, 0.12, 0, 180)):
        for points in ([(-0.3, 4.25), (-0.24, 4.2), (0.3, 4.72), (0.25, 4.78)], [(0.2, 4.2), (0.28, 4.28), (-0.16, 4.8), (-0.24, 4.72)]):
            panel(face, points, GOLD, 0.01)
        panel(face, rectangle(0.22, 0.12, 0, 4.78), GOLD, 0.01)
        lettering(face, "GUARDIA CIVIL", 0, 3.9, 0.11, GOLD, 0.01)


def flag(at):
    beam(at, (0, 0, -0.3), (0, 0, 11), 0.12, WHITE, sides=6)
    for low, high, color in ((8.9, 9.35, RED), (9.35, 10.25, SPAIN_YELLOW), (10.25, 10.7, RED)):
        for (x0, y0), (x1, y1) in (((0.06, 0), (1.1, 0.2)), ((1.1, 0.2), (2.5, -0.05))):
            cloth = [(x0, y0, low - x0 * 0.1), (x1, y1, low - x1 * 0.1), (x1, y1, high - x1 * 0.1), (x0, y0, high - x0 * 0.1)]
            at.face(cloth, color)
            at.face(cloth[::-1], color)
