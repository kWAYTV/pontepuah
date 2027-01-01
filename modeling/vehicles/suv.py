"""A compact SUV with black cladding around the wheels."""
from shapes.carving import FRONT, REAR, SIDE, TOP, rounded
from shapes.limbs import limb
from shapes.outlines import circle, rectangle
from shapes.palette import WHITE
from vehicles.bodywork import (
    CHROME, GAP, HEADLIGHT, INDICATOR, PAINT, TAILLIGHT, TRIM, TRIM_COLOR, Cabin, Shell, aerial, door_handle, door_mirror, fuel_flap,
    glaze, new_meshes, number_plate, spread, wheel_arches, wiper,
)
from vehicles.wheels import wheel, wheel_positions

AXLES = (1.36, -1.3)
RADIUS = 0.36
TRACK = 0.795
SPEC = {
    "length": 4.4,
    "width": 1.86,
    "height": 1.66,
    "wheelRadius": RADIUS,
    "wheels": wheel_positions(AXLES, RADIUS, TRACK),
}
SHELL = Shell(
    half=[(-2.2, 0.7), (-2.15, 0.8), (-2.0, 0.875), (-1.6, 0.915), (0, 0.92), (1.4, 0.915), (1.82, 0.885), (2.04, 0.81), (2.15, 0.71), (2.2, 0.6)],
    sill=[(-2.2, 0.48), (-2.14, 0.37), (-1.9, 0.29), (-1.5, 0.24), (1.5, 0.23), (1.95, 0.27), (2.14, 0.32), (2.2, 0.4)],
    shoulder=[(-2.2, 0.86), (-2.15, 0.97), (-1.9, 1.06), (-1, 1.06), (0, 1.03), (1, 1.01), (1.6, 0.98), (1.95, 0.915), (2.14, 0.84), (2.2, 0.76)],
    deck=[(-2.2, 0.9), (-2.15, 1.02), (-1.9, 1.1), (0, 1.09), (0.95, 1.1), (1.6, 1.06), (1.95, 0.99), (2.14, 0.91), (2.2, 0.82)],
)
CABIN = Cabin(
    half=[(-2.1, 0.75), (-1.6, 0.82), (-0.8, 0.86), (0.2, 0.86), (1.1, 0.81)],
    roof=[(-2.12, 0.98), (-2.08, 1.08), (-1.78, 1.48), (-1.68, 1.545), (-1.1, 1.605), (-0.4, 1.63), (0.05, 1.61), (0.3, 1.545), (1.08, 1.05), (1.18, 0.98)],
    belt=1.05,
    base=0.97,
    lean=0.38,
)
WINDOWS = [(0.74, 1.085), (0.15, 1.46), (-0.3, 1.515), (-1.0, 1.5), (-1.5, 1.42), (-1.68, 1.28), (-1.55, 1.17), (-0.6, 1.11)]
PANES = [
    [(0.46, 1.103), (0.46, 1.24), (0.13, 1.438), (-0.29, 1.49), (-0.29, 1.12)],
    [(0.68, 1.1), (0.5, 1.215), (0.5, 1.103)],
    [(-0.37, 1.125), (-0.37, 1.49), (-1.0, 1.477), (-1.13, 1.458), (-1.13, 1.157)],
    [(-1.19, 1.16), (-1.19, 1.45), (-1.48, 1.4), (-1.635, 1.28), (-1.54, 1.193)],
]


def build():
    meshes = new_meshes()
    panels().pour(meshes)
    glasshouse(meshes)
    fittings(meshes)
    wheel(meshes["wheel"], RADIUS, 0.23, spokes=5, spread=0.8)
    return meshes


def panels():
    """The painted body with its lamps and doors, before the glass goes on."""
    shell = SHELL.build(spread(-2.2, 2.2, 18, -2.15, 2.15))
    front(shell)
    rear(shell)
    gaps(shell)
    shell.draw(SIDE, [(-2.3, 0.1), (2.3, 0.1), (2.3, 0.4), (-2.3, 0.4)], TRIM, over=PAINT)
    wheel_arches(shell, AXLES, 0.415, RADIUS, 0.6, flare=0.022, lip=TRIM)
    return shell


def front(shell):
    shell.draw(FRONT, rounded([(0.42, 0.83), (0.9, 0.93), (0.9, 0.86), (0.8, 0.78), (0.44, 0.765)], 0.025), HEADLIGHT, mirrored=True)
    shell.draw(FRONT, circle(0.034, 8, 0.6, 0.82), CHROME, mirrored=True, over=HEADLIGHT)
    shell.draw(FRONT, rounded([(-0.4, 0.62), (0.4, 0.62), (0.46, 0.8), (0.4, 0.855), (-0.4, 0.855), (-0.46, 0.8)], 0.03), TRIM)
    for i in range(-5, 6):
        if abs(i) > 0:
            shell.draw(FRONT, rectangle(0.012, 0.19, i * 0.072, 0.64), CHROME, over=TRIM)
    shell.draw(FRONT, circle(0.06, 12, 0, 0.74), CHROME)
    shell.draw(FRONT, rounded([(-0.75, 0.2), (0.75, 0.2), (0.7, 0.47), (-0.7, 0.47)], 0.05), TRIM)
    shell.draw(FRONT, rounded([(-0.36, 0.33), (0.36, 0.33), (0.3, 0.37), (-0.3, 0.37)], 0.01, 1), CHROME, over=TRIM)
    number_plate(shell, FRONT, 0.49)


def rear(shell):
    lamp = rounded([(0.42, 0.87), (0.46, 0.96), (0.92, 1.02), (0.92, 0.86), (0.7, 0.82)], 0.03)
    shell.draw(REAR, lamp, TAILLIGHT, mirrored=True)
    shell.draw(REAR, rounded([(0.62, 0.87), (0.62, 0.905), (0.88, 0.935), (0.88, 0.89)], 0.01, 1), INDICATOR, mirrored=True, over=TAILLIGHT)
    shell.draw(REAR, rectangle(0.86, 0.03, 0, 0.9), CHROME, over=PAINT)
    shell.draw(REAR, rounded([(-0.8, 0.25), (0.8, 0.25), (0.74, 0.55), (-0.74, 0.55)], 0.05), TRIM)
    number_plate(shell, REAR, 0.72)
    shell.line(REAR, [(-0.6, 0.62), (0.6, 0.62)], GAP, over=PAINT)
    shell.line(REAR, [(0.66, 0.83), (0.6, 0.62)], GAP, over=PAINT, mirrored=True)


def gaps(shell):
    low, high = 0.42, 1.12
    shell.line(SIDE, [(0.92, high), (0.92, low)], GAP, over=PAINT)
    shell.line(SIDE, [(-0.33, high), (-0.33, low)], GAP, over=PAINT)
    shell.line(SIDE, [(-1.17, high), (-1.15, 0.88), (-0.9, 0.7), (-0.84, low)], GAP, over=PAINT)
    shell.line(TOP, [(1.02, 0.81), (1.55, 0.78), (1.93, 0.68), (2.05, 0.45), (2.08, 0)], GAP, over=PAINT, mirrored=True)
    fuel_flap(shell, -1.62, 0.88)


def glasshouse(meshes):
    cabin = CABIN.build(spread(-2.12, 1.18, 15, -2.08, -1.78, 0.05, 0.3))
    glaze(cabin, SIDE, WINDOWS, PANES, corner=0.03)
    glaze(cabin, FRONT, [(-0.76, 1.1), (0.76, 1.1), (0.6, 1.545), (0, 1.572), (-0.6, 1.545)])
    glaze(cabin, REAR, [(-0.64, 1.14), (0.64, 1.14), (0.56, 1.455), (-0.56, 1.455)])
    cabin.pour(meshes)


def fittings(meshes, mirrors="paint", handles=(WHITE, WHITE)):
    """`mirrors` names the mesh of their housing; `handles` are the colours of the front and the rear door handles."""
    door_mirror(meshes, 0.6, 0.845, 1.14, size=(0.08, 0.12, 0.085), housing=mirrors)
    for x, color in zip((-0.18, -0.98), handles):
        door_handle(meshes, x, 0.913, 0.93, color)
    wiper(meshes, (0.99, 0.3, 1.11), (0.87, -0.32, 1.19))
    wiper(meshes, (0.99, -0.25, 1.11), (0.78, -0.68, 1.175))
    aerial(meshes, -1.35, 1.585)
    for side in (-1, 1):
        y = side * 0.585
        rail = [((-1.4, y, 1.535), 0.016, 0.02), ((-1.25, y, 1.61), 0.014, 0.016), ((-0.5, y, 1.65), 0.014, 0.016), ((-0.05, y, 1.63), 0.014, 0.016), ((0.08, y, 1.565), 0.016, 0.02)]
        limb(meshes["details"], rail, TRIM_COLOR, sides=6)
