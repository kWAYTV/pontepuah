"""The ground under a long thin thing, such as a wall."""


def corridor(line, half):
    """A line of game coordinates made as wide as twice `half`, one ring for each stretch."""
    rings = []
    for (x0, z0), (x1, z1) in zip(line, line[1:]):
        length = ((x1 - x0) ** 2 + (z1 - z0) ** 2) ** 0.5
        dx, dz = (z1 - z0) / length * half, -(x1 - x0) / length * half
        corners = ((x0 + dx, z0 + dz), (x1 + dx, z1 + dz), (x1 - dx, z1 - dz), (x0 - dx, z0 - dz))
        rings.append([(round(x, 2), round(z, 2)) for x, z in corners])
    return rings
