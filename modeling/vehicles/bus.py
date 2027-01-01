"""A low-floor city bus."""
from mathutils import Vector

from shapes.carving import FRONT, REAR, SIDE, rounded
from shapes.limbs import limb
from shapes.outlines import circle, grow, rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import box
from vehicles.bodywork import (
    CHROME, GAP, GLASS, HEADLIGHT, INDICATOR, PAINT, TAILLIGHT, TRIM, TRIM_COLOR, Shell, new_meshes, number_plate, spread,
    wheel_arches, wiper,
)
from vehicles.wheels import wheel, wheel_positions

AXLES = (2.75, -2.95)
RADIUS = 0.48
TRACK = 1.08
SPEC = {
    "length": 11.0,
    "width": 2.55,
    "height": 3.1,
    "wheelRadius": RADIUS,
    "wheels": wheel_positions(AXLES, RADIUS, TRACK),
}
SIGN = ("details", srgb("ffab2e"))
STRIPE = ("details", srgb("2f6fae"))
SHELL = Shell(
    half=[(-5.5, 1.12), (-5.46, 1.2), (-5.3, 1.25), (-4.9, 1.265), (4.6, 1.265), (5.1, 1.245), (5.32, 1.18), (5.44, 1.08), (5.5, 0.96)],
    sill=[(-5.5, 0.5), (-5.45, 0.38), (-5.2, 0.32), (5, 0.3), (5.4, 0.31), (5.5, 0.38)],
    shoulder=[(-5.5, 2.62), (-5.44, 2.76), (-5.2, 2.82), (4.9, 2.82), (5.3, 2.78), (5.44, 2.72), (5.5, 2.62)],
    deck=[(-5.5, 2.74), (-5.44, 2.88), (-5.2, 2.95), (4.9, 2.95), (5.3, 2.9), (5.44, 2.84), (5.5, 2.74)],
    flank=[(0.03, 0.97), (0.1, 0.992), (0.3, 1.0), (0.45, 1.0), (0.7, 0.988), (0.88, 0.965), (0.95, 0.945), (1.0, 0.9)],
)
FLOOR, SILL, HEAD = 0.42, 1.2, 2.45
PILLARS = [-5.05, -3.95, -2.55, -1.15, 0.25, 1.75, 3.45, 4.95]
DOORS = [(0.32, 1.68), (3.55, 4.88)]


def build():
    meshes = new_meshes()
    shell = SHELL.build(spread(-5.5, 5.5, 20, -5.46, 5.44))
    shell.bend(lambda p: Vector((p.x - max(0, p.z - 1) ** 2 * 0.06 * max(0, min(1, (p.x - 4.4) / 1.0)), p.y, p.z)))
    front(shell)
    rear(shell)
    sides(shell)
    wheel_arches(shell, AXLES, 0.56, RADIUS, 0.8, flare=0.008)
    shell.pour(meshes)
    roof(meshes["paint"], meshes["details"])
    fittings(meshes)
    wheel(meshes["wheel"], RADIUS, 0.29, rim=0.6, spokes=8, spread=1.2)
    return meshes


def front(shell):
    screen = [(-1.3, 1.08), (1.3, 1.08), (1.3, 2.74), (1.1, 2.8), (-1.1, 2.8), (-1.3, 2.74)]
    shell.draw(FRONT, screen, TRIM)
    shell.draw(FRONT, rounded([(-1.12, 1.14), (1.12, 1.14), (1.1, 2.42), (-1.1, 2.42)], 0.06), GLASS, over=TRIM)
    shell.draw(FRONT, rectangle(1.7, 0.22, 0, 2.5), GAP, over=TRIM)
    for i in range(9):
        shell.draw(FRONT, rectangle(0.07 if i % 3 else 0.11, 0.13, -0.62 + i * 0.155, 2.545), SIGN, over=GAP)
    lamp = rounded([(0.68, 0.62), (0.68, 0.78), (1.2, 0.9), (1.24, 0.66)], 0.05)
    shell.draw(FRONT, lamp, HEADLIGHT, mirrored=True)
    for y in (0.8, 0.96):
        shell.draw(FRONT, circle(0.055, 8, y, 0.725), CHROME, mirrored=True, over=HEADLIGHT)
    shell.draw(FRONT, [(1.1, 0.5), (1.3, 0.5), (1.3, 0.96), (1.1, 0.92)], INDICATOR, mirrored=True, over=HEADLIGHT)
    shell.draw(FRONT, rectangle(2.7, 0.2, 0, 0.28), TRIM, over=PAINT)
    shell.draw(FRONT, circle(0.09, 12, 0, 0.86), CHROME)
    shell.line(FRONT, [(-1.05, 1.0), (1.05, 1.0)], GAP, over=PAINT)
    number_plate(shell, FRONT, 0.55)


def rear(shell):
    shell.draw(REAR, rounded([(-0.98, 1.6), (0.98, 1.6), (0.95, 2.4), (-0.95, 2.4)], 0.08), TRIM)
    shell.draw(REAR, rounded([(-0.94, 1.64), (0.94, 1.64), (0.91, 2.36), (-0.91, 2.36)], 0.07), GLASS, over=TRIM)
    for z, skin in ((0.78, TAILLIGHT), (0.98, INDICATOR), (1.18, TAILLIGHT)):
        shell.draw(REAR, circle(0.08, 12, 1.0, z), skin, mirrored=True)
    shell.draw(REAR, circle(0.05, 8, 1.0, 2.6), TAILLIGHT, mirrored=True)
    shell.draw(REAR, rectangle(2.6, 0.18, 0, 0.3), TRIM, over=PAINT)
    shell.draw(REAR, rounded([(-0.7, 0.86), (0.7, 0.86), (0.7, 1.42), (-0.7, 1.42)], 0.04), GAP)
    shell.draw(REAR, rounded([(-0.69, 0.87), (0.69, 0.87), (0.69, 1.41), (-0.69, 1.41)], 0.04), PAINT, over=GAP)
    for i in range(5):
        shell.draw(REAR, rectangle(1.1, 0.03, 0, 0.95 + i * 0.08), TRIM, over=PAINT)
    number_plate(shell, REAR, 0.58)


def sides(shell):
    """A continuous dark band of glass, with two doors on the kerb side."""
    shell.draw(SIDE, rounded([(-5.15, SILL - 0.04), (4.98, SILL - 0.04), (4.98, HEAD + 0.05), (-5.15, HEAD + 0.05)], 0.12), TRIM, over=PAINT)
    kerb = {"reach": lambda point: point.y < 0}
    for back, front_edge in DOORS:
        shell.draw(SIDE, rectangle(front_edge - back + 0.06, HEAD + 0.05 - FLOOR + 0.04, (back + front_edge) / 2, FLOOR - 0.04), GAP, **kerb)
        middle = (back + front_edge) / 2
        for low, high in ((back, middle - 0.02), (middle + 0.02, front_edge)):
            leaf = [(low, FLOOR), (high, FLOOR), (high, HEAD), (low, HEAD)]
            shell.draw(SIDE, leaf, TRIM, over=GAP, **kerb)
            shell.draw(SIDE, rounded(grow(leaf, -0.055), 0.05, 1), GLASS, over=TRIM, **kerb)
    for back, front_edge in zip(PILLARS, PILLARS[1:]):
        pane = rounded([(back + 0.025, SILL), (front_edge - 0.025, SILL), (front_edge - 0.025, HEAD), (back + 0.025, HEAD)], 0.06, 1)
        blocked = any(low < (back + front_edge) / 2 < high for low, high in DOORS)
        shell.draw(SIDE, pane, GLASS, over=TRIM, reach=(lambda point: point.y > 0) if blocked else None)
        if front_edge - back > 1.3:
            shell.line(SIDE, [(back + 0.05, 2.12), (front_edge - 0.05, 2.12)], TRIM, 0.025, over=GLASS, reach=(lambda point: point.y > 0) if blocked else None)
    shell.draw(SIDE, [(-5.6, 0.2), (5.6, 0.2), (5.6, 0.4), (-5.6, 0.4)], TRIM, over=PAINT)
    shell.draw(SIDE, [(-5.2, 0.98), (5.0, 0.98), (5.0, 1.06), (-5.2, 1.06)], STRIPE, over=PAINT)
    for x in (-4.4, -2.05, -0.8):
        shell.line(SIDE, [(x, 0.42), (x, 0.96)], GAP, over=PAINT)


def roof(paint, details):
    """The housing of the air conditioning, and the hatches."""
    box_top = [((-3.7, 0, 3.0), 0.86, 0.02), ((-3.5, 0, 3.0), 0.92, 0.1), ((-1.0, 0, 3.0), 0.92, 0.1), ((-0.75, 0, 2.99), 0.86, 0.02)]
    limb(paint, box_top, WHITE, sides=12, square=0.45)
    for x in (1.4, 3.6):
        box(details, (x - 0.35, -0.3, 2.9), (x + 0.35, 0.3, 3.0), TRIM_COLOR)


def fittings(meshes):
    for side in (-1, 1):
        arm = [(5.22, side * 1.1, 2.66), (5.5, side * 1.26, 2.62), (5.6, side * 1.36, 2.46)]
        limb(meshes["details"], [(p, 0.03, 0.03) for p in arm], TRIM_COLOR, sides=6)
        head = [((5.62, side * 1.38, 2.5), 0.1, 0.04), ((5.62, side * 1.38, 2.42), 0.13, 0.07), ((5.61, side * 1.38, 2.1), 0.13, 0.07), ((5.6, side * 1.38, 2.0), 0.1, 0.04)]
        limb(meshes["details"], head, TRIM_COLOR, sides=8, square=0.6, up=(1, 0, 0))
        box(meshes["glass"], (5.53, side * 1.38 - 0.1, 2.06), (5.545, side * 1.38 + 0.1, 2.44), GLASS[1], underside=True)
    wiper(meshes, (5.53, 0.75, 1.11), (5.5, -0.15, 1.3), 0.03)
    wiper(meshes, (5.53, -0.3, 1.11), (5.46, -1.0, 1.35), 0.03)
