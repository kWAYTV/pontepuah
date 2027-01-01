"""House in Pontevedra, by the sculptor Croft: a small granite house without doors or windows."""
from monuments.bronze import MOSS, STONE_PALE
from monuments.spot import Spot
from shapes.model import Model
from shapes.patina import aged

SPOT = Spot(42.439096, -8.633339, 45, 2.4, 2.75)
LENGTH, WIDTH, EAVES, RIDGE = 1.95, 1.3, 1.75, 2.75
COURSE = 0.35


def build():
    stone = Model()
    for x, end in ((LENGTH, 1), (-LENGTH, -1)):
        gable(stone, x, end)
    for side in (1, -1):
        long_wall(stone, side)
        roof(stone, side)
    return {"casina": aged(stone, 0.7, 0.78, MOSS, 0.25, 0.16)}


def tint(course, block):
    shade = (0.93, 1.0, 1.05, 0.97)[(course * 3 + block * 2) % 4]
    return tuple(c * shade for c in STONE_PALE)


def half_width(z):
    return WIDTH if z <= EAVES else WIDTH * (RIDGE - z) / (RIDGE - EAVES)


def gable(stone, x, end):
    levels = [-0.3, *(COURSE * i for i in range(1, 6)), 2.1, 2.45, RIDGE]
    for i, (low, high) in enumerate(zip(levels, levels[1:])):
        joint = -0.35 if i % 2 else 0.3
        for block, (a, b) in enumerate((((-half_width(low), -half_width(high)), (joint, joint)), ((joint, joint), (half_width(low), half_width(high))))):
            top_a, top_b = (min(a[1], half_width(high)), min(b[1], half_width(high)))
            top_a, top_b = max(top_a, -half_width(high)), max(top_b, -half_width(high))
            quad = [(x, a[0], low), (x, b[0], low), (x, top_b, high), (x, top_a, high)]
            quad = [p for k, p in enumerate(quad) if p != quad[k - 1]]
            if len(quad) > 2:
                stone.face(quad if end > 0 else quad[::-1], tint(i, block))


def long_wall(stone, side):
    levels = [-0.3, *(COURSE * i for i in range(1, 6))]
    for i, (low, high) in enumerate(zip(levels, levels[1:])):
        cuts = [-LENGTH, -0.9, 0.35, 1.3, LENGTH] if i % 2 else [-LENGTH, -0.3, 0.8, LENGTH]
        for block, (a, b) in enumerate(zip(cuts, cuts[1:])):
            quad = [(b, side * WIDTH, low), (a, side * WIDTH, low), (a, side * WIDTH, high), (b, side * WIDTH, high)]
            stone.face(quad if side > 0 else quad[::-1], tint(i, block))


def roof(stone, side):
    rows = 3
    for i in range(rows):
        t, u = i / rows, (i + 1) / rows
        y0, y1 = side * WIDTH * (1 - t), side * WIDTH * (1 - u)
        z0, z1 = EAVES + (RIDGE - EAVES) * t, EAVES + (RIDGE - EAVES) * u
        cuts = [-LENGTH, -0.6, 0.6, LENGTH] if i % 2 else [-LENGTH, 0.1, LENGTH]
        for block, (a, b) in enumerate(zip(cuts, cuts[1:])):
            quad = [(b, y0, z0), (a, y0, z0), (a, y1, z1), (b, y1, z1)]
            stone.face(quad if side > 0 else quad[::-1], tint(i + 5, block))
