"""Ravachol, the pharmacist's parrot, on his perch."""
from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import beam, ellipsoid, lathe

GREEN = srgb("5f8f4e")
GREY_GREEN = srgb("8aa285")
DARK_GREEN = srgb("3c6b41")
WING_TIP = srgb("2c4f3a")
TAIL_RED = srgb("b8342e")
BEAK = srgb("3a3836")
EYE_PATCH = srgb("efece2")
PUPIL = srgb("141312")
FEET = srgb("77726a")
WOOD = srgb("6e4a2c")
PERCH_HEIGHT = 0.12
BODY = [(0, 0.125), (0.09, 0.15), (0.135, 0.23), (0.14, 0.31), (0.116, 0.4), (0.12, 0.48), (0.098, 0.555), (0.055, 0.595), (0, 0.605)]


def build():
    parrot = Model()
    perch(parrot)
    lathe(parrot, BODY, 11, GREEN)
    ellipsoid(parrot, (0.052, 0, 0.285), (0.112, 0.108, 0.13), GREY_GREEN, rings=5, sides=10)
    wings(parrot)
    tail(parrot)
    face(parrot)
    feet(parrot)
    return {"parrot": parrot}


def perch(parrot):
    lathe(parrot, [(0.13, 0), (0.13, 0.02), (0.025, 0.035), (0.022, 0.1), (0, 0.1)], 8, WOOD)
    beam(parrot, (0, -0.17, 0.1), (0, 0.17, 0.1), 0.045, WOOD, sides=6)


def wings(parrot):
    for side in (-1, 1):
        wing = parrot.at(-0.035, side * 0.128, 0.28, turn=side * -8)
        ellipsoid(wing, (0, 0, 0), (0.105, 0.035, 0.155), DARK_GREEN, rings=5, sides=8)
        ellipsoid(wing, (-0.06, side * 0.004, -0.09), (0.07, 0.026, 0.1), WING_TIP, rings=4, sides=6)


def tail(parrot):
    for y, color in ((-0.032, DARK_GREEN), (0.032, DARK_GREEN), (0, TAIL_RED)):
        beam(parrot, (-0.08, y, 0.2), (-0.23, y * 1.3, 0.02), 0.06, color, end_thickness=0.035)


def face(parrot):
    ellipsoid(parrot, (0.125, 0, 0.47), (0.05, 0.036, 0.045), BEAK, rings=4, sides=8)
    lathe(parrot.at(0.155, 0, 0.402), [(0, 0), (0.022, 0.05), (0, 0.09)], 6, BEAK)
    for side in (-1, 1):
        ellipsoid(parrot, (0.075, side * 0.074, 0.495), (0.036, 0.024, 0.036), EYE_PATCH, rings=4, sides=7)
        ellipsoid(parrot, (0.088, side * 0.092, 0.5), (0.02, 0.012, 0.02), PUPIL, rings=3, sides=6)


def feet(parrot):
    for y in (-0.05, 0.05):
        ellipsoid(parrot, (0.012, y, PERCH_HEIGHT + 0.004), (0.045, 0.024, 0.022), FEET, rings=3, sides=6)
