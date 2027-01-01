"""Walls hung with slabs of slate, every slab of its own shade, over dark joints."""
from shapes.palette import srgb

SLATE = [srgb(code) for code in ("6c7b72", "74837a", "66756d", "7b8980", "707e75")]
JOINT = srgb("39443f")
GAP = 0.035


def slate_wall(wall, start, end, bottom, top, size, chance, holes=(), far_top=None):
    """Slabs of about `size` between two lines; the upper one may slope to `far_top`. Slabs inside `holes` (u0, v0, u1, v1) are left out."""
    far_top = top if far_top is None else far_top
    wall.face([(start, 0, bottom), (end, 0, bottom), (end, 0, far_top), (start, 0, top)], JOINT)
    columns, rows = max(1, round((end - start) / size[0])), max(1, round((max(top, far_top) - bottom) / size[1]))

    def height(u, row):
        return bottom + (top + (far_top - top) * (u - start) / (end - start) - bottom) * row / rows

    for column in range(columns):
        a, b = start + (end - start) * column / columns + GAP / 2, start + (end - start) * (column + 1) / columns - GAP / 2
        for row in range(rows):
            low, high = height(a, row), height(a, row + 1)
            if any(u0 < (a + b) / 2 < u1 and v0 < (low + high) / 2 < v1 for u0, v0, u1, v1 in holes):
                continue
            wall.face([(a, -0.025, low + GAP / 2), (b, -0.025, height(b, row) + GAP / 2), (b, -0.025, height(b, row + 1) - GAP / 2), (a, -0.025, high - GAP / 2)], chance.choice(SLATE))
