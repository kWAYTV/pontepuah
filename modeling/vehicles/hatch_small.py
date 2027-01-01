"""A small three-door city car with round lamps."""
from shapes.carving import FRONT, REAR, SIDE, TOP, rounded
from shapes.outlines import circle
from vehicles.bodywork import (
    CHROME, GAP, HEADLIGHT, PAINT, TAILLIGHT, TRIM, Cabin, Shell, aerial, door_handle, door_mirror, fuel_flap, glaze, new_meshes,
    number_plate, spread, wheel_arches, wiper,
)
from vehicles.wheels import wheel, wheel_positions

AXLES = (1.17, -1.13)
RADIUS = 0.3
TRACK = 0.71
SPEC = {
    "length": 3.6,
    "width": 1.66,
    "height": 1.5,
    "wheelRadius": RADIUS,
    "wheels": wheel_positions(AXLES, RADIUS, TRACK),
}
SHELL = Shell(
    half=[(-1.8, 0.6), (-1.75, 0.7), (-1.62, 0.775), (-1.2, 0.815), (0, 0.825), (1.1, 0.81), (1.5, 0.765), (1.68, 0.69), (1.76, 0.58), (1.8, 0.46)],
    sill=[(-1.8, 0.4), (-1.74, 0.29), (-1.55, 0.22), (-1.2, 0.18), (1.3, 0.17), (1.6, 0.19), (1.75, 0.24), (1.8, 0.33)],
    shoulder=[(-1.8, 0.76), (-1.75, 0.87), (-1.6, 0.935), (0, 0.92), (0.8, 0.92), (1.3, 0.885), (1.6, 0.81), (1.75, 0.71), (1.8, 0.62)],
    deck=[(-1.8, 0.8), (-1.75, 0.92), (-1.6, 0.98), (0, 0.98), (0.8, 1.0), (1.3, 0.965), (1.6, 0.89), (1.75, 0.79), (1.8, 0.69)],
)
CABIN = Cabin(
    half=[(-1.75, 0.66), (-1.4, 0.72), (-0.6, 0.765), (0.3, 0.765), (1.0, 0.71)],
    roof=[(-1.73, 0.88), (-1.69, 0.98), (-1.42, 1.32), (-1.32, 1.385), (-0.9, 1.46), (-0.4, 1.495), (0.05, 1.475), (0.27, 1.41), (0.92, 0.95), (1.0, 0.88)],
    belt=0.93,
    base=0.86,
    lean=0.36,
    corner=0.14,
)
WINDOWS = [(0.66, 0.98), (0.17, 1.33), (-0.3, 1.385), (-0.85, 1.35), (-1.17, 1.24), (-1.23, 1.1), (-1.1, 1.0)]
PANES = [
    [(0.62, 0.997), (0.15, 1.305), (-0.38, 1.36), (-0.38, 1.0)],
    [(-0.45, 1.0), (-0.45, 1.355), (-0.84, 1.327), (-1.145, 1.222), (-1.2, 1.1), (-1.09, 1.02)],
]


def build():
    meshes = new_meshes()
    shell = SHELL.build(spread(-1.8, 1.8, 18, -1.75, 1.75))
    front(shell)
    rear(shell)
    gaps(shell)
    shell.draw(SIDE, [(-1.9, 0.1), (1.9, 0.1), (1.9, 0.235), (-1.9, 0.235)], TRIM, over=PAINT)
    wheel_arches(shell, AXLES, 0.345, RADIUS, 0.55, flare=0.024)
    shell.pour(meshes)
    glasshouse(meshes)
    fittings(meshes)
    wheel(meshes["wheel"], RADIUS, 0.19, spokes=7, spread=0.8)
    return meshes


def front(shell):
    shell.draw(FRONT, circle(0.115, 16, 0.535, 0.735), CHROME, mirrored=True)
    shell.draw(FRONT, circle(0.1, 16, 0.535, 0.735), HEADLIGHT, mirrored=True, over=CHROME)
    shell.draw(FRONT, circle(0.045, 10, 0.535, 0.735), CHROME, mirrored=True, over=HEADLIGHT)
    shell.draw(FRONT, circle(0.05, 10, 0.55, 0.52), HEADLIGHT, mirrored=True)
    shell.draw(FRONT, rounded([(-0.3, 0.645), (0.3, 0.645), (0.3, 0.665), (-0.3, 0.665)], 0.008, 1), CHROME)
    shell.draw(FRONT, circle(0.05, 12, 0, 0.655), CHROME)
    shell.draw(FRONT, rounded([(-0.5, 0.25), (0.5, 0.25), (0.42, 0.38), (-0.42, 0.38)], 0.04), TRIM)
    number_plate(shell, FRONT, 0.42)


def rear(shell):
    shell.draw(REAR, rounded([(0.55, 0.68), (0.55, 0.91), (0.75, 0.93), (0.76, 0.7)], 0.05), TAILLIGHT, mirrored=True)
    shell.draw(REAR, rounded([(0.61, 0.76), (0.61, 0.84), (0.7, 0.85), (0.7, 0.77)], 0.02, 1), PAINT, mirrored=True, over=TAILLIGHT)
    shell.draw(REAR, rounded([(-0.55, 0.2), (0.55, 0.2), (0.48, 0.4), (-0.48, 0.4)], 0.04), TRIM)
    shell.draw(REAR, circle(0.042, 12, 0, 0.88), CHROME)
    number_plate(shell, REAR, 0.65)
    shell.line(REAR, [(-0.5, 0.53), (0.5, 0.53)], GAP, over=PAINT)
    shell.line(REAR, [(0.52, 0.9), (0.5, 0.53)], GAP, over=PAINT, mirrored=True)


def gaps(shell):
    shell.line(SIDE, [(0.77, 1.02), (0.78, 0.6), (0.68, 0.28)], GAP, over=PAINT)
    shell.line(SIDE, [(-0.45, 1.02), (-0.45, 0.5), (-0.36, 0.28)], GAP, over=PAINT)
    shell.line(SIDE, [(0.68, 0.28), (-0.36, 0.28)], GAP, over=PAINT)
    shell.line(TOP, [(0.88, 0.72), (1.3, 0.68), (1.58, 0.56), (1.69, 0.36), (1.72, 0)], GAP, over=PAINT, mirrored=True)
    fuel_flap(shell, -1.35, 0.78)


def glasshouse(meshes):
    cabin = CABIN.build(spread(-1.73, 1.0, 15, -1.69, -1.42, 0.05, 0.27))
    glaze(cabin, SIDE, WINDOWS, PANES, corner=0.03)
    glaze(cabin, FRONT, [(-0.66, 1.005), (0.66, 1.005), (0.51, 1.405), (0, 1.435), (-0.51, 1.405)])
    glaze(cabin, REAR, [(-0.55, 1.04), (0.55, 1.04), (0.46, 1.3), (-0.46, 1.3)])
    cabin.pour(meshes)


def fittings(meshes):
    door_mirror(meshes, 0.52, 0.735, 1.03)
    door_handle(meshes, -0.32, 0.82, 0.81, CHROME[1], "details")
    wiper(meshes, (0.87, 0.26, 1.005), (0.75, -0.3, 1.09))
    wiper(meshes, (0.87, -0.24, 1.005), (0.66, -0.6, 1.08))
    aerial(meshes, -1.05, 1.42)
