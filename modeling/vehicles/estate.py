"""An estate car, longer behind than the hatchback and with rails on its roof."""
from shapes.carving import FRONT, REAR, SIDE, TOP
from shapes.limbs import limb
from vehicles import car
from vehicles.bodywork import (
    GAP, PAINT, TRIM, TRIM_COLOR, Cabin, Shell, aerial, door_handle, door_mirror, fuel_flap, glaze, new_meshes, spread, wheel_arches,
    wiper,
)
from vehicles.wheels import wheel, wheel_positions

AXLES = (1.38, -1.32)
RADIUS = 0.33
TRACK = 0.77
SPEC = {
    "length": 4.6,
    "width": 1.8,
    "height": 1.5,
    "wheelRadius": RADIUS,
    "wheels": wheel_positions(AXLES, RADIUS, TRACK),
}
SHELL = Shell(
    half=[(-2.3, 0.68), (-2.25, 0.78), (-2.1, 0.85), (-1.6, 0.89), (0, 0.895), (1.4, 0.89), (1.86, 0.86), (2.1, 0.79), (2.25, 0.68), (2.3, 0.55)],
    sill=[(-2.3, 0.44), (-2.24, 0.32), (-2, 0.24), (-1.6, 0.19), (1.6, 0.17), (2.1, 0.18), (2.25, 0.21), (2.3, 0.29)],
    shoulder=[(-2.3, 0.76), (-2.24, 0.88), (-2.0, 0.945), (-1, 0.94), (0, 0.91), (1, 0.89), (1.65, 0.845), (2.03, 0.76), (2.23, 0.675), (2.3, 0.6)],
    deck=[(-2.3, 0.8), (-2.24, 0.93), (-2.0, 0.98), (0, 0.97), (1.02, 0.965), (1.5, 0.935), (1.98, 0.85), (2.2, 0.775), (2.3, 0.67)],
)
CABIN = Cabin(
    half=[(-2.2, 0.73), (-1.7, 0.785), (-0.8, 0.83), (0.2, 0.83), (1.15, 0.775)],
    roof=[(-2.21, 0.86), (-2.18, 0.97), (-1.96, 1.31), (-1.86, 1.38), (-1.2, 1.45), (-0.5, 1.475), (0.08, 1.45), (0.36, 1.38), (1.2, 0.9), (1.28, 0.86)],
    belt=0.92,
    base=0.84,
)
WINDOWS = [(0.83, 0.955), (0.2, 1.305), (-0.3, 1.36), (-1.1, 1.35), (-1.78, 1.275), (-1.9, 1.1), (-1.85, 1.035), (-0.6, 0.98)]
PANES = [
    [(0.52, 0.972), (0.52, 1.09), (0.18, 1.283), (-0.27, 1.335), (-0.27, 0.99)],
    [(0.77, 0.967), (0.555, 1.075), (0.555, 0.972)],
    [(-0.35, 0.995), (-0.35, 1.337), (-1.1, 1.327), (-1.16, 1.32), (-1.16, 1.02)],
    [(-1.22, 1.025), (-1.22, 1.313), (-1.75, 1.254), (-1.86, 1.1), (-1.82, 1.055)],
]


def build():
    meshes = new_meshes()
    shell = panels()
    shell.pour(meshes)
    glasshouse(meshes)
    fittings(meshes)
    wheel(meshes["wheel"], RADIUS, 0.21)
    return meshes


def panels():
    """The painted body with its lamps and doors, before the glass goes on."""
    shell = SHELL.build(spread(-2.3, 2.3, 18, -2.25, 2.25))
    car.front(shell)
    car.rear(shell)
    gaps(shell)
    shell.draw(SIDE, [(-2.4, 0.1), (2.4, 0.1), (2.4, 0.245), (-2.4, 0.245)], TRIM, over=PAINT)
    wheel_arches(shell, AXLES, 0.385, RADIUS, 0.6)
    return shell


def gaps(shell):
    low, high = 0.28, 1.0
    shell.line(SIDE, [(1.0, high), (1.0, 0.6), (0.91, low)], GAP)
    shell.line(SIDE, [(-0.31, high), (-0.31, low)], GAP)
    shell.line(SIDE, [(-1.18, high), (-1.15, 0.78), (-0.9, 0.6), (-0.82, low)], GAP, over=PAINT)
    shell.line(SIDE, [(0.91, low), (-0.82, low)], GAP, over=PAINT)
    shell.line(TOP, [(1.1, 0.79), (1.65, 0.75), (2.02, 0.64), (2.14, 0.45), (2.18, 0)], GAP, over=PAINT, mirrored=True)
    fuel_flap(shell, -1.65, 0.77)


def glasshouse(meshes):
    cabin = CABIN.build(spread(-2.21, 1.28, 15, -2.18, -1.96, -1.86, 0.08, 0.36))
    glaze(cabin, SIDE, WINDOWS, PANES, corner=0.03)
    glaze(cabin, FRONT, [(-0.72, 0.965), (0.72, 0.965), (0.555, 1.39), (0, 1.415), (-0.555, 1.39)])
    glaze(cabin, REAR, [(-0.62, 1.02), (0.62, 1.02), (0.55, 1.3), (-0.55, 1.3)])
    cabin.pour(meshes)


def fittings(meshes):
    door_mirror(meshes, 0.69, 0.805, 1.0)
    for x in (-0.18, -1.0):
        door_handle(meshes, x, 0.89, 0.82)
    wiper(meshes, (1.08, 0.3, 0.975), (0.96, -0.32, 1.055))
    wiper(meshes, (1.08, -0.25, 0.975), (0.88, -0.66, 1.035))
    aerial(meshes, -1.5, 1.41)
    for side in (-1, 1):
        y = side * 0.56
        rail = [((-1.7, y, 1.36), 0.014, 0.018), ((-1.5, y, 1.435), 0.013, 0.014), ((-0.6, y, 1.485), 0.013, 0.014), ((-0.1, y, 1.46), 0.013, 0.014), ((0.04, y, 1.4), 0.014, 0.018)]
        limb(meshes["details"], rail, TRIM_COLOR, sides=6)
