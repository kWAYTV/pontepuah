"""Low edges that follow the lie of the land, such as the kerb around a lawn."""
from math import ceil, hypot

LONGEST = 1.5
SUNK = 0.3


def kerb(model, ground, line, height, width, color, closed=True):
    """A stone edge on both sides of a line of game coordinates."""
    site = ground.site
    for (ax, az), (bx, bz) in zip(line, [*line[1:], line[0]] if closed else line[1:]):
        length = hypot(bx - ax, bz - az)
        side = (-(bz - az) / length * width / 2, (bx - ax) / length * width / 2)
        count = ceil(length / LONGEST)
        points = [(ax + (bx - ax) * i / count, az + (bz - az) * i / count) for i in range(count + 1)]

        def corner(point, towards, lift):
            x, z = point[0] + side[0] * towards, point[1] + side[1] * towards
            return (*site.local(x, z), ground.at(*point) + lift)

        for a, b in zip(points, points[1:]):
            for towards in (1, -1):
                face = [corner(a, towards, -SUNK), corner(b, towards, -SUNK), corner(b, towards, height), corner(a, towards, height)]
                model.face(face if towards > 0 else face[::-1], color)
            model.face([corner(a, 1, height), corner(b, 1, height), corner(b, -1, height), corner(a, -1, height)], color)
