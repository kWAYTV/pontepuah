"""A stone balustrade that is only seen from the front: every baluster is a flat pear shape."""
from shapes.palette import GRANITE_LIGHT
from shapes.solids import box
from shapes.walls import panel


def flat_balustrade(wall, start, end, y, z, height=1.0, spacing=0.4, color=GRANITE_LIGHT):
    front = wall.at(0, y)
    box(front, (start, -0.12, z), (end, 0.12, z + 0.12), color)
    box(front, (start, -0.14, z + height - 0.16), (end, 0.14, z + height), color, underside=True)
    low, high = z + 0.12, z + height - 0.16
    waist, neck = low + (high - low) * 0.4, low + (high - low) * 0.75
    count = max(1, round((end - start) / spacing))
    for i in range(count):
        u = start + (i + 0.5) * (end - start) / count
        panel(front, [(u - 0.07, low), (u + 0.07, low), (u + 0.13, waist), (u + 0.05, neck), (u + 0.1, high), (u - 0.1, high), (u - 0.05, neck), (u - 0.13, waist)], color, 0)
