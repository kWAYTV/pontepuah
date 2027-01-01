"""A five-door hatchback, like the ones that fill Spanish streets."""
from shapes.carving import FRONT, REAR, SIDE, TOP, rounded
from shapes.outlines import circle, rectangle
from vehicles.bodywork import (
    CHROME, GAP, HEADLIGHT, INDICATOR, PAINT, TAILLIGHT, TRIM, Cabin, Shell, aerial, door_handle, door_mirror, fuel_flap, glaze,
    new_meshes, number_plate, spread, wheel_arches, wiper,
)
from vehicles.wheels import wheel, wheel_positions

AXLES = (1.3, -1.28)
RADIUS = 0.33
TRACK = 0.765
SPEC = {
    "length": 4.2,
    "width": 1.8,
    "height": 1.47,
    "wheelRadius": RADIUS,
    "wheels": wheel_positions(AXLES, RADIUS, TRACK),
}

SHELL = Shell(
    half=[(-2.1, 0.66), (-2.05, 0.765), (-1.93, 0.84), (-1.5, 0.885), (0, 0.89), (1.3, 0.885), (1.7, 0.86), (1.92, 0.79), (2.05, 0.68), (2.1, 0.55)],
    sill=[(-2.1, 0.42), (-2.04, 0.3), (-1.85, 0.23), (-1.5, 0.19), (1.5, 0.17), (1.9, 0.18), (2.05, 0.21), (2.1, 0.29)],
    shoulder=[(-2.1, 0.74), (-2.04, 0.87), (-1.85, 0.945), (-1, 0.94), (0, 0.91), (1, 0.89), (1.5, 0.845), (1.85, 0.76), (2.03, 0.675), (2.1, 0.6)],
    deck=[(-2.1, 0.78), (-2.04, 0.92), (-1.85, 0.98), (0, 0.97), (0.95, 0.965), (1.4, 0.93), (1.8, 0.85), (2.0, 0.775), (2.1, 0.67)],
)
CABIN = Cabin(
    half=[(-2, 0.7), (-1.6, 0.77), (-0.8, 0.825), (0.2, 0.825), (1.1, 0.77)],
    roof=[(-2.02, 0.86), (-1.98, 0.95), (-1.6, 1.31), (-1.5, 1.375), (-1.0, 1.435), (-0.4, 1.465), (0.05, 1.445), (0.3, 1.38), (1.12, 0.9), (1.2, 0.86)],
    belt=0.92,
    base=0.84,
)
WINDOWS = [(0.76, 0.955), (0.15, 1.3), (-0.3, 1.352), (-0.9, 1.335), (-1.3, 1.25), (-1.45, 1.13), (-1.33, 1.035), (-0.6, 0.98)]
PANES = [
    [(0.46, 0.972), (0.46, 1.09), (0.13, 1.278), (-0.27, 1.328), (-0.27, 0.99)],
    [(0.7, 0.967), (0.495, 1.075), (0.495, 0.972)],
    [(-0.35, 0.995), (-0.35, 1.328), (-0.9, 1.313), (-1.06, 1.28), (-1.06, 1.025)],
    [(-1.11, 1.03), (-1.11, 1.268), (-1.28, 1.228), (-1.4, 1.128), (-1.32, 1.055)],
]

def build():
    meshes = new_meshes()
    panels().pour(meshes)
    glasshouse(meshes)
    fittings(meshes)
    wheel(meshes["wheel"], RADIUS, 0.21)
    return meshes


def panels():
    """The painted body with its lamps and doors, before the glass goes on."""
    shell = SHELL.build(spread(-2.1, 2.1, 19, -2.05, 2.05))
    front(shell)
    rear(shell)
    gaps(shell)
    shell.draw(SIDE, [(-2.2, 0.1), (2.2, 0.1), (2.2, 0.245), (-2.2, 0.245)], TRIM, over=PAINT)
    wheel_arches(shell, AXLES, 0.385, RADIUS, 0.6)
    return shell


def front(shell):
    lamp = rounded([(0.33, 0.655), (0.62, 0.725), (0.88, 0.81), (0.86, 0.72), (0.7, 0.615), (0.4, 0.595)], 0.03)
    shell.draw(FRONT, lamp, HEADLIGHT, mirrored=True)
    for y, z in ((0.5, 0.65), (0.64, 0.685)):
        shell.draw(FRONT, circle(0.034, 8, y, z), CHROME, mirrored=True, over=HEADLIGHT)
    shell.draw(FRONT, rounded([(-0.33, 0.52), (0.33, 0.52), (0.4, 0.66), (0.33, 0.69), (-0.33, 0.69), (-0.4, 0.66)], 0.03), TRIM)
    for z in (0.555, 0.6, 0.645):
        shell.draw(FRONT, rectangle(0.66, 0.007, 0, z), CHROME, over=TRIM)
    shell.draw(FRONT, circle(0.052, 12, 0, 0.605), CHROME)
    shell.draw(FRONT, rounded([(-0.56, 0.24), (0.56, 0.24), (0.47, 0.36), (-0.47, 0.36)], 0.03), TRIM)
    shell.draw(FRONT, rounded([(0.6, 0.27), (0.8, 0.3), (0.8, 0.46), (0.64, 0.4)], 0.02), TRIM, mirrored=True)
    number_plate(shell, FRONT, 0.385)


def rear(shell):
    lamp = rounded([(0.4, 0.76), (0.44, 0.88), (0.6, 0.91), (0.89, 0.93), (0.89, 0.76), (0.62, 0.71)], 0.03)
    shell.draw(REAR, lamp, TAILLIGHT, mirrored=True)
    shell.draw(REAR, rounded([(0.6, 0.76), (0.6, 0.8), (0.84, 0.83), (0.84, 0.78)], 0.01, 1), INDICATOR, mirrored=True, over=TAILLIGHT)
    shell.draw(REAR, rounded([(-0.64, 0.2), (0.64, 0.2), (0.54, 0.4), (-0.54, 0.4)], 0.04), TRIM)
    shell.draw(REAR, circle(0.045, 12, 0, 0.83), CHROME)
    number_plate(shell, REAR, 0.62)
    shell.line(REAR, [(-0.56, 0.55), (0.56, 0.55)], GAP, over=PAINT)
    shell.line(REAR, [(0.6, 0.72), (0.56, 0.55)], GAP, over=PAINT, mirrored=True)


def gaps(shell):
    low, high = 0.28, 1.0
    shell.line(SIDE, [(0.93, high), (0.93, 0.6), (0.84, low)], GAP, over=PAINT)
    shell.line(SIDE, [(-0.31, high), (-0.31, low)], GAP, over=PAINT)
    shell.line(SIDE, [(-1.12, high), (-1.1, 0.78), (-0.86, 0.6), (-0.78, low)], GAP, over=PAINT)
    shell.line(SIDE, [(0.84, low), (-0.78, low)], GAP, over=PAINT)
    shell.line(TOP, [(1.02, 0.79), (1.5, 0.75), (1.84, 0.64), (1.95, 0.45), (1.99, 0)], GAP, over=PAINT, mirrored=True)
    fuel_flap(shell, -1.55, 0.77)


def glasshouse(meshes):
    cabin = CABIN.build(spread(-2.02, 1.2, 15, -1.98, -1.6, -1.5, 0.05, 0.3))
    glaze(cabin, SIDE, WINDOWS, PANES, corner=0.03)
    glaze(cabin, FRONT, [(-0.72, 0.965), (0.72, 0.965), (0.55, 1.385), (0, 1.41), (-0.55, 1.385)])
    glaze(cabin, REAR, [(-0.6, 1.02), (0.6, 1.02), (0.52, 1.295), (-0.52, 1.295)])
    cabin.pour(meshes)


def fittings(meshes):
    door_mirror(meshes, 0.62, 0.8, 1.0)
    for x in (-0.18, -0.95):
        door_handle(meshes, x, 0.885, 0.82)
    wiper(meshes, (1.0, 0.3, 0.975), (0.88, -0.32, 1.055))
    wiper(meshes, (1.0, -0.25, 0.975), (0.8, -0.66, 1.035))
    aerial(meshes, -1.2, 1.41)
