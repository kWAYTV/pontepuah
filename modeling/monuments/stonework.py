"""Steps, basins, bowls and rocks shared by the stone monuments."""
from math import cos, pi, sin

from mathutils import Vector, noise

from monuments.bronze import STONE
from shapes.clay import lump, melt
from shapes.limbs import limb
from shapes.outlines import circle
from shapes.palette import srgb
from shapes.solids import ellipsoid, lathe, loft, prism

WATER = srgb("3d5a52")
SPRAY = srgb("dfeaec")


def steps(model, sizes, rise, color=STONE, sunk=0.4, sides=4):
    """Square or many-sided steps, from the widest up. Returns the height of the last one."""
    z = 0
    for i, half in enumerate(sizes):
        ring = [(x, y) for x, y in circle(half / cos(pi / sides), sides, start=pi / sides)]
        prism(model, ring, z if i else -sunk, z + rise, color)
        z += rise
    return z


def tapered(model, profile, color, sides=4, turn=None, deep=1.0):
    """A square or polygonal shaft from (half width, height) points."""
    grow = 1 / cos(pi / sides)
    start = pi / sides if turn is None else turn
    rings = [[(x, y * deep, z) for x, y in circle(half * grow, sides, start=start)] for half, z in profile]
    loft(model, rings, color, end_cap=True)


def basin(model, radius, height, wall, water, color=STONE, sides=24, rim=0.06, foot=0.08):
    """A round pool: outer face with mouldings, rim, inner face and floor. Water goes to its own model."""
    outer = [(radius + foot, 0), (radius + foot, height * 0.12), (radius, height * 0.18), (radius, height * 0.78), (radius + rim, height * 0.84), (radius + rim, height), (radius - wall, height), (radius - wall, height * 0.55)]
    lathe(model, outer, sides, color)
    lathe(water, [(radius - wall, height * 0.72), (0, height * 0.72)], sides, WATER)


def bowl(model, z, radius, depth, stem, color=STONE, sides=20, water=None):
    """A stone cup seen from below and above."""
    lathe(model, [(stem, z - depth), (radius * 0.45, z - depth * 0.88), (radius * 0.8, z - depth * 0.5), (radius * 0.94, z - depth * 0.22), (radius, z - depth * 0.16), (radius, z), (radius * 0.9, z), (radius * 0.8, z - depth * 0.3), (0, z - depth * 0.45)], sides, color)
    if water:
        lathe(water, [(radius * 0.87, z - depth * 0.1), (0, z - depth * 0.1)], sides, WATER)


def jet(water, start, reach, fall, thick=0.012, turn=0.0, rise=0.05):
    """A thin stream that falls in a curve."""
    x, y, z = start
    path = []
    for i in range(6):
        t = i / 5
        out = reach * t
        path.append(((x + out * cos(turn), y + out * sin(turn), z + rise * 4 * t * (1 - t) - fall * t * t), thick * (0.7 + 0.6 * t), thick * (0.7 + 0.6 * t)))
    limb(water, path, SPRAY, sides=4)


def boulder(model, lumps, triangles, color=STONE, grain=0.06, rough=0.12, size=0.6, soften=1):
    """A natural rock melted from ellipsoids (middle, radii), cut flat at the ground by the terrain."""
    clay = lump()
    for middle, radii in lumps:
        ellipsoid(clay, middle, radii, color, rings=10, sides=14)
    melt(model, clay, grain, triangles, soften=soften, roughness=rough, rough_size=size)


def inscription(model, plane, rows, width, height, color):
    """Rows of small strokes that read as cut letters. `plane` maps (u, v) to a point just off the wall."""
    pitch = height / rows
    for row in range(rows):
        v = height - (row + 0.75) * pitch
        u = -width / 2 + (0.08 * width if row % 2 else 0.02 * width)
        end = -u
        step = 0
        while u < end:
            wide = pitch * (0.28 + 0.2 * (0.5 + 0.5 * noise.noise(Vector((row * 3.1, step * 1.7, 0.4)))))
            if step % 6 != 5:
                corners = [(u, v), (u + wide, v), (u + wide, v + pitch * 0.55), (u, v + pitch * 0.55)]
                model.face([plane(*c) for c in corners], color)
            u += wide + pitch * 0.16
            step += 1
