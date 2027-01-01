"""A delivery van with a short bonnet and a sliding side door."""
from shapes.carving import FRONT, REAR, SIDE, TOP, rounded
from shapes.outlines import circle, rectangle
from vehicles.bodywork import (
    CHROME, GAP, HEADLIGHT, INDICATOR, PAINT, TAILLIGHT, TRIM, TRIM_COLOR, Cabin, Shell, door_handle, door_mirror, fuel_flap, glaze,
    new_meshes, number_plate, spread, wheel_arches, wiper,
)
from vehicles.wheels import wheel, wheel_positions

AXLES = (1.62, -1.5)
RADIUS = 0.34
TRACK = 0.835
SPEC = {
    "length": 5.1,
    "width": 1.96,
    "height": 1.98,
    "wheelRadius": RADIUS,
    "wheels": wheel_positions(AXLES, RADIUS, TRACK),
}
SHELL = Shell(
    half=[(-2.55, 0.84), (-2.51, 0.91), (-2.4, 0.95), (-2.0, 0.965), (1.6, 0.965), (2.1, 0.94), (2.38, 0.86), (2.5, 0.74), (2.55, 0.6)],
    sill=[(-2.55, 0.42), (-2.5, 0.32), (-2.2, 0.27), (1.8, 0.21), (2.3, 0.21), (2.5, 0.25), (2.55, 0.33)],
    shoulder=[(-2.55, 1.0), (-2.5, 1.12), (-2.3, 1.16), (0, 1.14), (1.3, 1.1), (1.9, 1.03), (2.3, 0.93), (2.5, 0.82), (2.55, 0.72)],
    deck=[(-2.55, 1.04), (-2.5, 1.16), (-2.3, 1.2), (0, 1.2), (1.5, 1.19), (1.9, 1.14), (2.3, 1.04), (2.5, 0.92), (2.55, 0.8)],
)
CABIN = Cabin(
    half=[(-2.54, 0.895), (-2.4, 0.915), (1.0, 0.915), (1.8, 0.86)],
    roof=[(-2.54, 1.1), (-2.52, 1.75), (-2.46, 1.87), (-2.3, 1.93), (-1, 1.97), (0.2, 1.965), (0.62, 1.93), (0.85, 1.84), (1.72, 1.2), (1.85, 1.1)],
    belt=1.12,
    base=1.05,
    lean=0.13,
    corner=0.13,
    sweep=(0.2, 0),
)


def build():
    meshes = new_meshes()
    shell = SHELL.build(spread(-2.55, 2.55, 18, -2.51, 2.5))
    front(shell)
    lower_rear(shell)
    lower_gaps(shell)
    shell.draw(SIDE, [(-2.6, 0.1), (2.6, 0.1), (2.6, 0.32), (-2.6, 0.32)], TRIM, over=PAINT)
    wheel_arches(shell, AXLES, 0.4, RADIUS, 0.62)
    shell.pour(meshes)
    glasshouse(meshes)
    fittings(meshes)
    wheel(meshes["wheel"], RADIUS, 0.22, rim=0.6, spokes=6, spread=1.1)
    return meshes


def front(shell):
    lamp = rounded([(0.44, 0.68), (0.5, 0.77), (0.74, 0.9), (0.93, 1.0), (0.93, 0.8), (0.78, 0.66)], 0.04)
    shell.draw(FRONT, lamp, HEADLIGHT, mirrored=True)
    for y, z in ((0.6, 0.735), (0.74, 0.77)):
        shell.draw(FRONT, circle(0.042, 8, y, z), CHROME, mirrored=True, over=HEADLIGHT)
    shell.draw(FRONT, rounded([(-0.4, 0.63), (0.4, 0.63), (0.44, 0.78), (-0.44, 0.78)], 0.03), TRIM)
    shell.draw(FRONT, rectangle(0.8, 0.012, 0, 0.67), CHROME, over=TRIM)
    shell.draw(FRONT, rectangle(0.8, 0.012, 0, 0.73), CHROME, over=TRIM)
    shell.draw(FRONT, circle(0.066, 4, 0, 0.705), CHROME)
    shell.draw(FRONT, rounded([(-1, 0.15), (1, 0.15), (1, 0.36), (0.62, 0.4), (-0.62, 0.4), (-1, 0.36)], 0.03), TRIM)
    shell.draw(FRONT, circle(0.055, 8, 0.74, 0.44), HEADLIGHT, mirrored=True, over=PAINT)
    number_plate(shell, FRONT, 0.46)


def lower_rear(shell):
    shell.draw(REAR, rounded([(0.76, 0.7), (0.76, 1.1), (1, 1.1), (1, 0.7)], 0.02), TAILLIGHT, mirrored=True)
    shell.draw(REAR, rounded([(0.79, 0.76), (0.79, 0.85), (0.98, 0.85), (0.98, 0.76)], 0.01, 1), INDICATOR, mirrored=True, over=TAILLIGHT)
    shell.draw(REAR, rounded([(-1, 0.2), (1, 0.2), (1, 0.52), (-1, 0.52)], 0.03), TRIM)
    number_plate(shell, REAR, 0.72)
    shell.line(REAR, [(0, 0.52), (0, 1.25)], GAP, over=PAINT)
    shell.line(REAR, [(0.71, 1.25), (0.71, 0.54), (-0.71, 0.54), (-0.71, 1.25)], GAP, over=PAINT)


def lower_gaps(shell):
    shell.line(SIDE, [(1.52, 1.25), (1.5, 0.9), (1.16, 0.62), (1.12, 0.34)], GAP, over=PAINT)
    shell.line(SIDE, [(0.38, 1.25), (0.38, 0.34)], GAP, over=PAINT)
    shell.line(SIDE, [(-0.72, 1.25), (-0.72, 0.34)], GAP, over=PAINT, reach=lambda p: p.y < 0)
    shell.line(TOP, [(1.75, 0.86), (2.1, 0.83), (2.3, 0.7), (2.42, 0.4), (2.45, 0)], GAP, over=PAINT, mirrored=True)
    fuel_flap(shell, -1.95, 0.88)


def glasshouse(meshes):
    cabin = CABIN.build(spread(-2.54, 1.85, 14, -2.52, -2.46, 0.4, 0.62, 0.85))
    window = [(1.42, 1.18), (0.82, 1.68), (0.46, 1.72), (0.46, 1.18)]
    glaze(cabin, SIDE, window, [[(1.12, 1.2), (1.12, 1.4), (0.8, 1.655), (0.48, 1.695), (0.48, 1.2)], [(1.36, 1.2), (1.16, 1.365), (1.16, 1.2)]], corner=0.03)
    glaze(cabin, FRONT, [(-0.84, 1.22), (0.84, 1.22), (0.72, 1.81), (0, 1.84), (-0.72, 1.81)])
    glaze(cabin, REAR, [(0.07, 1.27), (0.66, 1.27), (0.63, 1.72), (0.07, 1.72)], mirrored=True)
    cabin.line(REAR, [(0, 1.0), (0, 1.84)], GAP, over=PAINT)
    cabin.line(REAR, [(0.71, 1.0), (0.69, 1.8), (-0.69, 1.8), (-0.71, 1.0)], GAP, over=PAINT)
    cabin.line(SIDE, [(0.38, 1.0), (0.38, 1.8)], GAP, over=PAINT)
    cabin.line(SIDE, [(-0.72, 1.0), (-0.72, 1.82), (0.38, 1.8)], GAP, over=PAINT, reach=lambda p: p.y < 0)
    cabin.draw(SIDE, [(-2.0, 1.225), (-0.72, 1.225), (-0.72, 1.255), (-2.0, 1.255)], TRIM, over=PAINT, reach=lambda p: p.y < 0)
    cabin.draw(REAR, rounded([(-0.12, 1.86), (0.12, 1.86), (0.12, 1.885), (-0.12, 1.885)], 0.01, 1), TAILLIGHT)
    cabin.pour(meshes)


def fittings(meshes):
    door_mirror(meshes, 1.22, 0.9, 1.26, size=(0.09, 0.12, 0.15), housing="details")
    door_handle(meshes, 0.52, 0.955, 1.02, TRIM_COLOR, "details")
    door_handle(meshes, 0.24, 0.96, 1.02, TRIM_COLOR, "details")
    wiper(meshes, (1.6, 0.3, 1.235), (1.47, -0.36, 1.33))
    wiper(meshes, (1.6, -0.3, 1.235), (1.36, -0.72, 1.31))
