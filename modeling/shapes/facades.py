"""Windows, corners and balconies of the city's stone houses, drawn on the frame of a wall."""
from math import asin, cos, pi, sin

from shapes.outlines import arc, edges, grow, rectangle
from shapes.palette import GLASS, GRANITE_DARK, GRANITE_LIGHT, IRON, WHITE, srgb
from shapes.solids import beam, box, lathe
from shapes.walls import block, opening, panel

DARK_FRAME = srgb("26302f")
DARK_GLASS = srgb("66757c")
RAFTER = srgb("4a3328")


def segmental_arch(width, height, rise, u=0, v=0, sides=5):
    """Straight sides under a shallow curve. `height` is the full height."""
    half = width / 2
    radius = (half * half + rise * rise) / (2 * rise)
    reach = asin(half / radius)
    return [(u - half, v), (u + half, v), *arc(radius, sides, pi / 2 - reach, pi / 2 + reach, u, v + height - radius)]


def window(wall, width, height, u, v, rise=0, panes=(2, 3), stone=GRANITE_LIGHT, glass=GLASS, frame=WHITE, border=0.22, reach=0.12, sill=True):
    """A glazed window with its bars, a stone surround and a sill. `u` is its middle and `v` its foot."""
    outline = segmental_arch(width, height, rise, u, v) if rise else rectangle(width, height, u, v)
    if border:
        opening(wall, outline, stone, glass, border=border, reach=reach)
    else:
        panel(wall, outline, glass, 0.04)
    glazing(wall, width, height - rise, u, v, panes, frame)
    if sill:
        block(wall, rectangle(width + 2 * border + 0.16, 0.16, u, v - border - 0.02), stone, reach + 0.08)


def glazing(wall, width, height, u, v, panes, color, bar=0.05):
    """The wooden bars of a window, flat against the glass."""
    columns, rows = panes
    left = u - width / 2
    for i in range(columns + 1):
        x = min(max(left + width * i / columns, left + bar / 2), left + width - bar / 2)
        panel(wall, rectangle(bar, height, x, v), color, 0.055)
    for i in range(rows + 1):
        y = min(v + height * i / rows, v + height - bar)
        panel(wall, rectangle(width, bar, u, y), color, 0.06)


def toothed_window(wall, width, height, u, v, rise, stone, glass=GLASS, frame=WHITE, course=0.42, border=0.24):
    """A segmental window whose flat surround is bonded into the wall with long and short stones.

    Whole shapes lie one behind the other, which makes it light enough to repeat by the hundred.
    """
    outline = segmental_arch(width, height, rise, u, v, sides=3)
    outer = width / 2 + border
    courses = max(2, round((height - rise) / course))
    step = (height - rise) / courses
    for i in range(0, courses, 2):
        panel(wall, rectangle(2 * outer + 0.4, step, u, v + i * step), stone, 0.03)
    panel(wall, grow(outline, border), stone, 0.04)
    panel(wall, outline, glass, 0.052)
    panel(wall, rectangle(0.07, height, u, v), frame, 0.062)
    panel(wall, rectangle(width, 0.07, u, v + (height - rise) * 0.66), frame, 0.064)
    panel(wall, rectangle(0.36, 0.42, u, v + height - 0.04), stone, 0.07)


def sash_window(wall, outline, panes, frame, glass, bar=0.08, border=0, stone=GRANITE_LIGHT):
    """A window lying flat on the wall, made of whole shapes one behind the other: surround, frame, glass and inner bars."""
    low, high = min(p[1] for p in outline), max(p[1] for p in outline)
    left, right = min(p[0] for p in outline), max(p[0] for p in outline)
    if border:
        panel(wall, grow(outline, border), stone, 0.03)
    panel(wall, outline, frame, 0.042)
    panel(wall, grow(outline, -bar), glass, 0.054)
    columns, rows = panes
    for i in range(1, columns):
        panel(wall, rectangle(bar, high - low - bar, left + (right - left) * i / columns, low + bar / 2), frame, 0.064)
    for i in range(1, rows):
        panel(wall, rectangle(right - left - bar, bar, (left + right) / 2, low + (high - low) * i / rows - bar / 2), frame, 0.066)


def guard_rail(wall, start, end, y, z, height=1.0, spacing=0.17):
    """A railing seen only from the street: flat bars that face outwards."""
    front = wall.at(0, y)
    for v in (z + 0.06, z + height - 0.03):
        panel(front, rectangle(end - start, 0.05, (start + end) / 2, v), IRON, 0.01)
    count = max(1, round((end - start) / spacing))
    for i in range(count + 1):
        panel(front, rectangle(0.035, height, start + (end - start) * i / count, z), IRON, 0)


def quoins(wall, u, bottom, top, color, towards=1, course=0.45, long=0.95, short=0.6, reach=0.03):
    """Long and short corner stones, from the corner at `u` towards one side of the wall."""
    count = max(1, round((top - bottom) / course))
    step = (top - bottom) / count
    panel(wall, rectangle(short, top - bottom, u + towards * short / 2, bottom), color, reach)
    for i in range(1, count, 2):
        panel(wall, rectangle(long - short, step, u + towards * (long + short) / 2, bottom + i * step), color, reach)


def iron_rail(wall, start, end, y, z, height=1.0, spacing=0.17):
    """A straight railing at a distance `y` from the wall."""
    beam(wall, (start, y, z + height), (end, y, z + height), 0.06, IRON, caps=False)
    beam(wall, (start, y, z + 0.08), (end, y, z + 0.08), 0.04, IRON, caps=False)
    count = max(1, round((end - start) / spacing))
    for i in range(count + 1):
        x = start + (end - start) * i / count
        beam(wall, (x, y, z), (x, y, z + height), 0.035, IRON, sides=3, caps=False)


def balcony(wall, start, end, z, depth=0.8, stone=GRANITE_LIGHT, slab=0.22, corbels=0, rail=True):
    """A stone slab on corbels with an iron railing. `z` is the level of its floor."""
    box(wall, (start, -depth, z - slab), (end, 0, z), stone, underside=True)
    box(wall, (start + 0.12, -depth + 0.14, z - slab - 0.14), (end - 0.12, 0, z - slab), GRANITE_DARK, underside=True)
    for i in range(corbels):
        corbel(wall, start + 0.35 + (end - start - 0.7) * i / max(1, corbels - 1), z - slab - 0.14, depth * 0.75, stone)
    if not rail:
        return
    edge = depth - 0.07
    guard_rail(wall, start + 0.06, end - 0.06, -edge, z)
    guard_rail(wall.at(start + 0.06, 0, 0, -90), 0, edge, 0, z)
    guard_rail(wall.at(end - 0.06, -edge, 0, 90), 0, edge, 0, z)


def corbel(wall, u, top, reach, color, width=0.3, height=0.55):
    """A curved stone bracket."""
    curve = [(-reach * cos(a * pi / 8), top - height * sin(a * pi / 8)) for a in range(5)]
    side = [(0, top), *curve]
    left, right = u - width / 2, u + width / 2
    wall.face([(left, y, z) for y, z in side], color)
    wall.face([(right, y, z) for y, z in reversed(side)], color)
    for (y0, z0), (y1, z1) in zip(curve, curve[1:]):
        wall.face([(left, y1, z1), (right, y1, z1), (right, y0, z0), (left, y0, z0)], color)


def coat_of_arms(wall, u, v, size, color=GRANITE_LIGHT, field=GRANITE_DARK):
    """A shield between scrolls under a crested helmet. `v` is its middle and `size` its height."""
    at = wall.at(u, 0, v)
    half = size * 0.27
    shield = [(0, -size * 0.36), (half * 0.7, -size * 0.27), (half, -size * 0.08), (half, size * 0.2), (-half, size * 0.2), (-half, -size * 0.08), (-half * 0.7, -size * 0.27)]
    block(at, grow(shield, size * 0.07), color, 0.16)
    panel(at, shield, field, 0.17)
    block(at, rectangle(half * 0.62, size * 0.2, -half * 0.45, -size * 0.02), color, 0.23)
    block(at, rectangle(half * 0.62, size * 0.2, half * 0.45, -size * 0.02), color, 0.23)
    block(at, [(0, -size * 0.3), (half * 0.5, -size * 0.1), (-half * 0.5, -size * 0.1)], color, 0.23)
    for side in (-1, 1):
        for x, y, r in ((0.36, 0.17, 0.085), (0.38, -0.02, 0.07), (0.3, -0.24, 0.08), (0.14, -0.37, 0.06)):
            block(at, [(side * size * x + size * r * cos(a * pi / 4), size * y + size * r * sin(a * pi / 4)) for a in range(8)], color, 0.13)
    block(at, rectangle(size * 0.18, size * 0.14, 0, size * 0.26), color, 0.24)
    block(at, [(-size * 0.09, size * 0.38), (size * 0.09, size * 0.38), (size * 0.15, size * 0.5), (0, size * 0.54), (-size * 0.15, size * 0.5)], color, 0.14)


def column(model, x, y, z, height, radius=0.22, color=GRANITE_LIGHT, sides=10):
    """A plain column with a square base and capital."""
    at = model.at(x, y, z)
    pad = radius * 1.45
    box(at, (-pad, -pad, 0), (pad, pad, 0.18), color)
    lathe(at, [(radius * 1.3, 0.18), (radius, 0.36), (radius * 0.88, height - 0.45), (radius * 1.3, height - 0.18)], sides, color)
    box(at, (-pad, -pad, height - 0.18), (pad, pad, height), color, underside=True)


def ledge(wall, start, end, z, height=0.25, reach=0.15, color=GRANITE_LIGHT):
    """A moulding along part of one wall."""
    box(wall, (start, -reach, z), (end, 0, z + height), color, underside=True)


def lettering_strip(wall, u, v, width, height, color):
    """Stands for an inscription too small to read."""
    count = max(3, round(width / (height * 0.9)))
    for i in range(count):
        panel(wall, rectangle(height * 0.5, height, u - width / 2 + width * (i + 0.5) / count, v), color, 0.03)


def tall_window(wall, width, height, u, v, stone=GRANITE_LIGHT, frame=DARK_FRAME, glass=DARK_GLASS, border=0.2, transom=0.24, columns=4, sill=False, reach=0.08):
    """A two-leaved window with small panes under a separate row of them, in the dark wood of the old town."""
    split = height * (1 - transom)
    window(wall, width, split - 0.08, u, v, 0, (columns, max(2, round(split / 0.42))), stone, glass, frame, 0, sill=False)
    window(wall, width, height - split, u, v + split, 0, (columns, 2 if height * transom > 0.5 else 1), stone, glass, frame, 0, sill=False)
    panel(wall, rectangle(0.09, split - 0.08, u, v), frame, 0.065)
    for (a, b), (c, d) in zip(edges(rectangle(width, height, u, v)), edges(grow(rectangle(width, height, u, v), border))):
        wall.face([(x, -reach, z) for x, z in (c, d, b, a)], stone)
        wall.face([(a[0], -reach, a[1]), (b[0], -reach, b[1]), (b[0], 0, b[1]), (a[0], 0, a[1])], stone)
        wall.face([(c[0], -reach, c[1]), (c[0], 0, c[1]), (d[0], 0, d[1]), (d[0], -reach, d[1])], stone)
    if sill:
        block(wall, rectangle(width + 2 * border + 0.16, 0.16, u, v - border - 0.02), stone, reach + 0.08)


def rafters(wall, start, end, z, reach, color=RAFTER, spacing=0.6):
    """Wooden beam ends under wide eaves."""
    count = max(1, round((end - start) / spacing))
    for i in range(count):
        u = start + (i + 0.5) * (end - start) / count
        box(wall, (u - 0.07, -reach, z - 0.16), (u + 0.07, 0, z), color, underside=True)
