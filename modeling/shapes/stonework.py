"""Dressed stone: joints between blocks, arcades, turned balusters and roof statues."""
from shapes.outlines import circle, round_arch
from shapes.palette import GRANITE, GRANITE_LIGHT, srgb
from shapes.solids import beam, box, ellipsoid, lathe
from shapes.walls import along, panel, pierced_wall

JOINT = srgb("8d8069")


def ashlar(wall, start, end, bottom, top, color=JOINT, course=0.6, block=1.5):
    """The joints of a wall of cut stone, drawn as thin lines."""
    rows = max(1, round((top - bottom) / course))
    course = (top - bottom) / rows
    for row in range(rows):
        z = bottom + row * course
        if row:
            _line(wall, start, end, z - 0.012, z + 0.012, color)
        u = start + block * (0.35 + 0.41 * (row * 7 % 5) / 2)
        while u < end - 0.3:
            _line(wall, u - 0.012, u + 0.012, z, z + course, color)
            u += block * (0.8 + 0.1 * (row * 3 % 5))


def _line(wall, left, right, low, high, color):
    wall.face([(left, -0.02, low), (right, -0.02, low), (right, -0.02, high), (left, -0.02, high)], color)


def arcade(wall, stops, bottom, top, thickness, crown, pier=0.75, color=GRANITE, columns=False):
    """A row of round arches. `stops` are the limits of the bays, `crown` the height of the arches.

    With `columns` the arches rest on round columns between the first and the last stop.
    """
    for left, right in zip(stops, stops[1:]):
        width = right - left
        opening = width - pier
        spring = crown - opening / 2
        foot = spring if columns else bottom
        arch = round_arch(opening, crown - foot, width / 2, foot, sides=10)
        pierced_wall(wall.at(left), width, foot, top, thickness, arch, color)
        if not columns:
            for u in (left + pier / 4, right - pier / 4):
                box(wall, (u - pier / 4 - 0.06, -0.1, spring - 0.14), (u + pier / 4 + 0.06, thickness + 0.06, spring + 0.06), GRANITE_LIGHT, underside=True)
    if columns:
        for u in stops:
            shaft = wall.at(u, thickness / 2, bottom)
            height = spring - bottom
            half = pier * 0.62
            lathe(shaft, [(pier * 0.72, 0), (pier * 0.72, 0.3), (pier * 0.55, 0.42), (pier * 0.47, height - 0.4), (pier * 0.6, height - 0.22)], 12, GRANITE_LIGHT)
            box(shaft, (-half, -thickness / 2 - 0.08, height - 0.22), (half, thickness / 2 + 0.08, height), GRANITE_LIGHT, underside=True)


def turned_balustrade(model, start, end, z, height=1.0, spacing=0.42, color=GRANITE_LIGHT):
    """A heavy rail on pear-shaped stone balusters."""
    wall, length = along(model, start, end, z)
    box(wall, (0, -0.2, 0), (length, 0.2, 0.12), color)
    box(wall, (0, -0.22, height - 0.16), (length, 0.22, height), color, underside=True)
    count = max(1, round(length / spacing))
    shaft = height - 0.28
    for i in range(count):
        at = wall.at((i + 0.5) * length / count, 0, 0.12)
        lathe(at, [(0.07, 0), (0.15, shaft * 0.35), (0.06, shaft * 0.75), (0.13, shaft)], 6, color)


def robed_statue(model, x, y, z, height=1.6, color=GRANITE_LIGHT):
    """A saint on a small base, as seen from the street."""
    at = model.at(x, y, z)
    h = height
    box(at, (-0.24 * h, -0.2 * h, -0.5), (0.24 * h, 0.2 * h, 0.12 * h), color)
    lathe(at, [(0.2 * h, 0.12 * h), (0.15 * h, 0.4 * h), (0.19 * h, 0.66 * h), (0.15 * h, 0.8 * h), (0.05 * h, 0.85 * h)], 7, color)
    ellipsoid(at, (0, 0, 0.92 * h), (0.075 * h, 0.08 * h, 0.1 * h), color, rings=4, sides=7)
    beam(at, (-0.17 * h, 0, 0.72 * h), (0.02 * h, -0.18 * h, 0.6 * h), 0.09 * h, color, sides=5)
    beam(at, (0.17 * h, 0, 0.72 * h), (0.02 * h, -0.18 * h, 0.6 * h), 0.09 * h, color, sides=5)


def scroll(wall, u, v, size, color=GRANITE_LIGHT):
    """A flat stone volute beside a window."""
    panel(wall, circle(size / 2, 10, u, v), color, 0.09)
    panel(wall, circle(size * 0.3, 8, u, v), JOINT, 0.1)
    panel(wall, circle(size * 0.16, 6, u, v), color, 0.11)


def chimney(model, x, y, bottom, top, width=1.6, depth=1.0, color=GRANITE, turn=0):
    at = model.at(x, y, 0, turn)
    box(at, (-width / 2, -depth / 2, bottom), (width / 2, depth / 2, top - 0.3), color)
    box(at, (-width / 2 - 0.12, -depth / 2 - 0.12, top - 0.3), (width / 2 + 0.12, depth / 2 + 0.12, top), GRANITE_LIGHT, underside=True)
