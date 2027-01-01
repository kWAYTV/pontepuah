"""The door of the Policía Autonómica, in a corner of polished granite under the overhang of the Xunta's offices on Rúa do Espincelo. The offices themselves belong to the city."""
from random import Random

from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, lathe
from shapes.walls import along, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import plan_of, solid

# The ground floor of the offices on the street, from its north end as seen from outside.
NORTH, SOUTH = (-108.77, 726.72), (-107.73, 734.11)
world = plan_of(NORTH, SOUTH)
LENGTH, HEIGHT = 7.46, 3.5
FACE, RETURN, OVERHANG = 0.3, 1.3, 1.7
DOOR, DOOR_WIDTH = 5.3, 1.75

SITE = Site(
    x=-108.25,
    z=730.4,
    references=[],
    collision=[solid(world, [(0, -FACE), (LENGTH, -FACE), (LENGTH, 0.1), (0, 0.1)]), solid(world, [(6.25, -RETURN), (LENGTH, -RETURN), (LENGTH, 0), (6.25, 0)])],
)
GROUND = Ground("policia-autonomica", SITE)

GRANITES = [srgb("77736b"), srgb("6e6b65"), srgb("807b72")]
JOINT, BLACK = srgb("35332f"), srgb("17181a")
FRAME, GLASS, INSIDE = srgb("45484a"), srgb("36423f"), srgb("7f7f74")
SOFFIT = srgb("4f4d4a")
STEEL = srgb("b5babb")
XUNTA_BLUE, GOLD = srgb("2f79c2"), srgb("d8c9a0")


def build():
    model = Model()
    foot = GROUND.at(*world(DOOR, -FACE - 0.3))
    wall = along(model, SITE.local(*NORTH), SITE.local(*SOUTH), foot)[0].at(0, -FACE)
    chance = Random(2)
    granite(wall, 0, LENGTH, chance)
    corner(wall, chance)
    door(wall)
    box(wall, (-0.1, -OVERHANG, HEIGHT), (LENGTH + 0.1, FACE, HEIGHT + 0.3), SOFFIT, underside=True)
    for i in range(1, 7):
        wall.face([(i * 1.05 + 0.03, -OVERHANG, HEIGHT - 0.01), (i * 1.05, -OVERHANG, HEIGHT - 0.01), (i * 1.05, 0, HEIGHT - 0.01), (i * 1.05 + 0.03, 0, HEIGHT - 0.01)], JOINT)
    for u, turned in ((0, True), (LENGTH, False)):
        end = [(u, 0, -1), (u, FACE, -1), (u, FACE, HEIGHT), (u, 0, HEIGHT)]
        wall.face(end[::-1] if turned else end, GRANITES[1])
    bin_on_legs(wall.at(3.6, -0.35))
    return {"policia-autonomica": model}


def granite(wall, start, end, chance):
    """Big polished slabs in three courses."""
    wall.face([(start, 0, -1), (end, 0, -1), (end, 0, HEIGHT), (start, 0, HEIGHT)], JOINT)
    for row, (low, high) in enumerate(((-1, 0.98), (1, 2.02), (2.04, HEIGHT))):
        edges = [start] + [u for u in (k * 1.45 + row % 2 * 0.7 for k in range(1, 6)) if start + 0.3 < u < end - 0.3] + [end]
        for a, b in zip(edges, edges[1:]):
            panel(wall, [(a + 0.01, low), (b - 0.01, low), (b - 0.01, high), (a + 0.01, high)], chance.choice(GRANITES), 0.015)


def corner(wall, chance):
    """The wall that comes forward on the right of the door."""
    depth = RETURN - FACE
    side = wall.at(6.25, 0, 0, -90)
    granite(side, 0, depth, chance)
    granite(wall.at(0, -depth), 6.25, LENGTH, chance)
    wall.face([(LENGTH, -depth, -1), (LENGTH, 0, -1), (LENGTH, 0, HEIGHT), (LENGTH, -depth, HEIGHT)], GRANITES[0])
    panel(side, rectangle(0.16, 0.34, 0.72, 1.65), srgb("e3c62c"), 0.03)


def door(wall):
    panel(wall, rectangle(DOOR_WIDTH, HEIGHT - 2.35, DOOR, 2.35), BLACK, 0.04)
    lettering(wall, "POLICIA", DOOR, 2.56, 0.24, WHITE, 0.05)
    panel(wall, rectangle(0.16, 0.24, DOOR - 0.72, 3.08), XUNTA_BLUE, 0.05)
    panel(wall, rectangle(0.07, 0.12, DOOR - 0.72, 3.13), GOLD, 0.06)
    lettering(wall, "XUNTA DE GALICIA", DOOR - 0.06, 3.2, 0.085, WHITE, 0.05)
    panel(wall, rectangle(0.9, 0.025, DOOR - 0.08, 3.12), STEEL, 0.05)
    badge = [(DOOR + 0.69, 3.06), (DOOR + 0.77, 3.14), (DOOR + 0.77, 3.24), (DOOR + 0.69, 3.34), (DOOR + 0.61, 3.24), (DOOR + 0.61, 3.14)]
    panel(wall, badge, srgb("d9c8c0"), 0.05)
    panel(wall, rectangle(DOOR_WIDTH, 2.35, DOOR, 0), FRAME, 0.04)
    for side in (-1, 1):
        u = DOOR + side * 0.42
        panel(wall, rectangle(0.66, 2.05, u, 0.13), GLASS, 0.055)
        panel(wall, rectangle(0.22, 1.6, u + 0.12, 0.5), INSIDE, 0.06)
        box(wall, (DOOR + side * 0.06 - 0.015, -0.12, 0.85), (DOOR + side * 0.06 + 0.015, -0.05, 1.3), STEEL, underside=True)


def bin_on_legs(at):
    for u in (-0.24, 0.24):
        beam(at, (u, 0, 0), (u, 0, 0.85), 0.025, STEEL)
    lathe(at.at(0, 0, 0), [(0, 0.66), (0.22, 0.68), (0.25, 0.78), (0.25, 0.86), (0.18, 0.86), (0, 0.8)], 10, STEEL)
