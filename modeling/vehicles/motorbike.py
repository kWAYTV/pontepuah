"""A mid-size naked motorbike."""
from math import pi

from shapes.limbs import limb, pipe, torus
from shapes.outlines import arc
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, ellipsoid
from vehicles.bodywork import CHROME_COLOR, GLASS_COLOR, HEADLIGHT, INDICATOR, PLATE, TAILLIGHT, TRIM_COLOR, new_meshes
from vehicles.wheels import wheel

RADIUS = 0.31
AXLES = (0.71, -0.7)
SPEC = {
    "length": 2.1,
    "width": 0.8,
    "height": 1.15,
    "wheelRadius": RADIUS,
    "wheels": [[x, RADIUS, 0] for x in AXLES],
}
ENGINE = srgb("3c4043")
SEAT = srgb("19191b")
GOLD = srgb("a08648")


def build():
    meshes = new_meshes()
    bodywork(meshes["paint"], meshes["details"])
    engine(meshes["details"])
    forks(meshes["details"])
    controls(meshes)
    lights(meshes)
    wheel(meshes["wheel"], RADIUS, 0.15, sides=22, rim=0.74, spokes=6, spread=0.5)
    return meshes


def bodywork(paint, details):
    tank = [((0.36, 0, 0.84), 0.07, 0.05), ((0.3, 0, 0.86), 0.12, 0.1), ((0.16, 0, 0.88), 0.165, 0.13), ((-0.02, 0, 0.85), 0.14, 0.11), ((-0.16, 0, 0.79), 0.085, 0.06)]
    limb(paint, tank, WHITE, sides=14, square=0.85)
    seat = [((-0.1, 0, 0.77), 0.09, 0.03), ((-0.2, 0, 0.775), 0.13, 0.045), ((-0.42, 0, 0.785), 0.14, 0.05), ((-0.58, 0, 0.84), 0.11, 0.05), ((-0.78, 0, 0.87), 0.08, 0.035)]
    limb(details, seat, SEAT, sides=12, square=0.8)
    tail = [((-0.3, 0, 0.72), 0.1, 0.03), ((-0.55, 0, 0.78), 0.11, 0.05), ((-0.8, 0, 0.84), 0.075, 0.035), ((-0.88, 0, 0.855), 0.045, 0.02)]
    limb(paint, tail, WHITE, sides=10, square=0.8)
    for side in (-1, 1):
        shroud = [((0.42, side * 0.13, 0.72), 0.02, 0.07), ((0.32, side * 0.16, 0.77), 0.025, 0.085), ((0.16, side * 0.155, 0.76), 0.02, 0.05)]
        limb(paint, shroud, WHITE, sides=8)
        limb(paint, [((-0.12, side * 0.12, 0.66), 0.015, 0.04), ((-0.25, side * 0.13, 0.65), 0.02, 0.065), ((-0.36, side * 0.11, 0.68), 0.012, 0.03)], WHITE, sides=8)
    guard = arc(RADIUS + 0.025, 8, 0.12 * pi, 0.78 * pi, AXLES[0], RADIUS)
    limb(paint, [((u, 0, v), 0.075, 0.01) for u, v in guard], WHITE, sides=8, square=0.7)
    limb(details, [((-0.84, 0, 0.8), 0.05, 0.012), ((-0.96, 0, 0.66), 0.06, 0.012), ((-1.02, 0, 0.55), 0.07, 0.01)], TRIM_COLOR, sides=8)
    box(details, (-1.035, -0.1, 0.56), (-1.015, 0.1, 0.7), PLATE[1], underside=True)


def engine(details):
    limb(details, [((-0.24, 0, 0.42), 0.12, 0.08), ((-0.16, 0, 0.42), 0.16, 0.13), ((0.08, 0, 0.42), 0.17, 0.13), ((0.17, 0, 0.44), 0.12, 0.08)], ENGINE, sides=12, square=0.6)
    for i in range(5):
        z = 0.54 + i * 0.035
        limb(details, [((0.06 + i * 0.012, 0, z), 0.15, 0.1), ((0.06 + i * 0.012, 0, z + 0.02), 0.15, 0.1)], ENGINE, sides=10, square=0.5, up=(1, 0, 0))
    for side in (-1, 1):
        beam(details, (0.0, side * 0.16, 0.42), (0.0, side * 0.195, 0.42), 0.2, CHROME_COLOR, sides=14)
        pipe(details, [(0.38, side * 0.05, 0.86), (0.3, side * 0.12, 0.68), (-0.1, side * 0.13, 0.62), (-0.26, side * 0.12, 0.42), (-0.22, side * 0.1, 0.32)], 0.022, TRIM_COLOR)
        pipe(details, [(-0.22, side * 0.12, 0.64), (-0.5, side * 0.09, 0.74)], 0.016, TRIM_COLOR)
        limb(details, [((-0.2, side * 0.11, 0.38), 0.025, 0.035), ((-0.45, side * 0.105, 0.34), 0.02, 0.03), ((-0.72, side * 0.105, RADIUS), 0.018, 0.028)], CHROME_COLOR, sides=8)
        pipe(details, [(0.18, side * 0.06, 0.56), (0.27, side * 0.07, 0.42), (0.2, side * 0.07, 0.27), (-0.1, side * 0.06, 0.25)], 0.022, CHROME_COLOR)
    limb(details, [((0.36, 0, 0.42), 0.13, 0.02), ((0.42, 0, 0.7), 0.14, 0.02)], SEAT, sides=8, square=0.5, up=(1, 0, 0))
    exhaust = [((-0.1, -0.08, 0.25), 0.025, 0.025), ((-0.3, -0.14, 0.27), 0.03, 0.03), ((-0.4, -0.17, 0.32), 0.05, 0.055), ((-0.7, -0.185, 0.44), 0.052, 0.058), ((-0.76, -0.185, 0.465), 0.035, 0.04)]
    limb(details, exhaust, CHROME_COLOR, sides=10)
    beam(details, (-0.42, 0, 0.42), (-0.32, 0, 0.7), 0.07, GOLD, sides=8)


def forks(details):
    for side in (-1, 1):
        beam(details, (0.72, side * 0.1, RADIUS - 0.02), (0.55, side * 0.1, 0.66), 0.055, TRIM_COLOR, sides=8)
        beam(details, (0.55, side * 0.1, 0.66), (0.42, side * 0.1, 0.96), 0.045, GOLD, sides=8)
        torus(details, (AXLES[0], side * 0.082, RADIUS), 0.13, 0.014, CHROME_COLOR, axis="y", sides=16, tube=4, squash=0.3)
        beam(details, (-0.1, side * 0.13, 0.33), (-0.12, side * 0.27, 0.34), 0.03, TRIM_COLOR, sides=6)
        beam(details, (-0.38, side * 0.11, 0.42), (-0.4, side * 0.24, 0.44), 0.025, TRIM_COLOR, sides=6)
    for x, z in ((0.5, 0.78), (0.43, 0.95)):
        limb(details, [((x, -0.13, z), 0.03, 0.02), ((x, 0.13, z), 0.03, 0.02)], TRIM_COLOR, sides=8, square=0.5)
    torus(details, (AXLES[1], 0.085, RADIUS), 0.1, 0.012, CHROME_COLOR, axis="y", sides=14, tube=4, squash=0.3)
    beam(details, (AXLES[1], -0.12, RADIUS), (AXLES[1], 0.12, RADIUS), 0.05, TRIM_COLOR, sides=8)
    beam(details, (AXLES[0], -0.12, RADIUS), (AXLES[0], 0.12, RADIUS), 0.045, TRIM_COLOR, sides=8)


def controls(meshes):
    details = meshes["details"]
    pipe(details, [(0.27, -0.37, 1.02), (0.34, -0.2, 1.06), (0.41, -0.07, 1.0), (0.41, 0.07, 1.0), (0.34, 0.2, 1.06), (0.27, 0.37, 1.02)], 0.013, TRIM_COLOR)
    for side in (-1, 1):
        beam(details, (0.31, side * 0.27, 1.04), (0.265, side * 0.39, 1.015), 0.04, SEAT, sides=8)
        pipe(details, [(0.36, side * 0.22, 1.05), (0.385, side * 0.28, 1.03), (0.35, side * 0.37, 1.01)], 0.008, CHROME_COLOR, sides=5)
        pipe(details, [(0.35, side * 0.22, 1.06), (0.36, side * 0.29, 1.13)], 0.008, TRIM_COLOR, sides=5)
        ellipsoid(details, (0.36, side * 0.32, 1.145), (0.02, 0.06, 0.035), TRIM_COLOR, rings=5, sides=10)
        ellipsoid(meshes["glass"], (0.352, side * 0.32, 1.145), (0.018, 0.052, 0.029), GLASS_COLOR, rings=5, sides=8)
        for x, y, z in ((0.5, 0.17, 0.86), (-0.84, 0.13, 0.82)):
            beam(details, (x, side * (y - 0.08), z), (x, side * y, z), 0.015, TRIM_COLOR, sides=4)
            ellipsoid(details, (x, side * (y + 0.02), z), (0.02, 0.03, 0.018), INDICATOR[1], rings=4, sides=6)
    limb(details, [((0.42, 0, 1.0), 0.06, 0.03), ((0.46, 0, 1.04), 0.07, 0.035), ((0.48, 0, 1.08), 0.05, 0.012)], TRIM_COLOR, sides=8)


def lights(meshes):
    limb(meshes["details"], [((0.45, 0, 0.88), 0.05, 0.05), ((0.52, 0, 0.88), 0.09, 0.09), ((0.59, 0, 0.88), 0.1, 0.1)], TRIM_COLOR, sides=14)
    limb(meshes["headlights"], [((0.588, 0, 0.88), 0.09, 0.09), ((0.605, 0, 0.88), 0.075, 0.075), ((0.615, 0, 0.88), 0.03, 0.03)], HEADLIGHT[1], sides=14)
    limb(meshes["taillights"], [((-0.87, 0, 0.85), 0.045, 0.02), ((-0.9, 0, 0.855), 0.04, 0.016)], TAILLIGHT[1], sides=8)
