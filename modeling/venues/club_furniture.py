"""What stands and hangs in places where people dance. Everything faces -y."""
from math import cos, pi, sin

from venues.furniture import BLACK, STEEL
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, lathe

DECK = srgb("2b2c31")
CONE = srgb("3c3d42")


def high_stool(model, seat=BLACK):
    """Four thin legs, a footrest and a low back."""
    box(model, (-0.19, -0.19, 0.74), (0.19, 0.19, 0.79), seat, underside=True)
    for x in (-0.16, 0.16):
        for y in (-0.16, 0.16):
            beam(model, (x, y, 0.74), (x * 1.3, y * 1.3, 0), 0.028, BLACK, caps=False)
    for a, b in (((-0.19, -0.19), (0.19, -0.19)), ((-0.19, 0.19), (0.19, 0.19))):
        beam(model, (*a, 0.28), (*b, 0.28), 0.022, BLACK, caps=False)
    box(model, (-0.19, 0.15, 0.79), (0.19, 0.19, 0.98), seat)


def bench_sofa(model, length, color, back=0.95, depth=0.75):
    """A long upholstered bench against a wall, from x = 0. Its back is in three rolls."""
    box(model, (0, -depth, 0.06), (length, 0, 0.42), color)
    step = (back - 0.42) / 3
    for i in range(3):
        box(model, (0, -0.2 + i * 0.02, 0.43 + i * step), (length, 0, 0.41 + (i + 1) * step), color)
    count = max(1, round(length / 0.9))
    for i in range(1, count):
        x = length * i / count
        box(model, (x - 0.006, -depth - 0.004, 0.08), (x + 0.006, -0.19, 0.425), tuple(c * 0.4 for c in color))


def glowing_cube(glow, color, size=0.26, height=0.42):
    """A low table of white plastic, brighter halfway up because the lamp is inside."""
    bright = tuple(min(1, 0.45 + 0.6 * c) for c in color)
    for low, high, shade in ((0.02, height / 2, [color, color, bright, bright]), (height / 2, height, [bright, bright, color, color])):
        for turn in range(4):
            glow.at(0, 0, 0, turn * 90).face([(-size, -size, low), (size, -size, low), (size, -size, high), (-size, -size, high)], shade)
    glow.face([(-size, -size, height), (size, -size, height), (size, size, height), (-size, size, height)], bright)


def mirror_ball(room, ceiling, z, radius=0.24, tints=()):
    """Every mirror shows another of the lights around."""
    beam(room, (0, 0, z + radius), (0, 0, ceiling), 0.02, BLACK, caps=False)
    rings, sides = 9, 18
    tones = [srgb("f4f6ff"), srgb("8f98a8"), srgb("3b4150"), srgb("c3cbd8"), *tints]
    point = lambda row, k: (
        radius * sin(pi * row / rings) * cos(2 * pi * k / sides),
        radius * sin(pi * row / rings) * sin(2 * pi * k / sides),
        z - radius * cos(pi * row / rings),
    )
    for row in range(rings):
        for k in range(sides):
            corners = [point(row, k), point(row, k + 1), point(row + 1, k + 1), point(row + 1, k)]
            if row == 0:
                corners.pop(1)
            elif row == rings - 1:
                corners.pop(2)
            room.face(corners, tones[(row * 7 + k * 5 + row * k) % len(tones)])


def spotlight(room, glow, color, turn=0):
    """Hangs from the origin and shines down and forward."""
    at, lit = room.at(0, 0, 0, turn), glow.at(0, 0, 0, turn)
    beam(at, (0, 0, 0), (0, 0, -0.14), 0.03, BLACK, caps=False)
    beam(at, (0, 0.1, -0.12), (0, -0.12, -0.26), 0.15, BLACK, sides=8)
    beam(lit, (0, -0.12, -0.26), (0, -0.125, -0.265), 0.12, color, sides=8)


def loudspeaker(model, width=0.42, height=0.7, depth=0.38):
    box(model, (-width / 2, -depth / 2, 0), (width / 2, depth / 2, height), BLACK, underside=True)
    for z, radius in ((height * 0.34, width * 0.38), (height * 0.78, width * 0.17)):
        ring = [(radius * cos(2 * pi * i / 12), -depth / 2 - 0.005, z + radius * sin(2 * pi * i / 12)) for i in range(12)]
        model.face(ring, CONE)
        model.face([(x * 0.35, y - 0.005, z + (h - z) * 0.35) for x, y, h in ring], BLACK)


def decks(model, glow):
    """Two turntables and a mixer, to be put on a table. The DJ stands behind, at +y."""
    for side in (-1, 1):
        x = side * 0.42
        box(model, (x - 0.22, -0.18, 0), (x + 0.22, 0.18, 0.09), DECK)
        plate = model.at(x - 0.03, 0, 0.09)
        lathe(plate, [(0.155, 0), (0.155, 0.02), (0, 0.02)], 18, srgb("111114"))
        lathe(plate, [(0.05, 0.021), (0, 0.022)], 10, srgb("d98a2b"))
        beam(model, (x + 0.16, 0.12, 0.13), (x + 0.07, -0.09, 0.12), 0.014, STEEL, caps=False)
    box(model, (-0.14, -0.18, 0), (0.14, 0.18, 0.1), BLACK)
    for i in range(4):
        for k in range(4):
            x, y = -0.1 + i * 0.066, 0.13 - k * 0.07
            lathe(model.at(x, y, 0.1), [(0.013, 0), (0.01, 0.02), (0, 0.02)], 6, STEEL)
    for i, color in enumerate(("35d06a", "35d06a", "f0c93a", "e0402f")):
        glow.face([(0.115, -0.15 + i * 0.04, 0.102), (0.13, -0.15 + i * 0.04, 0.102), (0.13, -0.12 + i * 0.04, 0.102), (0.115, -0.12 + i * 0.04, 0.102)], srgb(color))


def table_lamp(model, glow, color):
    """A shade lit from inside on a turned foot."""
    lathe(model, [(0.08, 0), (0.03, 0.04), (0.045, 0.14), (0.015, 0.22), (0.015, 0.26)], 10, srgb("2c2320"))
    lathe(glow, [(0.16, 0.22), (0.1, 0.46)], 14, color)
    glow.face([(0.1 * cos(2 * pi * i / 14), 0.1 * sin(2 * pi * i / 14), 0.46) for i in range(14)], tuple(min(1, c * 1.5 + 0.2) for c in color))


def records(model, start, end, y, z, seed):
    """Record sleeves leaning on a shelf, some with their cover to the front."""
    colors = [srgb(code) for code in ("c8402f", "e8e1cf", "1d1d22", "d9a33a", "3f6f8f", "7d3f6c", "4f7f4c", "efefef")]
    x, i = start, seed
    while x < end - 0.05:
        color = colors[(i * 5 + seed) % len(colors)]
        if i % 6 == 0 and x < end - 0.34:
            box(model, (x, y - 0.03, z), (x + 0.3, y, z + 0.3), color)
            disc = [(x + 0.15 + 0.09 * cos(2 * pi * k / 10), y - 0.032, z + 0.15 + 0.09 * sin(2 * pi * k / 10)) for k in range(10)]
            model.face(disc, colors[(i * 3 + seed + 1) % len(colors)])
            x += 0.33
        else:
            box(model, (x, y - 0.02, z), (x + 0.018, y + 0.14, z + 0.29 + 0.01 * (i % 3)), color)
            x += 0.026
        i += 1


def photos(wall, left, right, low, high, reach, seed):
    """A wall covered with snapshots and stickers."""
    tones = [srgb(code) for code in ("2a2a2e", "6a5a50", "b9a58f", "8f2f2a", "3a4a5c", "d8d2c6", "4c4038", "191a1d")]
    row, z = 0, low
    while z < high - 0.14:
        x, k = left + 0.05 * (row % 2), 0
        while x < right - 0.1:
            mix = (row * 31 + k * 17 + seed * 7) % 23
            wide, tall = (0.2, 0.14) if mix % 3 else (0.12, 0.15)
            if x + wide > right:
                break
            if mix % 7:
                wall.face([(x, -reach, z), (x + wide, -reach, z), (x + wide, -reach, z + tall), (x, -reach, z + tall)], WHITE if mix % 2 else srgb("cfc9bd"))
                inner = [(x + 0.012, z + 0.02), (x + wide - 0.012, z + 0.02), (x + wide - 0.012, z + tall - 0.012), (x + 0.012, z + tall - 0.012)]
                wall.face([(a, -reach - 0.003, b) for a, b in inner], tones[mix % len(tones)])
                middle = x + wide * (0.35 + 0.02 * (mix % 9))
                wall.face([(middle + 0.024 * cos(a * pi / 3), -reach - 0.006, z + tall * 0.58 + 0.024 * sin(a * pi / 3)) for a in range(6)], tones[(mix + 2) % len(tones)])
            x += wide + 0.02
            k += 1
        z += 0.18
        row += 1
