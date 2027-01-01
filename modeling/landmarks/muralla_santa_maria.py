"""The ruined stretch of the town wall on the slope below Santa María, along Rúa Arcebispo Malvar."""
from math import sin

from shapes.model import Model
from shapes.outlines import anticlockwise
from shapes.palette import srgb
from shapes.rubble import STONES, rubble_wall
from shapes.solids import ellipsoid, prism
from shapes.walls import along
from sites.corridor import corridor
from sites.ground import Ground
from sites.site import Site

# Each stretch runs from north-east to south-west, as seen from the street, along its outer face.
EAST = [(-247.2, -396.2), (-253.4, -391.2), (-259.6, -386.2), (-265.8, -381.2), (-271.4, -376.7)]
WEST = [(-273.2, -372.4), (-278.4, -367.8), (-284, -362.8)]
GAP = [(-271.4, -376.7), (-273.2, -372.4)]
THICKNESS = 1.9

SITE = Site(x=-266, z=-379, references=[], collision=[*corridor(EAST, 1.1), *corridor(WEST, 1.1), *corridor(GAP, 0.4)])
GROUND = Ground("muralla-santa-maria", SITE)

# Metres left standing above the path at every few steps, from one end to the other.
EAST_HEIGHTS = (0.7, 1.6, 2.3, 2.9, 2.5, 3.2, 2.7, 2.2, 2.6, 3, 2.4, 1.7, 2.1, 1.3, 0.8)
WEST_HEIGHTS = (1.1, 1.9, 2.4, 2, 1.5, 1.7, 1.2, 0.6)
CONCRETE = srgb("9b8f7c")


def build():
    model = Model()
    stretch(model, EAST, EAST_HEIGHTS, 5)
    stretch(model, WEST, WEST_HEIGHTS, 11)
    footing = [SITE.local(x, z) for x, z in corridor(GAP, 0.4)[0]]
    prism(model, anticlockwise(footing), -3, 0.9, CONCRETE)
    return {"muralla-santa-maria": model}


def stretch(model, line, heights, seed):
    lengths = [((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for a, b in zip(line, line[1:])]
    whole, done = sum(lengths), 0
    for i, (start, end) in enumerate(zip(line, line[1:])):
        wall, length = along(model, SITE.local(*start), SITE.local(*end))
        low = [GROUND.at(*start), GROUND.at(*end)]

        def top(u, before=done, size=length, foot=low):
            place = (before + u) / whole * (len(heights) - 1)
            k = min(int(place), len(heights) - 2)
            standing = heights[k] + (heights[k + 1] - heights[k]) * (place - k)
            return foot[0] + (foot[1] - foot[0]) * u / size + standing + 0.22 * sin((before + u) * 5.1) * sin((before + u) * 1.7)

        rubble_wall(wall.at(0, -THICKNESS / 2), length, THICKNESS, min(low) - 0.8, top, seed=seed + i, course=0.46, block=0.85)
        for k in range(3):
            u = length * (k + 0.5) / 3
            size = 0.22 + 0.09 * ((k * 5 + i * 3) % 4)
            ground = low[0] + (low[1] - low[0]) * u / length
            ellipsoid(wall, (u, -1.35 - 0.2 * (k % 2), ground + size * 0.3), (size * 1.3, size, size * 0.8), STONES[(k + i) % 6], rings=3, sides=5)
        done += length
