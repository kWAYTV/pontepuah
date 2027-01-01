"""An electric kick scooter."""
from math import pi

from shapes.limbs import limb, pipe
from shapes.outlines import arc
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, ellipsoid
from vehicles.bodywork import CHROME_COLOR, HEADLIGHT, TAILLIGHT, TRIM_COLOR, new_meshes
from vehicles.wheels import wheel

RADIUS = 0.11
AXLES = (0.45, -0.43)
SPEC = {
    "length": 1.1,
    "width": 0.48,
    "height": 1.18,
    "wheelRadius": RADIUS,
    "wheels": [[x, RADIUS, 0] for x in AXLES],
}
HEAD, BAR = (0.405, 0, 0.3), (0.29, 0, 1.12)
ORANGE = srgb("d4552a")


def build():
    meshes = new_meshes()
    paint, details = meshes["paint"], meshes["details"]
    deck = [((-0.36, 0, 0.135), 0.05, 0.022), ((-0.31, 0, 0.13), 0.078, 0.03), ((0.18, 0, 0.13), 0.078, 0.03), ((0.26, 0, 0.145), 0.05, 0.032)]
    limb(paint, deck, WHITE, sides=12, square=0.55)
    limb(paint, [((0.24, 0, 0.145), 0.04, 0.032), ((0.33, 0, 0.2), 0.03, 0.03), ((0.395, 0, 0.27), 0.028, 0.03)], WHITE, sides=10)
    limb(paint, [((0.415, 0, 0.23), 0.032, 0.032), (HEAD, 0.03, 0.03), ((0.38, 0, 0.48), 0.022, 0.026), (BAR, 0.019, 0.022)], WHITE, sides=10)
    box(details, (-0.3, -0.066, 0.158), (0.18, 0.066, 0.164), TRIM_COLOR)
    fenders(details)
    handlebar(details)
    lights(meshes)
    beam(details, (-0.05, 0.06, 0.12), (-0.12, 0.15, 0.02), 0.014, CHROME_COLOR, sides=5)
    wheel(meshes["wheel"], RADIUS, 0.05, sides=18, rim=0.6, spokes=5, spread=1.1)
    return meshes


def fenders(details):
    for x, start, end in ((AXLES[0], 0.35 * pi, 0.95 * pi), (AXLES[1], 0.15 * pi, 0.85 * pi)):
        curve = arc(RADIUS + 0.018, 6, start, end, x, RADIUS)
        limb(details, [((u, 0, v), 0.032, 0.006) for u, v in curve], TRIM_COLOR, sides=6)
    for side in (-1, 1):
        pipe(details, [(0.41, side * 0.026, 0.25), (0.435, side * 0.038, 0.2), (0.45, side * 0.038, RADIUS)], 0.013, TRIM_COLOR)
        pipe(details, [(-0.33, side * 0.03, 0.135), (-0.38, side * 0.038, 0.13), (-0.43, side * 0.038, RADIUS)], 0.013, TRIM_COLOR)
        ellipsoid(details, (AXLES[0], side * 0.042, RADIUS), (0.018, 0.01, 0.018), ORANGE, rings=4, sides=8)


def handlebar(details):
    limb(details, [((0.285, -0.23, 1.13), 0.012, 0.012), ((0.292, -0.08, 1.12), 0.013, 0.013), ((0.292, 0.08, 1.12), 0.013, 0.013), ((0.285, 0.23, 1.13), 0.012, 0.012)], TRIM_COLOR)
    for side in (-1, 1):
        beam(details, (0.288, side * 0.13, 1.128), (0.284, side * 0.24, 1.133), 0.036, TRIM_COLOR, sides=10)
        pipe(details, [(0.3, side * 0.1, 1.115), (0.34, side * 0.13, 1.1), (0.335, side * 0.21, 1.095)], 0.006, CHROME_COLOR, sides=5)
    limb(details, [((0.25, 0, 1.135), 0.03, 0.012), ((0.31, 0, 1.15), 0.034, 0.02), ((0.335, 0, 1.13), 0.026, 0.014)], TRIM_COLOR, sides=8)
    pipe(details, [(0.335, 0.05, 1.11), (0.4, 0.045, 0.95), (0.4, 0.02, 0.6), (0.42, 0.02, 0.33)], 0.005, TRIM_COLOR, sides=4)


def lights(meshes):
    beam(meshes["details"], (0.3, 0, 1.075), (0.345, 0, 1.072), 0.056, TRIM_COLOR, sides=10)
    ellipsoid(meshes["headlights"], (0.343, 0, 1.072), (0.012, 0.023, 0.023), HEADLIGHT[1], rings=6, sides=8)
    ellipsoid(meshes["taillights"], (-0.525, 0, 0.215), (0.012, 0.024, 0.014), TAILLIGHT[1], rings=4, sides=8)
    ellipsoid(meshes["details"], (-0.515, 0, 0.215), (0.015, 0.028, 0.02), TRIM_COLOR, rings=4, sides=8)
    del meshes["glass"]
