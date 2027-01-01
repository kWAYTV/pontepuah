"""Igrexa da Virxe do Camiño: board-marked concrete folded around tall stained glass, with two cut-off round towers over a terrace."""
from math import cos, hypot, pi, sin

from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import edges, rectangle
from shapes.palette import srgb
from shapes.solids import box, prism
from shapes.walls import along, panel
from sites.site import Site

# Game coordinates from the Cadastre. The front curves from the east tower, on the left, to the west one.
FRONT = [(779.3, 178.4), (776.4, 176.4), (773.5, 174.8), (771.3, 173.7), (768.7, 173), (765.9, 172.4), (762.7, 172.1), (759.1, 172.2), (757.6, 172.4)]
WEST = [(753.1, 173.5), (752.4, 173.7), (753.6, 177.6), (751.3, 178.6), (753, 182.3), (750.8, 183.5), (752.9, 187.7), (750.8, 188.9), (753.3, 192.4), (751.3, 193.9), (754.9, 197.6)]
APSE = [(757.5, 200.4), (759.5, 201.9), (761.1, 202.7), (764.3, 202.7), (767.1, 202)]
EAST = [(773.9, 200.1), (772.9, 197.7), (776.9, 195.9), (775.7, 194), (779.5, 191.4), (778.5, 189.5), (781.8, 186.9), (780.3, 185.3), (783.5, 182.4), (782.5, 181.6)]
EAST_TOWER, WEST_TOWER, RADIUS = (781.2, 179.7), (755.3, 172.5), 2.4
TERRACE_DEPTH = 3.6
AXIS = (765.5, 187)
FOOT, GROUND, TERRACE, BROW, BODY, TOWER = -3, 0, 3.7, 11.4, 12, 19.5
CONCRETE = srgb("b5ae9f")
SHADE = srgb("a39b8c")
BOARDS = srgb("9d9586")
GLASS = srgb("3c4560")
LEAD = srgb("bdb9ad")
GRILLE = srgb("2a2b30")
PANES = [srgb(code) for code in ("46506a", "4f4a5a", "4b5a62", "59554c")]


def _terrace_edge():
    """The front line moved towards the street."""
    moved = []
    for i, (x, z) in enumerate(FRONT):
        (x0, z0), (x1, z1) = FRONT[max(0, i - 1)], FRONT[min(len(FRONT) - 1, i + 1)]
        length = hypot(x1 - x0, z1 - z0)
        moved.append((x - (z1 - z0) / length * -TERRACE_DEPTH, z + (x1 - x0) / length * TERRACE_DEPTH))
    return moved


EDGE = _terrace_edge()
CHURCH = [*FRONT, *WEST, *APSE, *EAST]
SITE = Site(x=755, z=168, references=["0277014NG3907N"], collision=[CHURCH, [*FRONT, *reversed(EDGE)], *([(x + cos(a * pi / 4) * RADIUS, z + sin(a * pi / 4) * RADIUS) for a in range(8)] for x, z in (EAST_TOWER, WEST_TOWER))])


def build():
    model = Model()
    prism(model, SITE.ring(CHURCH), FOOT, BODY, CONCRETE)
    folds(model, [EAST[-1], *EAST[-2::-1]], left_to_right=False)
    folds(model, WEST[1:], left_to_right=True)
    front(model)
    terrace(model)
    for middle, towards in ((EAST_TOWER, -1), (WEST_TOWER, 1)):
        tower(model.at(*SITE.local(*middle)), towards)
    return {"virxe-do-camino": model}


def folds(model, line, left_to_right):
    """Concrete blades of different heights, and a strip of stained glass in the short side of every fold."""
    for i, (a, b) in enumerate(zip(line, line[1:])):
        start, end = (a, b) if left_to_right else (b, a)
        wall, length = along(model, SITE.local(*start), SITE.local(*end))
        if length > 3:
            top = BODY + (0.8, 1.9, 1.3, 0.5, 0.2)[min(i // 2, 4)]
            inner = [(p[0] + (AXIS[0] - p[0]) * 0.55, p[1] + (AXIS[1] - p[1]) * 0.3) for p in (b, a)]
            prism(model, SITE.ring([a, b, *inner]), BODY - 0.1, top, CONCRETE)
            boards(wall, 0, length, GROUND + 0.5, top)
        elif length > 1.5:
            stained_glass(wall, length)
    tips = [p for p in line if hypot(p[0] - AXIS[0], p[1] - AXIS[1]) > 0]
    outer = [(x + (1 if x > AXIS[0] else -1) * 1.1, z) for x, z in tips]
    prism(model, SITE.ring([*tips, *reversed(outer)]), 6.9, 7.2, CONCRETE, underside=True)


def boards(wall, start, end, low, high):
    """The marks the wooden moulds left in the concrete."""
    z = low
    while z < high - 0.3:
        panel(wall, rectangle(end - start, 0.05, (start + end) / 2, z), BOARDS, 0.012)
        z += 0.85


def stained_glass(wall, length):
    middle, width = length / 2, length - 0.5
    for low, high in ((1.6, 6.7), (7.4, BODY - 0.6)):
        panel(wall, rectangle(width, high - low, middle, low), GLASS, 0.03)
        rows = round((high - low) / 0.62)
        step = (high - low) / rows
        for row in range(rows):
            for side in (-1, 1):
                pane = PANES[(row * 3 + side + 1) % 4]
                u = middle + side * width / 4
                lean = 0.12 if (row + side) % 2 else -0.12
                panel(wall, [(u - width * 0.17, low + step * row + 0.1 + lean * 0.5), (u + width * 0.17, low + step * row + 0.14), (u + width * 0.17, low + step * (row + 1) - 0.1), (u - width * 0.17, low + step * (row + 1) - 0.1 - lean * 0.5)], pane, 0.05)
            panel(wall, rectangle(width, 0.06, middle, low + step * row), LEAD, 0.06)
        for u in (middle - width / 2, middle, middle + width / 2):
            panel(wall, rectangle(0.07, high - low, u, low), LEAD, 0.065)


def _frames(model, line, count):
    """Frames evenly spread along a curved line, each with its own flat piece of wall."""
    points = SITE.ring(line)
    sides = list(zip(points, points[1:]))
    total = sum(hypot(b[0] - a[0], b[1] - a[1]) for a, b in sides)
    for i in range(count):
        left = total * (i + 0.5) / count
        for a, b in sides:
            length = hypot(b[0] - a[0], b[1] - a[1])
            if left <= length:
                wall, _ = along(model, a, b)
                yield wall.at(left)
                break
            left -= length


def parabola(width, height, v, upside_down=False):
    """A soft pointed arch, or the bowl it makes when hung from its base."""
    points = [(-width / 2 + width * i / 12, height * (1 - abs(i / 6 - 1) ** 2.2)) for i in range(13)]
    if upside_down:
        return [(u, v + height - h) for u, h in points]
    return [(u, v + h) for u, h in reversed(points)]


def set_in(wall, outline, color):
    """A dark opening with a concrete rim that stands clear of the curved wall."""
    wall = wall.at(0, -0.14)
    middle = sum(v for _, v in outline) / len(outline)
    panel(wall, [(u * 1.12, middle + (v - middle) * 1.1) for u, v in outline], SHADE, 0)
    panel(wall, outline, color, 0.02)
    low, high = min(v for _, v in outline), max(v for _, v in outline)
    wide = max(u for u, _ in outline)
    for i in range(-2, 3):
        u = i * wide / 3
        tall = (high - low) * (1 - abs(u / wide) ** 2.2)
        foot = low if outline[0][1] == low else high - tall
        panel(wall, rectangle(0.05, tall, u, foot), LEAD, 0.03)


def front(model):
    for wall in _frames(model, FRONT, 5):
        set_in(wall, parabola(3, 3.1, TERRACE), GRILLE)
        set_in(wall, parabola(3.2, 1.9, 8.7, upside_down=True), GLASS)
    for start, end in edges(SITE.ring(FRONT))[:-1]:
        wall, length = along(model, start, end)
        boards(wall, 0, length, TERRACE + 0.3, BROW)
        box(wall, (-0.1, -0.9, BROW), (length + 0.1, 0.3, BROW + 0.3), CONCRETE, underside=True)
        box(wall, (0, -0.1, BROW + 0.3), (length, 1, BROW + 1.5), CONCRETE)
    for wall, word in zip(_frames(model, FRONT, 6), ("", "PARROOUIA", "VIRGEN", "DEL", "CAMINO", "")):
        lettering(wall.at(0, -0.3), word, 0, 7.55, 0.5, GRILLE)
        if word == "PARROOUIA":
            # The alphabet has no Q: the sixth letter is an O with a tail.
            u = (5 - 4.5) * 0.125 * 3.1
            panel(wall.at(0, -0.3), [(u + 0.14, 7.68), (u + 0.28, 7.42), (u + 0.34, 7.46), (u + 0.2, 7.72)], GRILLE, 0.06)


def terrace(model):
    """People reach the doors from here; the arches below belong to the parish rooms."""
    prism(model, SITE.ring([*FRONT, *reversed(EDGE)]), FOOT, TERRACE, CONCRETE)
    for wall in _frames(model, EDGE, 5):
        set_in(wall, parabola(3.2, 2.5, GROUND), GRILLE)
    for start, end in edges(SITE.ring(EDGE))[:-1]:
        wall, length = along(model, start, end)
        boards(wall, 0, length, GROUND + 0.3, TERRACE)
        box(wall, (0, 0, TERRACE), (length, 0.25, TERRACE + 0.95), CONCRETE)
        box(wall, (-0.05, -0.1, TERRACE + 0.95), (length + 0.05, 0.35, TERRACE + 1.1), SHADE, underside=True)


def tower(at, towards):
    """A concrete tube whose top is scooped out on the side of the nave."""
    sides = 24
    ring = [(RADIUS * cos(2 * pi * i / sides), RADIUS * sin(2 * pi * i / sides)) for i in range(sides)]

    def top(point):
        """Full height towards the street, then a curve that falls towards the south and the nave."""
        across = (1 + (towards * point[0] * 0.5 - point[1] * 0.87) / RADIUS) / 2
        return TOWER - 5 * max(0, across - 0.35) ** 0.6

    for a, b in edges(ring):
        at.face([(*a, FOOT), (*b, FOOT), (*b, top(b)), (*a, top(a))], CONCRETE)
        at.face([(*a, top(a)), (*b, top(b)), (0, 0, top((0, 0)))], SHADE)
    for z in range(1, 13):
        for a, b in edges([(x * 1.006, y * 1.006) for x, y in ring]):
            at.face([(*a, z * 1.1), (*b, z * 1.1), (*b, z * 1.1 + 0.05), (*a, z * 1.1 + 0.05)], BOARDS)
    if towards > 0:
        for low in (4.6, 9, 13.4):
            lens(at, 135, low, 3.1, 14)
    else:
        lens(at, 80, TERRACE + 0.9, 1.3, 32)


def lens(at, facing, low, height, spread):
    """A grille that swells in the middle, bent around the tower. Angles in degrees."""
    rows, columns, radius = 8, 4, RADIUS + 0.06

    def point(row, column, reach=0):
        half = spread * (0.45 + 0.55 * sin(pi * row / rows))
        angle = (facing + half * (2 * column / columns - 1)) * pi / 180
        return (radius + reach) * cos(angle), (radius + reach) * sin(angle), low + height * row / rows

    for row in range(rows):
        for column in range(columns):
            at.face([point(row, column), point(row, column + 1), point(row + 1, column + 1), point(row + 1, column)], GRILLE)
        bar = [point(row, 0, 0.03), point(row, 2, 0.03), point(row, 4, 0.03)]
        for (x0, y0, z0), (x1, y1, z1) in zip(bar, bar[1:]):
            at.face([(x0, y0, z0), (x1, y1, z1), (x1, y1, z1 + 0.05), (x0, y0, z0 + 0.05)], LEAD)
