"""Conservatorio Profesional de Música Manuel Quiroga: concrete panels cut by narrow windows in green, blue and yellow, a glazed entrance at the top of dark steps, and the rusted steel sign on the lawn."""
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import anticlockwise, edges, rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, prism
from shapes.walls import along, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, plan_of, solid

# Along the avenue from the north corner (u), and into the building (v).
NORTH, SOUTH = (1242.1, 587.2), (1206.5, 650.2)
world = plan_of(NORTH, SOUTH)
MAIN, LINK, SOUTH_BLOCK = (0, 54.6), (54.6, 57.5), (57.5, 72.4)
DEPTH, SOUTH_DEPTH = 12.54, 11
LINK_FRONT, LINK_BACK = 3.1, 6.15
AUDITORIUM = [(1242.1, 615.9), (1259.9, 622.9), (1254.8, 635.8), (1237.1, 628.9)]
LOW_ROOMS = [
    ([(1255, 596.8), (1260.3, 599.8), (1253.6, 611.6), (1248.3, 608.6)], 54.2),
    ([(1262.9, 601.9), (1273.3, 608.7), (1263.6, 623.6), (1253.2, 616.8)], 56.2),
]

SITE = Site(
    x=1232,
    z=620,
    references=["0672901NG3907S"],
    collision=[
        solid(world, rectangle(MAIN[1], DEPTH, MAIN[1] / 2, 0)),
        solid(world, [(LINK[0], LINK_FRONT), (LINK[1], LINK_FRONT), (LINK[1], LINK_BACK), (LINK[0], LINK_BACK)]),
        solid(world, [(SOUTH_BLOCK[0], 0), (SOUTH_BLOCK[1], 0), (SOUTH_BLOCK[1], SOUTH_DEPTH), (SOUTH_BLOCK[0], SOUTH_DEPTH)]),
        AUDITORIUM,
        *(ring for ring, _ in LOW_ROOMS),
    ],
)
GROUND = Ground("conservatorio", SITE)

# Heights are metres above the sea. The avenue goes down towards the south, so a lower floor shows there.
FOOT, ENTRANCE, STOREY = 44, 49.3, 3.6
LEVELS = [ENTRANCE - STOREY, ENTRANCE, ENTRANCE + STOREY, ENTRANCE + 2 * STOREY]
LOW_EAVES, EAVES = 59.7, 60.5
GLAZED = (18.6, 22.3)
STEPS, TREAD, RISER = 11, 0.34, 0.155
LANDING = 3
STAIRS = (18.9, 26.4)
LAWN_WIDTH = 6

CONCRETE, JOINT = srgb("b9bcbf"), srgb("8b8f92")
GREEN, BLUE, YELLOW = srgb("4e9a35"), srgb("4a67a6"), srgb("efae1c")
PANE, SKY_PANE = srgb("4a6a74"), srgb("93a9b5")
ROOF, EDGE = srgb("b7babd"), srgb("878c90")
SLATE, SLATE_LIGHT = srgb("4c5052"), srgb("5b6062")
RUST, RUST_DARK = srgb("664238"), srgb("2c1a16")
LAWN = srgb("7f8c48")
PLAQUE = srgb("1f7fc4")

# Windows of the avenue front: middle, width and colour, from the lowest storey up.
WINDOWS = [
    [(27.3, 0.8, YELLOW), (29.2, 0.8, YELLOW), (33, 0.8, GREEN), (36.2, 0.8, YELLOW), (38.1, 0.8, YELLOW), (40.7, 0.8, GREEN), (44.5, 0.8, GREEN), (46.4, 0.8, YELLOW), (61.4, 1.1, YELLOW), (66.5, 1.1, YELLOW), (69.4, 0.8, GREEN)],
    [(1.3, 1.1, YELLOW), (5.3, 1.1, YELLOW), (11.1, 1.4, YELLOW), (14.9, 1.4, YELLOW), (26.9, 0.7, GREEN), (28.8, 0.7, GREEN), (32.5, 0.7, GREEN), (35.6, 0.7, GREEN), (37.5, 0.7, BLUE), (40.1, 0.7, BLUE), (45.1, 0.7, GREEN), (47, 0.7, GREEN), (60.4, 0.8, GREEN), (65, 0.8, BLUE), (69, 0.8, GREEN)],
    [(1.8, 0.7, GREEN), (5.3, 1.1, YELLOW), (8.1, 0.7, GREEN), (10.4, 0.7, GREEN), (13.2, 0.7, GREEN), (15.9, 0.7, GREEN), (27.7, 0.7, GREEN), (29.5, 0.7, GREEN), (33.8, 0.7, BLUE), (36.3, 0.7, GREEN), (38.2, 0.7, GREEN), (41.4, 0.7, BLUE), (44.5, 0.7, BLUE), (46.3, 0.7, GREEN), (61.7, 0.8, BLUE), (66.3, 0.8, GREEN), (70.2, 0.8, GREEN)],
    [(2.6, 0.7, BLUE), (5.7, 0.7, BLUE), (10.8, 0.7, BLUE), (16.3, 0.7, BLUE), (27.3, 0.7, GREEN), (29.1, 0.7, GREEN), (32.8, 0.7, GREEN), (35.8, 0.7, GREEN), (37.7, 0.7, GREEN), (40.2, 0.7, BLUE), (45.1, 0.7, GREEN), (47, 0.7, GREEN), (59.5, 0.8, BLUE), (64.2, 0.8, BLUE), (68.8, 0.8, GREEN)],
]


def eaves(u):
    """The roof climbs from the north corner to the glazed entrance, and is level from there."""
    return LOW_EAVES + (EAVES - LOW_EAVES) * min(u / GLAZED[1], 1)


def drawn(u, v):
    return GROUND.at(*world(u, v)) + GROUND.foot


def lawn_strips():
    """The bank of grass from the foot of the front down to the pavement, north of the steps."""
    stops = [-4, 0, 5, 10, 15, STAIRS[0]]
    top = [max(drawn(u, 0) + 0.05, ENTRANCE - 0.1 if u >= 0 else 0) for u in stops]
    foot = [drawn(u, -LAWN_WIDTH) + 0.06 for u in stops]
    for i, (a, b) in enumerate(zip(stops, stops[1:])):
        low_a, low_b, high_b, high_a = (a, -LAWN_WIDTH, foot[i]), (b, -LAWN_WIDTH, foot[i + 1]), (b, 0, top[i + 1]), (a, 0, top[i])
        yield low_a, low_b, high_b
        yield low_a, high_b, high_a


def walkways():
    walkway = Walkway(SITE, world, -GROUND.foot)
    left, right = STAIRS
    low = -LANDING - STEPS * TREAD
    walkway.floor((left, -LANDING, ENTRANCE), (right, -LANDING, ENTRANCE), (right, 0, ENTRANCE), (left, 0, ENTRANCE))
    walkway.floor((left, low, ENTRANCE - STEPS * RISER), (right, low, ENTRANCE - STEPS * RISER), (right, -LANDING, ENTRANCE), (left, -LANDING, ENTRANCE))
    walkway.rail((right, 0, ENTRANCE), (right, -LANDING, ENTRANCE), (right, low, ENTRANCE - STEPS * RISER))
    for triangle in lawn_strips():
        walkway.floor(*triangle)


walkways()


def build():
    model = Model()
    plan = model.at(0, 0, -GROUND.foot)
    front, length = along(plan, SITE.local(*NORTH), SITE.local(*SOUTH))
    blocks(front)
    concrete(front, length, WINDOWS, [MAIN, SOUTH_BLOCK])
    entrance(front)
    back(front)
    ends(front)
    link(front)
    roofs(front)
    low_buildings(plan)
    steps(front)
    for triangle in lawn_strips():
        front.face(triangle, LAWN)
    signs(front)
    return {"conservatorio": model}


def blocks(front):
    bend = GLAZED[1]
    for left, right, depth in ((0, bend, DEPTH), (bend, MAIN[1], DEPTH), (*SOUTH_BLOCK, SOUTH_DEPTH)):
        for u0, v0, u1, v1 in ((left, 0, right, 0), (right, 0, right, depth), (right, depth, left, depth), (left, depth, left, 0)):
            front.face([(u0, v0, FOOT), (u1, v1, FOOT), (u1, v1, eaves(u1)), (u0, v0, eaves(u0))], CONCRETE)


def tall_window(wall, u, width, low, high, color):
    """A coloured frame as high as the storey: a blind panel on top, a small pane and a long one."""
    panel(wall, rectangle(width, high - low, u, low), color, 0.03)
    head = (high - low) * 0.2
    inner = width - 0.16
    pane_top = high - head
    panel(wall, rectangle(inner, 0.6, u, pane_top - 0.6), PANE, 0.045)
    bottom = low + (0.5 if color is YELLOW else 0.08)
    panel(wall, rectangle(inner, pane_top - 0.7 - bottom, u, bottom), PANE, 0.045)


def concrete(wall, length, windows, spans, height=eaves):
    """Panels one storey high with open joints, and the windows between them."""
    for left, right in spans:
        for level in LEVELS[1:]:
            panel(wall, rectangle(right - left, 0.045, (left + right) / 2, level - 0.02), JOINT, 0.02)
    for row, (level, storey) in enumerate(zip(LEVELS, windows)):
        for left, right in spans:
            count = round((right - left) / 3.1)
            for i in range(1, count):
                u = left + (right - left) * (i + (0.3 if row % 2 else 0)) / count
                if all(abs(u - middle) > width / 2 + 0.25 for middle, width, _ in storey):
                    top = level + STOREY if row < 3 else height(u)
                    panel(wall, rectangle(0.035, top - level, u, level), JOINT, 0.02)
        for u, width, color in storey:
            tall_window(wall, u, width, level, level + STOREY if row < 3 else height(u) - 0.02, color)


def entrance(front):
    left, right = GLAZED
    middle, width = (left + right) / 2, right - left
    low = ENTRANCE + 3.05
    panel(front, [(left, ENTRANCE), (right, ENTRANCE), (right, eaves(right)), (left, eaves(left))], SKY_PANE, 0.05)
    for u in (left + 0.05, middle, right - 0.05):
        panel(front, rectangle(0.1, eaves(u) - low, u, low), YELLOW, 0.08)
    for v in (low, low + 1.15, low + 3, low + 4.2, low + 6.1, eaves(left) - 0.1):
        panel(front, rectangle(width, 0.1, middle, v), YELLOW, 0.085)
    porch = front.at(0, -1.5)
    box(front, (left, -1.5, ENTRANCE), (right, 0, ENTRANCE + 2.7), srgb("6f8a92"))
    for u in (left + 0.04, left + 0.9, middle, right - 0.9, right - 0.04):
        panel(porch, rectangle(0.05, 2.7, u, ENTRANCE), EDGE, 0.02)
    panel(porch, rectangle(width, 0.1, middle, ENTRANCE + 1.25), srgb("5fae9c"), 0.02)
    for u in (middle - 0.12, middle + 0.12):
        panel(porch, rectangle(0.07, 0.4, u, ENTRANCE + 0.95), WHITE, 0.05)
    glass = [(left - 0.2, -3, ENTRANCE + 3.25), (right + 0.5, -3, ENTRANCE + 3.25), (right + 0.5, 0, ENTRANCE + 2.8), (left - 0.2, 0, ENTRANCE + 2.8)]
    front.face(glass, srgb("a8c0bd"))
    front.face([(u, v, z - 0.03) for u, v, z in reversed(glass)], srgb("86a19e"))
    for i in range(5):
        u = left + (width + 0.2) * i / 4
        beam(front, (u, 0, ENTRANCE + 2.7), (u, -2.8, ENTRANCE + 3.12), 0.11, WHITE)
    panel(front, rectangle(0.75, 0.5, left - 1, ENTRANCE + 1.5), PLAQUE, 0.05)
    panel(front, rectangle(0.25, 0.2, left - 1.17, ENTRANCE + 1.68), WHITE, 0.06)
    panel(front, rectangle(0.2, 0.24, left - 0.8, ENTRANCE + 1.66), WHITE, 0.06)


def back(front):
    """Not in any photograph: the windows of the front, thinned out."""
    for (left, right), depth in ((MAIN, DEPTH), (SOUTH_BLOCK, SOUTH_DEPTH)):
        wall = front.at(right, depth, 0, 180)
        rows = [[(right - u, width, color) for u, width, color in storey if left < u < right] for storey in WINDOWS]
        concrete(wall, right - left, rows, [(0, right - left)], lambda u, right=right: eaves(right - u))


def ends(front):
    north, south = front.at(0, DEPTH, 0, -90), front.at(SOUTH_BLOCK[1], 0, 0, 90)
    concrete(north, DEPTH, [[], [(3, 1.1, YELLOW)], [(4.2, 0.7, GREEN), (8.8, 0.7, GREEN)], [(6.3, 0.7, BLUE)]], [(0, DEPTH)], lambda _: LOW_EAVES)
    concrete(south, SOUTH_DEPTH, [[(8, 1.1, YELLOW)], [(3, 0.7, GREEN), (7.4, 0.7, BLUE)], [(4.4, 0.7, BLUE), (8.2, 0.7, GREEN)], [(2.6, 0.7, GREEN)]], [(0, SOUTH_DEPTH)], lambda _: EAVES)
    concrete(front.at(MAIN[1], 0, 0, 90), LINK_FRONT, [[]] * 4, [(0, LINK_FRONT)])


def link(front):
    """The glazed stair between the two blocks, in yellow frames."""
    left, right = LINK
    middle, width, top = (left + right) / 2, right - left, EAVES - 0.9
    box(front, (left, LINK_FRONT, FOOT), (right, LINK_BACK, top), SKY_PANE)
    for wall, flip in ((front.at(0, LINK_FRONT), False), (front.at(left + right, LINK_BACK, 0, 180), True)):
        for level in (*LEVELS[1:], top):
            panel(wall, rectangle(width, 0.6, middle, level - 0.6), YELLOW, 0.05)
            panel(wall, rectangle(width, 0.07, middle, level - 1.5), YELLOW, 0.05)
        for u in (left + 0.06, middle, right - 0.06):
            panel(wall, rectangle(0.1, top - FOOT, u, FOOT), YELLOW, 0.06)
    for u in (left - 0.12, right + 0.12):
        beam(front, (u, -0.1, FOOT + 2), (u, -0.1, EAVES), 0.12, EDGE, sides=6)


def roofs(front):
    """Thin metal roofs that reach past the walls."""
    reach, thick = 0.8, 0.22
    for left, right, depth in ((-reach, GLAZED[1], DEPTH), (GLAZED[1], MAIN[1] + reach, DEPTH), (SOUTH_BLOCK[0] - reach, SOUTH_BLOCK[1] + reach, SOUTH_DEPTH)):
        low, high = (LOW_EAVES if left < 0 else EAVES), EAVES
        ring = [(left, -reach, low), (right, -reach, high), (right, depth + reach, high), (left, depth + reach, low)]
        front.face([(u, v, z + thick) for u, v, z in ring], ROOF)
        front.face(ring[::-1], EDGE)
        for a, b in edges(ring):
            front.face([a, b, (b[0], b[1], b[2] + thick), (a[0], a[1], a[2] + thick)], EDGE)
    for u, v in ((6, 7), (37, 5)):
        box(front, (u, v, LOW_EAVES), (u + 3.4, v + 2.2, EAVES + 1.3), CONCRETE)


def low_buildings(plan):
    """The auditorium and the two low buildings behind, known only from above."""
    hall = [SITE.local(*corner) for corner in AUDITORIUM]
    for ring, top in ((hall, 55.9), *(([SITE.local(*corner) for corner in ring], top) for ring, top in LOW_ROOMS)):
        prism(plan, ring, FOOT, top, CONCRETE, lid=False)
        plan.face([(*p, top - 0.25) for p in anticlockwise(ring)], ROOF)
        for start, end in edges(anticlockwise(ring)):
            wall, length = along(plan, start, end)
            box(wall, (0, -0.06, top), (length, 0.25, top + 0.15), EDGE)
            for i in range(1, round(length / 3.1)):
                panel(wall, rectangle(0.035, top - FOOT, i * 3.1, FOOT), JOINT, 0.02)
            if ring is not hall:
                for i in range(round(length / 3.1)):
                    panel(wall, rectangle(1.1, 1.5, i * 3.1 + 1.55, top - 2.3), YELLOW if i % 2 else BLUE, 0.03)
                    panel(wall, rectangle(0.95, 1.35, i * 3.1 + 1.55, top - 2.22), PANE, 0.045)


def steps(front):
    left, right = STAIRS
    box(front, (left, -LANDING, FOOT + 2), (right, 0, ENTRANCE), SLATE)
    for i in range(1, STEPS):
        box(front, (left, -LANDING - i * TREAD, FOOT + 2), (right, -LANDING, ENTRANCE - i * RISER), SLATE if i % 2 else SLATE_LIGHT)
    low = (-LANDING - STEPS * TREAD, ENTRANCE - STEPS * RISER)
    for lift in (0.5, 0.95):
        beam(front, (right - 0.1, 0, ENTRANCE + lift), (right - 0.1, -LANDING, ENTRANCE + lift), 0.06, WHITE)
        beam(front, (right - 0.1, -LANDING, ENTRANCE + lift), (right - 0.1, low[0], low[1] + lift), 0.06, WHITE)
    for v, z in ((-0.1, ENTRANCE), (-1.5, ENTRANCE), (-LANDING, ENTRANCE), (low[0] / 2 - LANDING / 2, (low[1] + ENTRANCE) / 2), (low[0], low[1])):
        beam(front, (right - 0.1, v, z), (right - 0.1, v, z + 0.97), 0.06, WHITE)


def signs(front):
    """Two sheets of rusted steel folded on the slope, with the name cut through them."""
    for u, width, height, lines in ((11, 3.4, 0.85, (("CONSERVATORIO PROFESIONAL", 0.56, 0.15), ("DE", 0.33, 0.15), ("MUSICA", 0.1, 0.15))), (15.9, 2.3, 1.05, (("MANUEL", 0.6, 0.27), ("OUIROGA", 0.15, 0.3)))):
        back_v, front_v = -2.6, -4.7
        high, low = (ENTRANCE - 0.1 + (drawn(u, -LAWN_WIDTH) - ENTRANCE) * -v / LAWN_WIDTH + 0.14 for v in (back_v, front_v))
        front.face([(u - width / 2 - 0.4, front_v, low), (u + width / 2 + 0.2, front_v, low), (u + width / 2, back_v, high), (u - width / 2, back_v, high)], RUST)
        board = front.at(u, back_v, high - 0.15)
        box(board, (-width / 2, 0, 0), (width / 2, 0.04, height + 0.15), RUST)
        for text, v, size in lines:
            lettering(board, text, 0.7 if text in ("DE", "MUSICA") else 0, v + 0.15, size, RUST_DARK, 0.02)
        if width < 3:
            start = -7 * 0.3 / 4 * 3.1 / 2
            beam(board, (start + 0.09, -0.02, 0.4), (start + 0.2, -0.02, 0.27), 0.05, RUST_DARK)
