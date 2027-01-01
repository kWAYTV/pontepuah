"""The playground of the Praza de Barcelos as it reopened in June 2025: new pine fence, green lawn of artificial grass and the repaired games."""
from math import hypot

from landmarks.play_equipment import (
    RED, YELLOW, balance_trail, mushroom, nest_swing, pad, picket_fence, pirate_ship, play_ring, slide_tower, spring_toy, stump, swing,
)
from shapes.model import Model
from shapes.palette import srgb
from shapes.walls import along
from sites.corridor import corridor
from sites.ground import Ground
from sites.site import Site

SITE = Site(x=297, z=-36)
GROUND = Ground("parque-barcelos", SITE)

# Two lines, with a gate between them on the south side and another one on the east.
FENCES = [
    [(297.3, -23.75), (305, -26), (317.2, -28), (318.1, -31.6)],
    [(318.6, -33.6), (319.2, -36), (321.5, -41), (286.5, -53.7), (273.3, -18.9), (277.5, -18), (283.3, -19.5), (293, -22.5), (295.4, -23.2)],
]
PANEL = 2.2

SHIP, RING, TOWER, TRAIL = (308.6, -36.9), (292.6, -37), (286, -27.6), (300.3, -30)
SWINGS = [((297.2, -49), 3.6, 2, 70), ((309.8, -43.6), 3.2, 2, 70)]
NEST = (303.2, -46.6)
SPRINGS = [((291.8, -45.8), RED), ((313.5, -33), YELLOW), ((281, -36), srgb("3d7fb0")), ((283.5, -41), RED)]
MUSHROOMS = [(300.9, -41.2, 0.5), (301.8, -40.5, 0.42), (302.3, -41.5, 0.58), (301.2, -39.7, 0.46), (302.6, -39.6, 0.4)]
STUMPS = [(296.5, -41.6), (297.6, -42.2), (298.4, -41.1), (303.9, -34.8), (305, -34.1), (290, -30.6), (291.2, -30)]


def around(point, half):
    x, z = point
    return [(x - half, z - half), (x + half, z - half), (x + half, z + half), (x - half, z + half)]


SITE.collision = [
    *[ring for line in FENCES for ring in corridor(line, 0.1)],
    [(306.4, -38.8), (309.2, -39.6), (312.3, -37.4), (312.7, -35.6), (309.4, -35), (306.2, -36)],
    around(TOWER, 0.8),
    around(RING, 0.9),
    *[around((x, z), 0.2) for x, z, _ in MUSHROOMS],
]


def build():
    model = Model()
    for line in FENCES:
        for a, b in zip(line, line[1:]):
            fence(model, a, b)
    # The ship lies from west to east with its prow towards the fountain.
    pad(GROUND.stand(model, *SHIP), 3.2)
    pirate_ship(GROUND.stand(model, *SHIP, 20).at(0, 0.3))
    play_ring(GROUND.stand(model, *RING))
    slide_tower(GROUND.stand(model, *TOWER, 100))
    balance_trail(GROUND.stand(model, *TRAIL, 105))
    for middle, width, seats, heading in SWINGS:
        swing(GROUND.stand(model, *middle, heading), width, seats)
    nest_swing(GROUND.stand(model, *NEST, 70))
    for i, (point, color) in enumerate(SPRINGS):
        spring_toy(GROUND.stand(model, *point, 60 * i), color)
    for x, z, height in MUSHROOMS:
        mushroom(GROUND.stand(model, x, z), height)
    for point in STUMPS:
        stump(GROUND.stand(model, *point))
    return {"parque-barcelos": model}


def fence(model, a, b):
    """Short straight pieces, each at the height of its own ground."""
    count = max(1, round(hypot(b[0] - a[0], b[1] - a[1]) / PANEL))
    points = [(a[0] + (b[0] - a[0]) * i / count, a[1] + (b[1] - a[1]) * i / count) for i in range(count + 1)]
    for start, end in zip(points, points[1:]):
        foot = min(GROUND.at(*start), GROUND.at(*end))
        # The good side of the boards looks out.
        picket_fence(*along(model, SITE.local(*end), SITE.local(*start), foot))
