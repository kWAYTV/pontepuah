"""Subdelegación do Goberno: two hipped towers on either side of a columned porch, with offices around a yard behind."""
from shapes.facades import DARK_GLASS, corbel, glazing, iron_rail, ledge
from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import circle, edges, grow, rectangle, round_arch
from shapes.palette import GRANITE_DARK, GRANITE_LIGHT, IRON, OPENING, WHITE, srgb
from shapes.solids import beam, box, lathe, prism
from shapes.stonework import turned_balustrade
from shapes.tiled_roofs import pitched_roof
from shapes.walls import along, block, opening, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import Walkway, pillars, plan_of, solid

SOUTH, EAST, NORTH, WEST = (-292, -88.5), (-265.3, -112.4), (-285.4, -135.1), (-311.8, -111.3)
# From the south corner: u along the front, v towards the back. Heights above the pavement of the porch side.
WIDTH, DEPTH = 35.8, 30.3
TOWERS = ((0, 10.9), (24.9, 35.8))
TOWER_DEPTH = 10.5
FOOT = -3
PLINTH, FIRST, SECOND, EAVES = 1.2, 6.8, 12, 16
PORCH = (10.9, 24.9)
PORCH_FLOOR, PORCH_FRONT, PORCH_BACK, COLUMNS = 1.25, 1.7, 5.6, 2.3
STEPS, TREAD, RISER = 12, 0.36, 0.17
STONE = srgb("b7ab95")
GROOVE = srgb("8b806d")
GLASS = srgb("7d969b")
PAVING = srgb("a59c8b")


world = plan_of(SOUTH, EAST)


def column_pairs():
    return [(PORCH[0] + PORCH[1]) / 2 + (i - 2) * 3.1 for i in range(5)]


def solids():
    """The building without its porch, and the pairs of columns."""
    left, right = PORCH
    building = [(0, 0), (left, 0), (left, PORCH_BACK), (right, PORCH_BACK), (right, 0), (WIDTH, 0), (WIDTH, DEPTH), (0, DEPTH)]
    return [solid(world, building), *pillars(world, [(min(max(u, left + 0.35), right - 0.35), COLUMNS) for u in column_pairs()], 0.65, 0.3)]


SITE = Site(x=-288, z=-112, references=["9080701NG2998S"], collision=solids())
GROUND = Ground("subdelegacion", SITE)
PAVEMENT = max(GROUND.at(*SOUTH), GROUND.at(*EAST), GROUND.at(-279, -100)) + 0.05


def walkways():
    """Up the steps and under the columns."""
    walkway = Walkway(SITE, world, PAVEMENT)
    left, right = PORCH
    foot = PORCH_FRONT - TREAD * STEPS
    low = PORCH_FLOOR - RISER * STEPS
    walkway.floor((left, PORCH_FRONT, PORCH_FLOOR), (right, PORCH_FRONT, PORCH_FLOOR), (right, PORCH_BACK, PORCH_FLOOR), (left, PORCH_BACK, PORCH_FLOOR))
    walkway.floor((left, foot, low), (right, foot, low), (right, PORCH_FRONT, PORCH_FLOOR), (left, PORCH_FRONT, PORCH_FLOOR))
    at_wall = PORCH_FLOOR - RISER / TREAD * PORCH_FRONT
    for u in PORCH:
        walkway.rail((u, foot, low), (u, 0, at_wall))


walkways()


def build():
    model = Model()
    front, _ = along(model, SITE.local(*SOUTH), SITE.local(*EAST), PAVEMENT)
    wings(front)
    for left, right in TOWERS:
        tower_front(front.at(left), right - left)
    side(front.at(WIDTH, 0, 0, 90), 0)
    side(front.at(0, DEPTH, 0, -90), DEPTH - TOWER_DEPTH)
    for start, end, turn in ((10.9, TOWER_DEPTH, 90), (24.9, 0, -90)):
        inner = front.at(start, 0 if turn == 90 else 5.6, 0, turn)
        for u in (1.4, 3.9):
            window(inner, 1.2, 1.35, u, SECOND + 1.15)
        ledge(inner, 0, 5.6, SECOND, 0.25, 0.25)
        ledge(inner, 0, 3.4, FIRST, 0.25, 0.25)
    back(front.at(WIDTH, DEPTH, 0, 180))
    porch(front)
    return {"subdelegacion": model}


def wings(front):
    for left, right in TOWERS:
        solid(front, left, 0, right, DEPTH, EAVES)
    solid(front, 0.02, 19.8, WIDTH - 0.02, DEPTH - 0.02, EAVES)
    center = [(10.8, 5.6), (25, 5.6), (25, 13), (10.8, 13)]
    prism(front, center, FOOT, 11.7, STONE, lid=False)
    front.face([(u, v, 11.1) for u, v in center], GRANITE_DARK)
    pitched_roof(front, [(10.8, 6.6), (25, 6.6), (25, 13), (10.8, 13)], 11.3, 0.4, overhang=0, gables=(1, 3), row=0.9)
    for left, right, front_v, back_v in ((*TOWERS[0], 0, DEPTH), (*TOWERS[1], 0, DEPTH), (0.05, WIDTH - 0.05, 19.8, DEPTH - 0.05)):
        ring = [(left, front_v), (right, front_v), (right, back_v), (left, back_v)]
        pitched_roof(front, ring, EAVES + 0.45, 0.36, overhang=1.25, soffit=GRANITE_LIGHT, row=0.9)
        prism(front, grow(ring, 0.3), EAVES - 0.35, EAVES - 0.05, GRANITE_LIGHT, underside=True)


def solid(front, left, near, right, far, top):
    prism(front, [(left, near), (right, near), (right, far), (left, far)], FOOT, top, STONE, lid=False)


def grooves(wall, left, right, low, high, gaps):
    """The banded stone of the ground floor, interrupted by its windows."""
    z = low
    while z < high:
        start = left
        for u, half, bottom, top in [*gaps, (right, 0, 0, 99)]:
            if bottom < z < top:
                if u - half > start:
                    panel(wall, rectangle(u - half - start, 0.06, (u - half + start) / 2, z), GROOVE, 0.025)
                start = u + half
        z += 0.62


def bands(wall, left, right, second=True):
    ledge(wall, left, right, 0, PLINTH, 0.12, STONE)
    ledge(wall, left, right, FIRST - 0.35, 0.35, 0.25)
    if second:
        ledge(wall, left, right, SECOND - 0.05, 0.3, 0.28)


def window(wall, width, height, u, v, transom=0, sill=False):
    outline = rectangle(width, height, u, v)
    panel(wall, outline, GLASS, 0.02)
    glazing(wall, width, height, u, v, (2, 1), WHITE, bar=0.1)
    if transom:
        panel(wall, rectangle(width, 0.12, u, v + height * (1 - transom)), WHITE, 0.065)
    for (a, b), (c, d) in zip(edges(outline), edges(grow(outline, 0.26))):
        wall.face([(x, -0.08, z) for x, z in (c, d, b, a)], GRANITE_LIGHT)
        wall.face([(c[0], -0.08, c[1]), (c[0], 0, c[1]), (d[0], 0, d[1]), (d[0], -0.08, d[1])], GRANITE_LIGHT)
    if sill:
        box(wall, (u - width / 2 - 0.4, -0.3, v - 0.32), (u + width / 2 + 0.4, 0, v - 0.12), GRANITE_LIGHT, underside=True)


def tower_storeys(wall, axes, width):
    grooves(wall, 0, width, PLINTH + 0.3, FIRST - 0.4, [(u, 1.1, 1.8, 5.5) for u in axes])
    for u in axes:
        window(wall, 1.55, 2.95, u, 2.2, 0.25)
        window(wall, 1.45, 2.5, u, FIRST + 0.1)
        window(wall, 1.45, 0.65, u, FIRST + 3.15)
        window(wall, 1.5, 1.4, u, SECOND + 1.05)


def tower_front(wall, width):
    axes = [2.2, width / 2, width - 2.2]
    bands(wall, 0, width)
    tower_storeys(wall, axes, width)
    iron_balcony(wall, 0, width, [0.6, 3.8, width - 3.8, width - 0.6])


def iron_balcony(wall, left, right, brackets):
    deep = 0.95
    box(wall, (left - 0.3, -deep, FIRST - 0.2), (right + 0.3, 0, FIRST + 0.08), GRANITE_LIGHT, underside=True)
    for u in brackets:
        corbel(wall, u, FIRST - 0.2, 0.8, GRANITE_LIGHT, 0.4, 0.65)
    iron_rail(wall, left - 0.25, right + 0.25, -deep + 0.06, FIRST + 0.08, 0.95, 0.3)
    for u in (left - 0.25, right + 0.25):
        iron_rail(wall.at(u, 0, 0, -90), 0, deep - 0.06, 0, FIRST + 0.08, 0.95, 0.3)


def side(wall, tower_at):
    """The flank of a tower with its balcony, and six bays of offices."""
    tower = wall.at(tower_at, -0.35)
    box(tower, (0.02, 0, FOOT), (TOWER_DEPTH - 0.02, 0.4, EAVES), STONE)
    bands(tower, 0, TOWER_DEPTH)
    tower_storeys(tower, [2.2, TOWER_DEPTH / 2, TOWER_DEPTH - 2.2], TOWER_DEPTH)
    iron_balcony(tower, 0.4, TOWER_DEPTH - 0.4, [0.8, 3.6, TOWER_DEPTH - 3.6, TOWER_DEPTH - 0.8])
    start = 0 if tower_at else TOWER_DEPTH
    length = DEPTH - TOWER_DEPTH
    offices = wall.at(start)
    bands(offices, 0, length)
    axes = [length * (i + 0.5) / 6 for i in range(6)]
    door = axes[1] if tower_at else axes[4]
    office_storeys(offices, axes, length, [door])
    opening(offices, rectangle(1.5, 3.4, door, 0), GRANITE_LIGHT, IRON, border=0.3, reach=0.14)
    block(offices, rectangle(1.7, 1.1, door, 4), GRANITE_LIGHT, 0.05)


def office_storeys(wall, axes, length, doors):
    grooves(wall, 0, length, PLINTH + 0.3, FIRST - 0.4, [(u, 1.05, 1.9, 5) if u not in doors else (u, 1.2, 0, 5.3) for u in axes])
    for u in axes:
        if u not in doors:
            window(wall, 1.35, 2.4, u, 2.35, 0.25)
        window(wall, 1.35, 2.2, u, FIRST + 1.1, 0.25, sill=True)
        window(wall, 1.35, 1.2, u, SECOND + 1.15)


def back(wall):
    bands(wall, 0, WIDTH)
    axes = [WIDTH * (i + 0.5) / 11 for i in range(11)]
    gate = axes[6]
    office_storeys(wall, axes, WIDTH, [axes[2], axes[5], gate, axes[7]])
    opening(wall, round_arch(2.7, 3.9, gate, 0), GRANITE_LIGHT, IRON, border=0.4, reach=0.2)
    opening(wall, rectangle(1.2, 2.9, axes[2], 0), GRANITE_LIGHT, IRON, border=0.3, reach=0.14)
    for u in (axes[5], axes[7]):
        opening(wall, circle(0.5, 12, u, 3), GRANITE_LIGHT, DARK_GLASS, border=0.25, reach=0.12)


def porch(front):
    """Paired columns under the lettered entablature, a stone balustrade, and five arched windows above."""
    left, right = PORCH
    middle = (left + right) / 2
    floor, top, near = PORCH_FLOOR, 5.5, COLUMNS
    box(front, (left - 0.02, PORCH_FRONT, FOOT), (right + 0.02, 5.7, floor), PAVING)
    for i in range(STEPS):
        box(front, (left + 0.02, PORCH_FRONT - TREAD * (i + 1), FOOT), (right - 0.02, near, floor - RISER * (i + 1)), GRANITE_LIGHT if i % 2 else PAVING)
    for pair in column_pairs():
        for side_of in (-0.36, 0.36):
            u = pair + side_of
            if left + 0.2 < u < right - 0.2:
                box(front, (u - 0.34, near - 0.34, floor), (u + 0.34, near + 0.34, floor + 0.16), GRANITE_LIGHT)
                lathe(front.at(u, near, floor), [(0.32, 0.16), (0.27, 0.3), (0.22, 4), (0.32, 4.1)], 12, GRANITE_LIGHT)
                box(front, (u - 0.33, near - 0.33, top - 0.15), (u + 0.33, near + 0.33, top), GRANITE_LIGHT, underside=True)
    box(front, (left, near - 0.35, top), (right, 5.6, 6.55), STONE, underside=True)
    box(front, (left, near - 0.75, 6.55), (right, 5.6, 6.95), GRANITE_LIGHT, underside=True)
    face = front.at(0, near - 0.35)
    lettering(face, "SUBDELEGACION DEL GOBIERNO", middle, 5.88, 0.36)
    for i in range(4):
        start = left + 0.25 + i * (right - left - 0.5) / 4
        turned_balustrade(front, (start + 0.3, near - 0.4), (start + (right - left - 0.5) / 4 - 0.3, near - 0.4), 6.95, 0.95, 0.42)
    for i in range(5):
        u = left + 0.25 + i * (right - left - 0.5) / 4
        box(front, (u - 0.32, near - 0.66, 6.95), (u + 0.32, near - 0.14, 7.95), GRANITE_LIGHT)
    shield = [(0, -0.45), (0.33, -0.2), (0.33, 0.35), (-0.33, 0.35), (-0.33, -0.2)]
    block(front.at(middle, near - 0.68, 7.6), shield, GRANITE_LIGHT, 0.14)
    wall = front.at(0, 5.6)
    for i in range(5):
        u = middle + (i - 2) * 2.8
        if i == 2:
            opening(wall, rectangle(1.5, 3.1, u, floor), GRANITE_LIGHT, OPENING, border=0.32, reach=0.14)
        else:
            opening(wall, rectangle(1.35, 2.5, u, floor + 0.95), GRANITE_LIGHT, OPENING, border=0.25, reach=0.1)
            box(wall, (u - 1, -0.3, floor + 0.65), (u + 1, 0, floor + 0.8), GRANITE_LIGHT, underside=True)
        for x in range(-2, 3):
            beam(wall, (u + x * 0.26, -0.06, floor + 0.95), (u + x * 0.26, -0.06, floor + 3.1), 0.03, IRON, sides=3, caps=False)
        arch = round_arch(1.55, 2.4, u, 7.4, sides=8)
        opening(wall, arch, GRANITE_LIGHT, GLASS, border=0.28, reach=0.1)
        for x, height in ((-0.26, 2.25), (0.26, 2.25)):
            panel(wall, rectangle(0.07, height, u + x, 7.4), WHITE, 0.055)
        panel(wall, rectangle(1.55, 0.09, u, 9), WHITE, 0.06)
    ledge(wall, left, right, 10.4, 0.35, 0.3)
    ledge(wall, left, right, 11.5, 0.2, 0.1)
    for u in (left + 2.6, middle, right - 2.6):
        beam(front, (u, near - 0.75, 6.95), (u, near - 0.75, 13.2), 0.09, WHITE, sides=6)
    flags = ((left + 2.6, ("dfe6ea", "8fb4d6", "dfe6ea")), (middle, ("a93328", "d9a92e", "a93328")), (right - 2.6, ("2f4a8c",) * 3))
    for u, stripes in flags:
        for i, color in enumerate(stripes):
            for turned in (False, True):
                cloth = [(u + 0.05 + i * 0.3, near - 0.75 - 0.05 * i, 10.9), (u + 0.35 + i * 0.3, near - 0.8 - 0.05 * i, 10.7), (u + 0.35 + i * 0.3, near - 0.8 - 0.05 * i, 12.8), (u + 0.05 + i * 0.3, near - 0.75 - 0.05 * i, 13)]
                front.face(cloth[::-1] if turned else cloth, srgb(color))
