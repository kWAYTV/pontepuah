"""What stands in cafés by day."""
from math import cos, pi, sin

from venues.furniture import BLACK, STEEL
from shapes.limbs import limb
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, ellipsoid, lathe


def plastic_chair(model, color):
    """Moulded in one piece, with a tall back. Faces -y."""
    box(model, (-0.21, -0.21, 0.42), (0.21, 0.2, 0.46), color, underside=True)
    for x in (-0.19, 0.19):
        beam(model, (x, -0.18, 0.43), (x * 1.1, -0.22, 0), 0.045, color, caps=False)
        beam(model, (x, 0.18, 0.44), (x * 1.1, 0.25, 0), 0.045, color, caps=False)
    back = [(-0.21, 0.17, 0.45), (0.21, 0.17, 0.45), (0.2, 0.26, 0.84), (-0.2, 0.26, 0.84)]
    model.face(back, color)
    model.face([(x, y + 0.025, z) for x, y, z in reversed(back)], color)
    model.face([(-0.2, 0.26, 0.84), (0.2, 0.26, 0.84), (0.2, 0.285, 0.84), (-0.2, 0.285, 0.84)], color)


def square_table(model, color, size=0.34):
    box(model, (-size, -size, 0.72), (size, size, 0.75), color, underside=True)
    for x in (-0.07, 0.07):
        beam(model, (x, 0, 0.72), (x, 0, 0.02), 0.04, BLACK, caps=False)
    box(model, (-0.22, -0.22, 0), (0.22, 0.22, 0.02), BLACK)


def paper_lantern(room, glow, ceiling, z, radius, color):
    beam(room, (0, 0, z + radius), (0, 0, ceiling), 0.01, BLACK, caps=False)
    ellipsoid(glow, (0, 0, z), (radius, radius, radius * 0.82), color, rings=7, sides=12)


def dart_machine(model, glow):
    """An electronic dartboard. Faces -y."""
    body = srgb("7f8ba6")
    box(model, (-0.3, -0.22, 0), (0.3, 0.22, 1.1), body)
    box(model, (-0.33, -0.1, 1.1), (0.33, 0.22, 2.1), srgb("2a2c36"), underside=True)
    face = model.at(0, -0.1, 1.6)
    for i in range(20):
        a, b = 2 * pi * i / 20, 2 * pi * (i + 1) / 20
        face.face([(0, -0.01, 0), (0.25 * cos(a), -0.01, 0.25 * sin(a)), (0.25 * cos(b), -0.01, 0.25 * sin(b))], srgb("1c1c1e") if i % 2 else srgb("e7ddc2"))
        for radius in (0.15, 0.24):
            ring = [(r * cos(t), -0.014, r * sin(t)) for r, t in ((radius, a), (radius + 0.018, a), (radius + 0.018, b), (radius, b))]
            face.face(ring, srgb("c23a32") if i % 2 else srgb("3c8a4c"))
    glow.face([(-0.25, -0.225, 0.86), (0.25, -0.225, 0.86), (0.25, -0.225, 1.02), (-0.25, -0.225, 1.02)], srgb("ffb347"))
    box(model, (-0.12, -0.24, 0.35), (0.12, -0.22, 0.6), BLACK)


def television(model, glow, color):
    """Hangs from the origin and faces -y."""
    box(model, (-0.5, -0.06, -0.3), (0.5, 0, 0.3), BLACK, underside=True)
    glow.face([(-0.46, -0.065, -0.26), (0.46, -0.065, -0.26), (0.46, -0.065, 0.26), (-0.46, -0.065, 0.26)], color)


def pallet_sofa(model, width=1.5):
    """Pallets with cushions of tropical leaves. Faces -y."""
    wood = srgb("4b2c1f")
    for z in (0.02, 0.14):
        box(model, (-width / 2, -0.4, z), (width / 2, 0.35, z + 0.09), wood, underside=True)
    for z in (0.35, 0.55, 0.75):
        box(model, (-width / 2, 0.35, z), (width / 2, 0.39, z + 0.12), wood, underside=True)
    teal, leaves, flower = srgb("0f6f6a"), (srgb("2fa05a"), srgb("1d4f8a"), srgb("54b98a")), srgb("f0a832")
    for i in range(3):
        left = -width / 2 + 0.03 + i * (width - 0.03) / 3
        right = left + (width - 0.03) / 3 - 0.03
        box(model, (left, -0.38, 0.23), (right, 0.3, 0.38), teal)
        box(model, (left, 0.16, 0.38), (right, 0.34, 0.8), teal)
        for k in range(5):
            x, z = left + 0.05 + k * (right - left - 0.1) / 4, 0.44 + 0.07 * (k * 3 % 5)
            lean = 0.1 if k % 2 else -0.1
            model.face([(x - 0.02, 0.155, z), (x + 0.03, 0.155, z), (x + lean + 0.02, 0.155, z + 0.14)], leaves[(i + k) % 3])
            model.face([(x - 0.03, -0.3 + 0.1 * k, 0.383), (x + 0.03, -0.3 + 0.1 * k, 0.383), (x + lean, -0.18 + 0.1 * k, 0.383)], leaves[(i + k + 1) % 3])
        model.face([(left + 0.2, 0.15, 0.6), (left + 0.27, 0.15, 0.62), (left + 0.24, 0.15, 0.7)], flower)


def coffee_machine(model):
    """Two groups, with cups on top. Faces -y."""
    box(model, (-0.38, -0.25, 0.08), (0.38, 0.22, 0.5), STEEL)
    box(model, (-0.38, -0.3, 0.3), (0.38, -0.25, 0.5), srgb("a33029"))
    for x in (-0.18, 0.18):
        beam(model, (x, -0.33, 0.27), (x, -0.5, 0.25), 0.04, BLACK)
    for i in range(8):
        lathe(model.at(-0.3 + (i % 4) * 0.2, -0.1 + (i // 4) * 0.18, 0.5), [(0.03, 0), (0.045, 0.07), (0, 0.07)], 8, WHITE)


def white_terrier(model):
    """Stands facing +x."""
    fur, dark = srgb("ece5d6"), srgb("2a2422")
    ellipsoid(model, (0, 0, 0.27), (0.2, 0.1, 0.1), fur, rings=6, sides=10)
    ellipsoid(model, (0.22, 0, 0.4), (0.1, 0.095, 0.095), fur, rings=6, sides=10)
    ellipsoid(model, (0.31, 0, 0.37), (0.05, 0.045, 0.04), fur, rings=5, sides=8)
    ellipsoid(model, (0.355, 0, 0.385), (0.014, 0.018, 0.014), dark, rings=4, sides=6)
    for y in (-0.045, 0.045):
        ellipsoid(model, (0.3, y, 0.43), (0.01, 0.012, 0.012), dark, rings=4, sides=6)
        lathe(model.at(0.2, y * 1.3, 0.46), [(0.035, 0), (0, 0.08)], 6, fur)
        for x in (-0.13, 0.13):
            limb(model, [((x, y * 1.2, 0.24), 0.04, 0.04), ((x + 0.01, y * 1.2, 0), 0.032, 0.032)], fur, sides=6)
    beam(model, (-0.18, 0, 0.32), (-0.24, 0, 0.45), 0.04, fur, sides=6)
