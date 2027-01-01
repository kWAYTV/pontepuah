"""A small delivery truck: the cab of a van with a white box behind."""
from shapes.carving import FRONT, SIDE, TOP
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box
from vehicles import van
from vehicles.bodywork import (
    GAP, PAINT, TAILLIGHT, TRIM, TRIM_COLOR, Cabin, Shell, door_handle, door_mirror, glaze, new_meshes, spread, wheel_arches, wiper,
)
from vehicles.wheels import wheel, wheel_positions

AXLES = (2.12, -1.75)
RADIUS = 0.36
TRACK = 0.83
SPEC = {
    "length": 6.2,
    "width": 2.1,
    "height": 2.95,
    "wheelRadius": RADIUS,
    "wheels": wheel_positions(AXLES, RADIUS, TRACK),
}
SHELL = Shell(
    half=[(0.8, 0.95), (0.9, 0.965), (2.1, 0.965), (2.6, 0.94), (2.88, 0.86), (3.0, 0.74), (3.05, 0.6)],
    sill=[(0.8, 0.36), (2.3, 0.3), (2.8, 0.25), (3.0, 0.27), (3.05, 0.33)],
    shoulder=[(0.8, 1.13), (1.8, 1.1), (2.4, 1.03), (2.8, 0.93), (3.0, 0.82), (3.05, 0.72)],
    deck=[(0.8, 1.2), (2.0, 1.19), (2.4, 1.14), (2.8, 1.04), (3.0, 0.92), (3.05, 0.8)],
)
CABIN = Cabin(
    half=[(0.8, 0.9), (1.5, 0.915), (2.3, 0.86)],
    roof=[(0.8, 1.1), (0.82, 1.84), (0.9, 1.92), (1.12, 1.93), (1.35, 1.84), (2.22, 1.2), (2.35, 1.1)],
    belt=1.12,
    base=1.05,
    lean=0.13,
    corner=0.13,
    sweep=(0.2, 0),
)
BACK, FRONT_WALL, HALF, FLOOR, TOP_EDGE = -3.1, 0.72, 1.05, 0.92, 2.95
PANEL, ALUMINIUM, CHASSIS = srgb("e9eae7"), srgb("a7acae"), srgb("202325")


def build():
    meshes = new_meshes()
    cab(meshes)
    cargo(meshes["details"])
    chassis(meshes["details"])
    rear_lamps(meshes)
    wheel(meshes["wheel"], RADIUS, 0.23, rim=0.6, spokes=6, spread=1.1)
    return meshes


def cab(meshes):
    shell = SHELL.build(spread(0.8, 3.05, 12, 0.9, 3.0))
    van.front(shell)
    shell.line(SIDE, [(2.02, 1.25), (2.0, 0.9), (1.66, 0.62), (1.62, 0.38)], GAP, over=PAINT)
    shell.line(SIDE, [(0.95, 1.25), (0.95, 0.38)], GAP, over=PAINT)
    shell.line(TOP, [(2.25, 0.86), (2.6, 0.83), (2.8, 0.7), (2.92, 0.4), (2.95, 0)], GAP, over=PAINT, mirrored=True)
    shell.draw(SIDE, [(0.7, 0.1), (3.1, 0.1), (3.1, 0.38), (0.7, 0.38)], TRIM, over=PAINT)
    wheel_arches(shell, AXLES[:1], 0.42, RADIUS, 0.62)
    shell.pour(meshes)
    glass = CABIN.build(spread(0.8, 2.35, 8, 0.82, 0.9, 1.12, 1.35))
    window = [(1.92, 1.18), (1.32, 1.68), (1.02, 1.72), (1.02, 1.18)]
    glaze(glass, SIDE, window, [[(1.62, 1.2), (1.62, 1.4), (1.3, 1.655), (1.04, 1.695), (1.04, 1.2)], [(1.86, 1.2), (1.66, 1.365), (1.66, 1.2)]], corner=0.03)
    glaze(glass, FRONT, [(-0.84, 1.22), (0.84, 1.22), (0.72, 1.81), (0, 1.84), (-0.72, 1.81)])
    glass.pour(meshes)
    door_mirror(meshes, 1.72, 0.9, 1.26, size=(0.1, 0.13, 0.24), housing="details")
    door_handle(meshes, 1.08, 0.955, 1.02, TRIM_COLOR, "details")
    wiper(meshes, (2.1, 0.3, 1.235), (1.97, -0.36, 1.33))
    wiper(meshes, (2.1, -0.3, 1.235), (1.86, -0.72, 1.31))


def cargo(body):
    """The box, its metal edges and the ribs of the roller door."""
    box(body, (BACK + 0.02, -HALF + 0.02, FLOOR), (FRONT_WALL - 0.02, HALF - 0.02, TOP_EDGE - 0.02), PANEL, underside=True)
    for y in (-HALF + 0.03, HALF - 0.03):
        for z in (FLOOR + 0.02, TOP_EDGE - 0.03):
            box(body, (BACK, y - 0.03, z - 0.04), (FRONT_WALL, y + 0.03, z + 0.03), ALUMINIUM, underside=True)
        for x in (BACK + 0.03, FRONT_WALL - 0.03):
            box(body, (x - 0.03, y - 0.03, FLOOR), (x + 0.03, y + 0.03, TOP_EDGE - 0.01), ALUMINIUM)
    for x in (BACK + 0.03, FRONT_WALL - 0.03):
        box(body, (x - 0.03, -HALF, TOP_EDGE - 0.07), (x + 0.03, HALF, TOP_EDGE), ALUMINIUM, underside=True)
    for i in range(8):
        z = FLOOR + 0.08 + i * 0.225
        box(body, (BACK + 0.004, -HALF + 0.12, z), (BACK + 0.03, HALF - 0.12, z + 0.205), WHITE, underside=True)
    box(body, (BACK - 0.02, -0.12, FLOOR + 0.16), (BACK + 0.01, 0.12, FLOOR + 0.2), CHASSIS, underside=True)
    for x in (-2.1, -1.15, -0.2):
        for side in (-1, 1):
            low, high = sorted((side * (HALF - 0.02), side * (HALF - 0.008)))
            box(body, (x - 0.02, low, FLOOR + 0.06), (x + 0.02, high, TOP_EDGE - 0.08), ALUMINIUM)


def chassis(body):
    for side in (-1, 1):
        low, high = sorted((side * 0.36, side * 0.46))
        box(body, (BACK + 0.1, low, 0.62), (1.4, high, 0.8), CHASSIS, underside=True)
        guard(body, side)
        low, high = sorted((side * 0.62, side * 1.0))
        box(body, (AXLES[1] - 0.52, low, 0.76), (AXLES[1] + 0.52, high, 0.8), CHASSIS, underside=True)
        for x in (AXLES[1] - 0.5, AXLES[1] + 0.5):
            box(body, (x - 0.015, low, 0.32 if x < AXLES[1] else 0.55), (x + 0.015, high, 0.78), CHASSIS, underside=True)
    for i in range(6):
        x = BACK + 0.25 + i * 0.68
        box(body, (x - 0.05, -HALF + 0.05, 0.8), (x + 0.05, HALF - 0.05, FLOOR), CHASSIS, underside=True)
    beam(body, (AXLES[1], -0.75, RADIUS), (AXLES[1], 0.75, RADIUS), 0.11, CHASSIS, sides=8)
    box(body, (BACK + 0.04, -0.95, 0.42), (BACK + 0.12, 0.95, 0.54), ALUMINIUM, underside=True)
    for y in (-0.41, 0.41):
        box(body, (BACK + 0.06, y - 0.04, 0.5), (BACK + 0.14, y + 0.04, 0.8), CHASSIS, underside=True)
    box(body, (BACK + 0.1, -0.26, 0.6), (BACK + 0.13, 0.26, 0.71), WHITE, underside=True)
    body.face([(BACK + 0.097, 0.26, 0.6), (BACK + 0.097, 0.21, 0.6), (BACK + 0.097, 0.21, 0.71), (BACK + 0.097, 0.26, 0.71)], srgb("1d3f8f"))


def guard(body, side):
    """The rails that keep people away from the wheels, and the tank behind the right one."""
    low, high = sorted((side * 0.96, side * 0.99))
    for z in (0.44, 0.64):
        box(body, (-1.1, low, z), (0.6, high, z + 0.09), ALUMINIUM, underside=True)
    for x in (-0.95, 0.4):
        box(body, (x - 0.03, low - 0.02 * side, 0.44), (x + 0.03, high - 0.02 * side, FLOOR), CHASSIS, underside=True)
    if side < 0:
        box(body, (-0.7, -0.9, 0.4), (0.15, -0.5, 0.78), srgb("3a3f42"), underside=True)


def rear_lamps(meshes):
    name, color = TAILLIGHT
    for side in (-1, 1):
        low, high = sorted((side * 0.62, side * 0.94))
        box(meshes["details"], (BACK + 0.06, low - 0.02, 0.6), (BACK + 0.12, high + 0.02, 0.75), CHASSIS, underside=True)
        box(meshes[name], (BACK + 0.04, low, 0.62), (BACK + 0.06, high, 0.73), color, underside=True)
        box(meshes[name], (BACK - 0.012, side * 0.98 - 0.03, 2.74), (BACK, side * 0.98 + 0.03, 2.82), color, underside=True)
