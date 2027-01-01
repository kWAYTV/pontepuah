"""What stands and hangs in a clothes shop that prints its own shirts."""
from math import cos, pi, sin

from shapes.limbs import limb
from shapes.outlines import circle, rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, ellipsoid, lathe
from shapes.walls import panel

BLACK, STEEL = srgb("17171a"), srgb("b4b7bb")
DENIM, DENIM_SEAM = srgb("4f7ea6"), srgb("2f587e")
GARMENTS = tuple(srgb(tone) for tone in ("17181b", "26344f", "a32a30", "26272b", "d9d6cc", "4f6f8f", "1c1d20", "2b4a94", "5b5d63", "2f6a4a", "37303f", "8a7a5c", "1a1b1e"))


def clothes_rail(model, length, seed=0):
    """Full of shirts and jackets on hangers, along x."""
    for x in (-length / 2, length / 2):
        beam(model, (x, 0, 0.03), (x, 0, 1.5), 0.035, STEEL, caps=False)
        box(model, (x - 0.02, -0.26, 0), (x + 0.02, 0.26, 0.04), STEEL)
    beam(model, (-length / 2, 0, 1.5), (length / 2, 0, 1.5), 0.035, STEEL)
    count = int(length / 0.085)
    for i in range(1, count):
        x, tone = -length / 2 + i * length / count, GARMENTS[(i * 7 + seed * 3 + i // 4) % len(GARMENTS)]
        hem = 0.62 + 0.13 * ((i * 5 + seed) % 4)
        side = [(-0.24, 1.3), (-0.2, hem), (0.2, hem), (0.24, 1.3), (0.05, 1.43), (-0.05, 1.43)]
        for face in (1, -1):
            model.face([(x + face * 0.022, face * y, z) for y, z in side], tone)
        model.face([(x - 0.022, -0.24, 1.3), (x + 0.022, -0.24, 1.3), (x + 0.022, -0.05, 1.43), (x - 0.022, -0.05, 1.43)], tone)
        model.face([(x - 0.022, -0.2, hem), (x + 0.022, -0.2, hem), (x + 0.022, -0.24, 1.3), (x - 0.022, -0.24, 1.3)], tone)
        model.face([(x + 0.022, 0.2, hem), (x - 0.022, 0.2, hem), (x - 0.022, 0.24, 1.3), (x + 0.022, 0.24, 1.3)], tone)


def grid_panel(wall, left, right, bottom, top):
    """The black wire grid that clothes hang from."""
    for i in range(int((right - left) / 0.2) + 1):
        panel(wall, rectangle(0.012, top - bottom, left + i * 0.2, bottom), BLACK, 0.03)
    for i in range(int((top - bottom) / 0.2) + 1):
        panel(wall, [(left, bottom + i * 0.2), (right, bottom + i * 0.2), (right, bottom + i * 0.2 + 0.012), (left, bottom + i * 0.2 + 0.012)], BLACK, 0.032)


def hung_shirt(wall, u, v, color, drawing):
    """A T-shirt flat on the wall with a drawing on its chest. `v` is its hem."""
    panel(wall, rectangle(0.46, 0.62, u, v), color, 0.06)
    for side in (-1, 1):
        sleeve = [(u + side * 0.23, v + 0.4), (u + side * 0.4, v + 0.36), (u + side * 0.44, v + 0.5), (u + side * 0.23, v + 0.64)]
        panel(wall, sleeve if side > 0 else sleeve[::-1], color, 0.058)
    panel(wall, circle(0.08, 12, u, v + 0.62), BLACK, 0.064)
    panel(wall, circle(0.11, 14, u, v + 0.34), drawing, 0.064)
    for i in range(2):
        panel(wall, rectangle(0.26 - i * 0.08, 0.025, u, v + 0.16 - i * 0.05), drawing, 0.064)


def hung_jacket(wall, u, v, drawing):
    """The painted back of a denim jacket. `v` is its hem."""
    panel(wall, rectangle(0.52, 0.56, u, v), DENIM, 0.07)
    for side in (-1, 1):
        sleeve = [(u + side * 0.26, v + 0.55), (u + side * 0.3, v - 0.04), (u + side * 0.43, v - 0.02), (u + side * 0.39, v + 0.46)]
        panel(wall, sleeve if side > 0 else sleeve[::-1], srgb("456f95"), 0.066)
    panel(wall, rectangle(0.52, 0.07, u, v), DENIM_SEAM, 0.074)
    panel(wall, rectangle(0.52, 0.015, u, v + 0.43), DENIM_SEAM, 0.074)
    panel(wall, rectangle(0.22, 0.07, u, v + 0.55), DENIM_SEAM, 0.074)
    for i, width in enumerate((0.3, 0.38, 0.26)):
        panel(wall, rectangle(width, 0.05, u, v + 0.32 - i * 0.085), drawing, 0.076)


def cap(model, color):
    """Faces -y."""
    ellipsoid(model, (0, 0, 0), (0.1, 0.11, 0.1), color, rings=5, sides=12)
    box(model, (-0.085, -0.2, -0.015), (0.085, -0.05, 0.005), BLACK, underside=True)
    panel(model, circle(0.045, 12, 0, 0.045), WHITE, 0.112)


def mannequin(model, shirt, trousers, drawing=WHITE):
    """Without a head, on a round foot. Faces -y."""
    lathe(model, [(0.2, 0), (0.2, 0.02), (0.03, 0.04)], 16, STEEL)
    for side in (-1, 1):
        limb(model, [((side * 0.1, 0, 0.95), 0.1, 0.1), ((side * 0.11, 0, 0.5), 0.075, 0.08), ((side * 0.11, 0.01, 0.06), 0.065, 0.07)], trousers, up=(0, 1, 0))
        limb(model, [((side * 0.18, 0, 1.44), 0.06, 0.07), ((side * 0.27, 0, 1.24), 0.065, 0.07)], shirt, up=(0, 1, 0))
        limb(model, [((side * 0.26, 0, 1.26), 0.035, 0.035), ((side * 0.3, -0.02, 0.88), 0.03, 0.03)], WHITE, up=(0, 1, 0))
    limb(model, [((0, 0, 0.86), 0.18, 0.12), ((0, 0, 1.12), 0.155, 0.11), ((0, 0, 1.36), 0.2, 0.13), ((0, 0, 1.5), 0.13, 0.09)], shirt, sides=14, up=(0, 1, 0))
    lathe(model.at(0, 0, 1.49), [(0.055, 0), (0.05, 0.09), (0, 0.095)], 10, WHITE)
    panel(model, circle(0.075, 14, 0, 1.3), drawing, 0.135)


def screen_press(model):
    """A carousel for printing shirts: four boards below and four blue screens above."""
    beam(model, (0, 0, 0), (0, 0, 1.1), 0.12, STEEL)
    for i in range(3):
        angle = 2 * pi * i / 3
        beam(model, (0, 0, 0.1), (0.5 * cos(angle), 0.5 * sin(angle), 0.03), 0.06, STEEL)
    for i in range(4):
        arm = model.at(0, 0, 0, 90 * i + 20)
        beam(arm, (0, 0, 0.85), (0, -0.55, 0.85), 0.05, STEEL)
        box(arm, (-0.2, -1.05, 0.86), (0.2, -0.45, 0.89), srgb("caa877"), underside=True)
        beam(arm, (0, 0, 1.08), (0, -0.4, 1.16), 0.05, STEEL)
        low, high = (-0.32, 1.12), (-0.92, 1.42)
        frame = [(-0.27, *low), (0.27, *low), (0.27, *high), (-0.27, *high)]
        mesh = [(x * 0.84, y + (0.05 if y < -0.6 else -0.05), z + (-0.02 if z > 1.3 else 0.03)) for x, y, z in frame]
        arm.face(frame[::-1], STEEL)
        arm.face([(x, y, z + 0.006) for x, y, z in mesh[::-1]], srgb("2f9be0"))
        arm.face(frame, STEEL)
        arm.face([(x, y, z - 0.006) for x, y, z in mesh], srgb("2f9be0"))


def folded_shirts(model, width, seed=0):
    """Piles along x on a shelf."""
    count = int(width / 0.34)
    for i in range(count):
        x = -width / 2 + (i + 0.5) * width / count
        for k in range(3 + (i * 5 + seed) % 3):
            box(model, (x - 0.14, -0.15, k * 0.04), (x + 0.14, 0.15, k * 0.04 + 0.034), GARMENTS[(i * 3 + k * 7 + seed) % len(GARMENTS)])
