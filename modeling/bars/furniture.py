"""What stands inside the bars."""
from math import cos, pi, sin
from random import Random

from shapes.limbs import pipe, torus
from shapes.palette import srgb
from shapes.solids import beam, box, ellipsoid, lathe

BLACK = srgb("17171a")
STEEL = srgb("b9bdc0")
DARK_WOOD = srgb("4a3022")
LEATHER = srgb("e9e6e0")
BOTTLES = [srgb(code) for code in ("9fd3c0", "d9a441", "6f3f22", "cfe3ea", "2f6b45", "b43b3b", "e8dcc0", "4a6fa8")]
SEAT = 0.78


def bar_stool(model):
    """Bentwood, with a round seat and a ring for the feet."""
    lathe(model, [(0.19, SEAT - 0.04), (0.2, SEAT), (0, SEAT)], 12, STEEL)
    for i in range(4):
        a = pi / 4 + i * pi / 2
        beam(model, (0.13 * cos(a), 0.13 * sin(a), SEAT - 0.03), (0.21 * cos(a), 0.21 * sin(a), 0), 0.035, BLACK, caps=False)
    torus(model, (0, 0, 0.27), 0.19, 0.012, BLACK, sides=12, tube=4)


def bentwood_chair(model, color=DARK_WOOD):
    """Faces -y."""
    lathe(model, [(0.2, 0.43), (0.2, 0.46), (0, 0.46)], 12, color)
    for x, y in ((-0.15, -0.14), (0.15, -0.14), (-0.15, 0.15), (0.15, 0.15)):
        beam(model, (x, y, 0.44), (x * 1.25, y * 1.25, 0), 0.034, color, caps=False)
    back = [(-0.17, 0.16, 0.44), (-0.18, 0.22, 0.78), (-0.1, 0.24, 0.92), (0.1, 0.24, 0.92), (0.18, 0.22, 0.78), (0.17, 0.16, 0.44)]
    pipe(model, back, 0.016, color, sides=5)
    pipe(model, [(-0.06, 0.19, 0.46), (-0.07, 0.235, 0.9)], 0.011, color, sides=4)
    pipe(model, [(0.06, 0.19, 0.46), (0.07, 0.235, 0.9)], 0.011, color, sides=4)


def round_table(model, height=0.75, radius=0.38):
    lathe(model, [(0.24, 0), (0.22, 0.03), (0.035, 0.06), (0.035, height - 0.04), (radius, height - 0.035), (radius, height), (0, height)], 14, DARK_WOOD)


def bottles(model, start, end, y, z, seed):
    """A row of bottles on a shelf along x."""
    chance = Random(seed)
    x = start
    while x < end:
        size = chance.uniform(0.85, 1.15)
        color = chance.choice(BOTTLES)
        profile = [(0.036, 0), (0.038, 0.17 * size), (0.014, 0.23 * size), (0.014, 0.3 * size), (0, 0.3 * size)]
        lathe(model.at(x, y, z), profile, 6, color)
        x += chance.uniform(0.095, 0.17)


def chesterfield(model, width, depth=0.88):
    """A buttoned sofa with rolled arms as high as its back, facing -y. An armchair is a narrow one."""
    half = width / 2
    box(model, (-half + 0.1, -depth / 2 + 0.05, 0.1), (half - 0.1, depth / 2, 0.42), LEATHER)
    cushions = max(1, round((width - 0.5) / 0.6))
    for i in range(cushions):
        left = -half + 0.22 + (width - 0.44) * i / cushions
        box(model, (left + 0.01, -depth / 2 + 0.02, 0.42), (left + (width - 0.44) / cushions - 0.01, depth / 2 - 0.2, 0.52), LEATHER)
    box(model, (-half + 0.1, depth / 2 - 0.2, 0.42), (half - 0.1, depth / 2, 0.74), LEATHER)
    pipe(model, [(-half + 0.1, depth / 2 - 0.08, 0.76), (half - 0.1, depth / 2 - 0.08, 0.76)], 0.1, LEATHER, sides=8)
    for side in (-1, 1):
        x = side * (half - 0.12)
        box(model, (x - 0.09, -depth / 2 + 0.06, 0.1), (x + 0.09, depth / 2, 0.68), LEATHER)
        pipe(model, [(x, -depth / 2 + 0.03, 0.72), (x, depth / 2 - 0.06, 0.74)], 0.105, LEATHER, sides=8)
    for i in range(max(2, round(width / 0.22))):
        x = -half + 0.3 + (width - 0.6) * i / max(1, round(width / 0.22) - 1)
        box(model, (x - 0.012, depth / 2 - 0.215, 0.6), (x + 0.012, depth / 2 - 0.19, 0.624), srgb("8f8b84"))


def footstool(model):
    box(model, (-0.24, -0.24, 0.05), (0.24, 0.24, 0.42), LEATHER)


def low_table(model):
    box(model, (-0.45, -0.28, 0.36), (0.45, 0.28, 0.42), LEATHER, underside=True)
    for x in (-0.4, 0.4):
        for y in (-0.23, 0.23):
            beam(model, (x, y, 0), (x, y, 0.37), 0.05, STEEL, caps=False)


def table_football(model):
    """The long side runs along x."""
    green, red, white = srgb("2f8a4a"), srgb("c02a2a"), srgb("e8e8e8")
    box(model, (-0.75, -0.42, 0.62), (0.75, -0.36, 0.94), BLACK)
    box(model, (-0.75, 0.36, 0.62), (0.75, 0.42, 0.94), BLACK)
    box(model, (-0.75, -0.42, 0.62), (-0.69, 0.42, 0.94), BLACK)
    box(model, (0.69, -0.42, 0.62), (0.75, 0.42, 0.94), BLACK)
    model.face([(-0.69, -0.36, 0.8), (0.69, -0.36, 0.8), (0.69, 0.36, 0.8), (-0.69, 0.36, 0.8)], green)
    for x in (-0.66, 0.66):
        for y in (-0.33, 0.33):
            beam(model, (x, y, 0), (x, y, 0.64), 0.09, BLACK, caps=False)
    for i in range(8):
        x = -0.6 + i * 1.2 / 7
        team = red if i in (0, 1, 3, 5) else white
        towards = -1 if team == red else 1
        beam(model, (x, -0.62, 0.9), (x, 0.62, 0.9), 0.018, STEEL, caps=False)
        beam(model, (x, towards * 0.62, 0.9), (x, towards * 0.74, 0.9), 0.04, BLACK)
        men = (1, 2, 5, 3, 3, 5, 2, 1)[i]
        for k in range(men):
            y = 0 if men == 1 else -0.26 + 0.52 * k / (men - 1)
            box(model, (x - 0.014, y - 0.02, 0.81), (x + 0.014, y + 0.02, 0.95), team)


def slot_machine(model, glow):
    """Faces -y. Its screen and buttons shine."""
    box(model, (-0.32, -0.25, 0), (0.32, 0.25, 1.75), BLACK)
    screens = ((0.85, 1.25, srgb("ffd23a")), (1.3, 1.65, srgb("ff3d6e")))
    for low, high, color in screens:
        glow.face([(-0.26, -0.255, low), (0.26, -0.255, low), (0.26, -0.255, high), (-0.26, -0.255, high)], color)
    for i in range(3):
        x = -0.17 + i * 0.17
        glow.face([(x - 0.06, -0.26, 0.92), (x + 0.06, -0.26, 0.92), (x + 0.06, -0.26, 1.16), (x - 0.06, -0.26, 1.16)], srgb("fff6df"))
        glow.face([(x - 0.03, -0.26, 1.0), (x + 0.03, -0.26, 1.0), (x + 0.03, -0.26, 1.1), (x - 0.03, -0.26, 1.1)], srgb(("d42a2a", "2a7ad4", "2aa84a")[i]))
    box(model, (-0.32, -0.36, 0.72), (0.32, -0.25, 0.8), STEEL)


def pendant_lamp(model, glow, ceiling, bottom):
    """A ribbed black shade. The model stands on the floor below it."""
    beam(model, (0, 0, bottom + 0.42), (0, 0, ceiling), 0.012, BLACK, caps=False)
    profile = []
    for i in range(7):
        z, r = bottom + 0.06 * i, 0.17 - 0.0035 * i * i
        profile += [(r, z), (r - 0.014, z + 0.03)]
    lathe(model, [*profile, (0.03, bottom + 0.42), (0, bottom + 0.44)], 12, BLACK)
    glow.face([(0.15 * cos(-a * pi / 5), 0.15 * sin(-a * pi / 5), bottom + 0.01) for a in range(10)], srgb("fff3d8"))


def owl(model, color):
    """An owl with its wings half open, on whatever it stands on."""
    ellipsoid(model, (0, 0, 0.2), (0.085, 0.08, 0.17), color, 6, 8)
    ellipsoid(model, (0, -0.01, 0.4), (0.085, 0.08, 0.085), color, 6, 8)
    for s in (-1, 1):
        beam(model, (s * 0.05, 0, 0.46), (s * 0.075, 0, 0.53), 0.04, color, sides=4, end_thickness=0.004)
        ellipsoid(model, (s * 0.035, -0.08, 0.42), (0.022, 0.012, 0.022), srgb("f0c040"), 4, 6)
        tips = [(0.2, 0.66), (0.33, 0.62), (0.42, 0.52), (0.44, 0.4), (0.38, 0.29), (0.27, 0.2)]
        for (ax, az), (bx, bz) in zip(tips, tips[1:]):
            notch = ((ax + bx) / 2 * 0.86, (az + bz) / 2 * 0.95)
            for (px, pz), (qx, qz) in (((ax, az), notch), (notch, (bx, bz))):
                feather = [(s * 0.05, -0.02, 0.34), (s * px, 0.03, pz), (s * qx, 0.03, qz)]
                model.face(feather, color)
                model.face([(x, y + 0.004, z) for x, y, z in reversed(feather)], color)
    beam(model, (0, -0.075, 0.4), (0, -0.11, 0.37), 0.025, srgb("d9a441"), sides=4, end_thickness=0.004)


def owl_goblet(model):
    """El Búho's cup: a steel owl's face on a thin stem."""
    lathe(model, [(0.06, 0), (0.055, 0.008), (0.008, 0.012), (0.008, 0.15), (0.03, 0.19), (0.062, 0.25), (0.066, 0.29), (0.05, 0.33), (0, 0.32)], 12, STEEL)
    for s in (-1, 1):
        beam(model, (s * 0.04, 0, 0.32), (s * 0.075, 0, 0.375), 0.03, STEEL, sides=4, end_thickness=0.003)
        ellipsoid(model, (s * 0.028, -0.052, 0.27), (0.02, 0.014, 0.013), srgb("2a6fd0"), 4, 6)
