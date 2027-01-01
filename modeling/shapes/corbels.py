"""The row of carved brackets that carries the eaves of a gothic church."""
from shapes.palette import GRANITE_LIGHT
from shapes.solids import box


def corbel_table(wall, start, end, top, spacing=1.0):
    """A moulding whose upper edge is at `top`, on sloping brackets."""
    box(wall, (start, -0.28, top - 0.22), (end, 0, top), GRANITE_LIGHT, underside=True)
    count = round((end - start) / spacing)
    for i in range(count):
        u = start + (i + 0.5) * (end - start) / count
        left, right = u - 0.15, u + 0.15
        high, low = top - 0.22, top - 0.55
        wall.face([(left, -0.25, high), (left, -0.12, low), (right, -0.12, low), (right, -0.25, high)], GRANITE_LIGHT)
        wall.face([(left, -0.25, high), (left, 0, high), (left, -0.12, low)], GRANITE_LIGHT)
        wall.face([(right, -0.25, high), (right, -0.12, low), (right, 0, high)], GRANITE_LIGHT)
