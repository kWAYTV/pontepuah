"""The raised lawn around the Cruz dos Caídos, at the end of the Gran Vía de Montero Ríos: its stone walls, the steps, the railing and the six flagpoles."""
from shapes.facades import iron_rail
from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import beam, box, prism
from shapes.stonework import ashlar
from shapes.walls import along
from sites.corridor import corridor
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, plan_of

# Seen from the promenade, u runs along the front wall from left to right and v towards the river.
world = plan_of((-429.4, 136.0), (-439.9, 124.8))
WIDTH = 15.35
LAWN = [(0, 0), (WIDTH, 0), (15.8, 14.1), (0.1, 7.7)]
MIDDLE = 7.2
GATE = 1.1

# Six steps on three sides, each one wider than the one above.
STEPS, RISE, TREAD = 6, 0.19, 0.36
TOP_STEP = 1.65

SITE = Site(x=-436, z=133.5)
GROUND = Ground("explanada-cruz-caidos", SITE)
PROMENADE = GROUND.at(*world(MIDDLE, -2))
LEVEL = PROMENADE + STEPS * RISE

STONE, STONE_LIGHT = srgb("8f8674"), srgb("a89d88")
GRASS, PAVING = srgb("7f9440"), srgb("b5ab98")
RAILING = srgb("5d6164")
POLE, RUSTY = srgb("d9d9d4"), srgb("9a5f42")
WALL = 0.35


def outline():
    """Where the railing stops people: all the way round, except at the gate."""
    a, b, c, d = LAWN
    return [(MIDDLE - GATE, 0), a, d, c, b, (MIDDLE + GATE, 0)]


def walkways():
    walkway = Walkway(SITE, world, LEVEL)
    walkway.floor(*((*corner, 0) for corner in LAWN))
    reach = TREAD * (STEPS - 1)
    low = -STEPS * RISE
    left, right = MIDDLE - TOP_STEP, MIDDLE + TOP_STEP
    walkway.floor((left - reach, -reach - TREAD, low), (right + reach, -reach - TREAD, low), (right, -TREAD, 0), (left, -TREAD, 0))
    walkway.floor((left, -TREAD, 0), (right, -TREAD, 0), (right, 0, 0), (left, 0, 0))
    walkway.rail(*((*point, 0) for point in outline()))


walkways()
SITE.collision = corridor([world(*point) for point in outline()], 0.12)


def build():
    model = Model()
    plan = along(model, SITE.local(*world(0, 0)), SITE.local(*world(10, 0)), LEVEL)[0]
    lawn(plan)
    steps(plan)
    railing(plan)
    for side in (-1, 1):
        for i in range(3):
            flagpole(plan, MIDDLE + side * (4.9 + i * 0.85), 6.3, 0.35 if side > 0 and i == 2 else 0)
    return {"explanada-cruz-caidos": model}


def lawn(plan):
    prism(plan, LAWN, -5, 0, STONE, lid=False)
    plan.face([(*corner, 0) for corner in LAWN], GRASS)
    plan.face([(MIDDLE - 1.6, 0, 0.02), (MIDDLE + 1.6, 0, 0.02), (MIDDLE + 4.3, 3.2, 0.02), (MIDDLE + 4.3, 7.3, 0.02), (MIDDLE - 4.3, 7.3, 0.02), (MIDDLE - 4.3, 3.2, 0.02)], PAVING)
    for a, b in zip(LAWN, [*LAWN[1:], LAWN[0]]):
        wall, length = along(plan, a, b)
        ashlar(wall, 0, length, -4.5, -0.12, course=0.38, block=0.8)
        box(wall, (-0.06, -0.08, -0.12), (length + 0.06, WALL, 0.08), STONE_LIGHT, underside=True)


def steps(plan):
    for i in range(STEPS):
        grown = i * TREAD
        top = -i * RISE
        box(plan, (MIDDLE - TOP_STEP - grown, -TREAD - grown, -STEPS * RISE - 0.6), (MIDDLE + TOP_STEP + grown, 0.1, top), STONE)
        box(plan, (MIDDLE - TOP_STEP - grown - 0.03, -TREAD - grown - 0.03, top - 0.08), (MIDDLE + TOP_STEP + grown + 0.03, 0.1, top + 0.004), STONE_LIGHT, underside=True)


def railing(plan):
    line = outline()
    for a, b in zip(line, line[1:]):
        wall, length = along(plan, a, b)
        iron_rail(wall, 0, length, 0, 0.08, height=0.95, spacing=0.14)
    for side in (-1, 1):
        u = MIDDLE + side * GATE
        box(plan, (u - 0.05, -0.05, 0), (u + 0.05, 0.05, 1.15), RAILING)
        leaf = along(plan, (u, 0.05), (u + side * 0.15, GATE + 0.05))[0]
        iron_rail(leaf, 0, GATE, 0, 0.05, height=0.95, spacing=0.14)


def flagpole(plan, u, v, lean):
    beam(plan, (u, v, -0.1), (u + lean * 0.3, v, 2.4), 0.11, RUSTY if int(u) % 2 else POLE, sides=8)
    beam(plan, (u + lean * 0.3, v, 2.4), (u + lean, v, 7.2), 0.075, POLE, sides=8)
