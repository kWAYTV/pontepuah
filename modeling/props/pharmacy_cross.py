"""The green cross of a chemist's, hung from the wall. The wall is at x = 0 and the sign sticks out towards +x."""
from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import beam, box, loft

FRAME, GREEN, PALE = srgb("2a2f2d"), srgb("12c25a"), srgb("b8ffd0")
MIDDLE, HIGH, ARM, WIDE = 0.62, 3.3, 0.42, 0.15


def build():
    cross, light = Model(), Model()
    outline = plus(ARM, WIDE)
    loft(cross, [[(x, y, z) for x, z in outline] for y in (0.08, -0.08)], FRAME)
    for side in (-1, 1):
        flat(cross, plus(ARM, WIDE), side * 0.08, side, FRAME)
        flat(light, plus(ARM - 0.03, WIDE - 0.03), side * 0.084, side, GREEN)
        flat(light, plus(ARM - 0.13, 0.035), side * 0.087, side, PALE)
    for z in (HIGH - 0.09, HIGH + 0.09):
        beam(cross, (0, 0, z), (MIDDLE - ARM + 0.02, 0, z), 0.035, FRAME)
    box(cross, (0, -0.07, HIGH - 0.16), (0.02, 0.07, HIGH + 0.16), FRAME, underside=True)
    return {"pharmacy-cross": cross, "light": light}


def plus(arm, wide):
    """Anticlockwise when seen from -y."""
    points = [(arm, -wide), (arm, wide), (wide, wide), (wide, arm), (-wide, arm), (-wide, wide), (-arm, wide), (-arm, -wide), (-wide, -wide), (-wide, -arm), (wide, -arm), (wide, -wide)]
    return [(MIDDLE + x, HIGH + z) for x, z in points]


def flat(model, outline, y, side, color):
    points = [(x, y, z) for x, z in outline]
    quads = [[points[i] for i in pick] for pick in ((0, 1, 6, 7), (2, 3, 4, 5), (8, 9, 10, 11))]
    for quad in quads:
        model.face(quad if side < 0 else quad[::-1], color)
