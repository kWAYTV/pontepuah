"""A glass bus shelter, open towards +x, with a bench, an advertising case and the stop sign."""
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, loft

STEEL, ROOF, GLASS = srgb("4a5056"), srgb("33383d"), srgb("8fa6ac")
SEAT, BLUE, SCREEN = srgb("8a6a48"), srgb("1f4f9c"), srgb("dfe5e6")
LONG, DEEP, HIGH = 1.9, 1.35, 2.35


def build():
    shelter, glass, light = Model(), Model(), Model()
    frame(shelter)
    for a, b in ((-1.86, -0.66), (-0.6, 0.6), (0.66, 1.86)):
        pane(glass, (-DEEP + 0.03, a, 0.25), (-DEEP + 0.045, b, 2.15))
    pane(glass, (-DEEP + 0.1, -LONG - 0.008, 0.25), (-0.35, -LONG + 0.008, 2.15))
    seat(shelter)
    case(shelter, light)
    sign(shelter)
    return {"bus-stop": shelter, "glass": glass, "light": light}


def pane(glass, low, high):
    box(glass, low, high, GLASS, underside=True)


def frame(shelter):
    for y in (-LONG, -0.63, 0.63, LONG):
        box(shelter, (-DEEP, y - 0.03, -0.1), (-DEEP + 0.08, y + 0.03, HIGH), STEEL)
    for z in (0.19, 2.15):
        box(shelter, (-DEEP + 0.015, -LONG, z), (-DEEP + 0.065, LONG, z + 0.06), STEEL, underside=True)
        box(shelter, (-DEEP, -LONG - 0.02, z), (-0.3, -LONG + 0.02, z + 0.06), STEEL, underside=True)
    box(shelter, (-0.36, -LONG - 0.03, -0.1), (-0.3, -LONG + 0.03, HIGH), STEEL)
    levels = [(HIGH - 0.02, 0.94), (HIGH + 0.06, 1.0), (HIGH + 0.14, 1.0), (HIGH + 0.19, 0.9)]
    rings = [[(x - 0.62, y, z) for x, y in rectangle(1.75 * s, 4.15 * s, 0, -2.075 * s)] for z, s in levels]
    loft(shelter, rings, ROOF, start_cap=True, end_cap=True)


def seat(shelter):
    for i in range(3):
        x = -DEEP + 0.2 + i * 0.13
        box(shelter, (x, -1.7, 0.45), (x + 0.1, 0.9, 0.49), SEAT, underside=True)
    for y in (-1.45, -0.4, 0.65):
        box(shelter, (-DEEP + 0.06, y - 0.025, 0.4), (-DEEP + 0.56, y + 0.025, 0.45), STEEL, underside=True)
        box(shelter, (-DEEP + 0.32, y - 0.025, 0), (-DEEP + 0.37, y + 0.025, 0.4), STEEL)


def case(shelter, light):
    """The poster faces both ways along the street."""
    box(shelter, (-DEEP + 0.05, LONG - 0.08, 0.15), (-0.1, LONG + 0.08, 2.2), STEEL, underside=True)
    for side in (-1, 1):
        y = LONG + side * 0.084
        quad = [(-0.17, y, 0.3), (-DEEP + 0.12, y, 0.3), (-DEEP + 0.12, y, 2.08), (-0.17, y, 2.08)]
        light.face(quad if side > 0 else quad[::-1], SCREEN)
        for low, high, color in ((0.42, 1.1, BLUE), (1.2, 1.32, srgb("e0a030")), (1.4, 1.95, srgb("5d8f6a"))):
            y1 = LONG + side * 0.087
            quad = [(-0.27, y1, low), (-DEEP + 0.22, y1, low), (-DEEP + 0.22, y1, high), (-0.27, y1, high)]
            light.face(quad if side > 0 else quad[::-1], color)


def sign(shelter):
    post = shelter.at(0.05, -LONG - 0.35)
    beam(post, (0, 0, -0.1), (0, 0, 2.9), 0.06, STEEL, sides=8)
    box(post, (-0.02, 0.03, 2.3), (0.02, 0.48, 2.85), BLUE, underside=True)
    for side in (-1, 1):
        drawing = post.at(0, 0.255, 2.57, 0 if side > 0 else 180)
        for y0, z0, y1, z1, color in ((-0.15, -0.1, 0.15, 0.12, WHITE), (-0.12, 0.0, -0.01, 0.08, BLUE), (0.01, 0.0, 0.12, 0.08, BLUE), (-0.11, -0.14, -0.05, -0.1, WHITE), (0.05, -0.14, 0.11, -0.1, WHITE)):
            x = 0.023 if color is WHITE else 0.026
            drawing.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], color)
