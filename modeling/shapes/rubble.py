"""Old walls of rough stones: an uneven top and faces of irregular blocks in several tones."""
from random import Random

from shapes.palette import srgb

STONES = tuple(srgb(code) for code in ("8f8472", "a09482", "7d7464", "95897a", "6f6759", "a89c88"))
MOSS = tuple(srgb(code) for code in ("6f7446", "7c7a55", "878068"))


def rubble_wall(wall, length, thickness, bottom, top, seed=1, course=0.42, block=0.8, mossy=True, back=True):
    """Runs from u = 0 to `length`, from its outer face back to `thickness`. `top` gives the height at every u."""
    chance = Random(seed)
    highest = max(top(length * i / 40) for i in range(41))
    rows = max(1, round((highest - bottom) / course))
    step = (highest - bottom) / rows
    for row in range(rows):
        low = bottom + row * step
        for left, right in _stones(chance, length, block):
            highs = [max(low, min(low + step, top(u))) for u in (left, right)]
            if max(highs) - low < 0.02:
                continue
            bulge, color = chance.uniform(-0.06, 0.04), chance.choice(STONES)
            wall.face([(left, bulge, low), (right, bulge, low), (right, bulge, highs[1]), (left, bulge, highs[0])], color)
            if back:
                wall.face([(right, thickness - bulge, low), (left, thickness - bulge, low), (left, thickness - bulge, highs[0]), (right, thickness - bulge, highs[1])], color)
    for left, right in _stones(chance, length, block):
        core = [(left, 0.06, bottom), (right, 0.06, bottom), (right, 0.06, top(right)), (left, 0.06, top(left))]
        wall.face(core, STONES[4])
        if back:
            wall.face([(u, thickness - 0.06, v) for u, _, v in reversed(core)], STONES[4])
        cap, ridge = chance.choice(MOSS if mossy else STONES), chance.uniform(0.02, 0.16)
        middle = [(left, thickness / 2, top(left) + ridge), (right, thickness / 2, top(right) + ridge)]
        wall.face([(left, -0.06, top(left)), (right, -0.06, top(right)), middle[1], middle[0]], cap)
        wall.face([middle[0], middle[1], (right, thickness + 0.06, top(right)), (left, thickness + 0.06, top(left))], cap)
    for u, turn in ((0, 1), (length, -1)):
        side = [(u, thickness, bottom), (u, 0, bottom), (u, 0, top(u)), (u, thickness / 2, top(u) + 0.2), (u, thickness, top(u))]
        wall.face(side[::turn], STONES[2])


def _stones(chance, length, block):
    """Splits a course into stones of different widths."""
    stops = [0]
    while stops[-1] < length - block:
        stops.append(stops[-1] + block * chance.uniform(0.6, 1.4))
    stops = [min(u, length) for u in stops]
    if stops[-1] < length:
        stops.append(length)
    return list(zip(stops, stops[1:]))
