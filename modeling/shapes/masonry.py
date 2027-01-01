"""Stone details that crown and support the churches."""
from math import pi

from shapes.outlines import anticlockwise, grow, round_arch
from shapes.palette import GRANITE, GRANITE_DARK, GRANITE_LIGHT, IRON
from shapes.solids import box, lathe, loft, prism
from shapes.walls import along, pierced_wall, wall_frames


def cornice(model, ring, z, height=0.4, reach=0.35, color=GRANITE_LIGHT):
    """A band around a volume, flaring upwards."""
    ring = anticlockwise(ring)
    foot = [(*p, z) for p in grow(ring, reach * 0.3)]
    brim = [(*p, z + height * 0.6) for p in grow(ring, reach)]
    top = [(*p, z + height) for p in grow(ring, reach)]
    loft(model, [foot, brim, top], color, end_cap=True)


def string_course(model, ring, z, height=0.25, reach=0.15, color=GRANITE_LIGHT):
    """A thin moulding that sticks out of the wall."""
    prism(model, grow(anticlockwise(ring), reach), z, z + height, color, underside=False)


def balustrade(model, start, end, z, height=1.0, spacing=0.8, color=GRANITE_LIGHT):
    """A rail on balusters along a straight edge."""
    wall, length = along(model, start, end, z)
    box(wall, (0, -0.12, height - 0.16), (length, 0.12, height), color, underside=True)
    box(wall, (0, -0.12, 0), (length, 0.12, 0.12), color)
    count = max(1, round(length / spacing))
    for i in range(count):
        middle = (i + 0.5) * length / count
        box(wall, (middle - 0.09, -0.09, 0.12), (middle + 0.09, 0.09, height - 0.16), color)


def pinnacle(model, x, y, z, height, width=0.5, color=GRANITE_LIGHT):
    """A square shaft with a crocketed spire."""
    at = model.at(x, y, z)
    half = width / 2
    shaft = height * 0.4
    box(at, (-half, -half, 0), (half, half, shaft), color)
    spire = [(width * 0.9, shaft), (width * 0.45, shaft + 0.12), (width * 0.3, height * 0.7), (width * 0.42, height * 0.74)]
    lathe(at, [*spire, (width * 0.16, height * 0.9), (width * 0.24, height * 0.94), (0, height)], 4, color, start=pi / 4)


def finial(model, x, y, z, height=1.2, color=GRANITE_LIGHT):
    """A baroque ball on a pedestal."""
    r = height * 0.24
    profile = [(r, 0), (r, height * 0.25), (r * 0.45, height * 0.35), (r * 0.9, height * 0.55), (r * 0.6, height * 0.75), (0, height)]
    lathe(model.at(x, y, z), profile, 6, color)


def iron_cross(model, x, y, z, height=1.6):
    at = model.at(x, y, z)
    box(at, (-0.05, -0.05, 0), (0.05, 0.05, height), IRON)
    box(at, (-height * 0.25, -0.05, height * 0.62), (height * 0.25, 0.05, height * 0.62 + 0.1), IRON, underside=True)


def stone_cross(model, x, y, z, height=1.8, turn=0, color=GRANITE_LIGHT):
    """The arms run along x before turning."""
    at = model.at(x, y, z, turn)
    half = height * 0.08
    box(at, (-half, -half, 0), (half, half, height), color)
    box(at, (-height * 0.3, -half, height * 0.58), (height * 0.3, half, height * 0.58 + 2 * half), color, underside=True)


def buttress(wall, u, width, depth, height, color=GRANITE):
    """A stepped pier against a wall, with sloping tops."""
    lower = height * 0.6
    _pier(wall, u, width, depth, -1.5, lower, depth * 0.6, color)
    _pier(wall, u, width * 0.85, depth * 0.6, lower, height, 0, color)


def _pier(wall, u, width, depth, bottom, top, upper_depth, color):
    slope = (depth - upper_depth) * 0.9
    left, right = u - width / 2, u + width / 2
    front = [(left, -depth, bottom), (right, -depth, bottom), (right, -depth, top - slope), (left, -depth, top - slope)]
    ledge = [(left, -depth, top - slope), (right, -depth, top - slope), (right, -upper_depth, top), (left, -upper_depth, top)]
    wall.face(front, color)
    wall.face(ledge, GRANITE_DARK)
    for x, turned in ((left, True), (right, False)):
        side = [(x, -depth, bottom), (x, 0, bottom), (x, 0, top), (x, -upper_depth, top), (x, -depth, top - slope)]
        wall.face(side if not turned else side[::-1], color)


def belfry(model, half, z, height, color=GRANITE):
    """The bell stage of a square tower, open on its four sides."""
    ring = [(-half, -half), (half, -half), (half, half), (-half, half)]
    width = 2 * half
    arch = round_arch(width * 0.5, height * 0.8, half, height * 0.06, sides=8)
    prism(model, ring, z, z + 0.05, color)
    for wall, length in wall_frames(model, ring, z):
        pierced_wall(wall, length, 0, height, width * 0.16, arch, color)
        for u in (0.12, length - 0.12):
            box(wall, (u - 0.2, -0.14, 0), (u + 0.2, 0, height), GRANITE_LIGHT)
    lathe(model.at(0, 0, z + height * 0.38), [(0.42 * half, 0), (0.3 * half, height * 0.2), (0, height * 0.3)], 6, IRON)
    cornice(model, ring, z + height, 0.45, 0.4)


def cresting(model, start, end, z, height=0.9, spacing=0.7, color=GRANITE_LIGHT):
    """A low openwork parapet of stone points."""
    wall, length = along(model, start, end, z)
    box(wall, (0, -0.1, 0), (length, 0.1, height * 0.3), color)
    box(wall, (0, -0.1, height * 0.62), (length, 0.1, height * 0.74), color, underside=True)
    count = max(1, round(length / spacing))
    for i in range(count):
        u = (i + 0.5) * length / count
        post = [(u - 0.1, height * 0.3), (u + 0.1, height * 0.3), (u + 0.16, height * 0.74), (u, height), (u - 0.16, height * 0.74)]
        wall.face([(x, -0.1, v) for x, v in post], color)
        wall.face([(x, 0.1, v) for x, v in reversed(post)], color)
