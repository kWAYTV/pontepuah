"""A granite bench of the Alameda whose back carries scenes painted on tiles, as Carlos Sobrino's do. Faces +x."""
from monuments.bronze import MOSS, STONE, STONE_PALE
from shapes.model import Model
from shapes.palette import WHITE, srgb
from shapes.patina import aged
from shapes.solids import box

BLUE, SKY, HILL, FIELD, WALL, ROOF, CLOTH = (srgb(code) for code in ("2a4f8f", "a9cbe0", "6b93a8", "7f9b55", "e8dcc0", "b0603f", "7d2f38"))
SCENES = [
    [(-0.5, 0, 0.5, 0.2, FIELD), (-0.5, 0.2, 0.5, 0.33, HILL), (-0.06, 0.05, 0.06, 0.12, STONE), (-0.02, 0.12, 0.02, 0.5, STONE), (-0.09, 0.4, 0.09, 0.44, STONE)],
    [(-0.5, 0, 0.5, 0.15, FIELD), (-0.35, 0.1, 0.2, 0.36, WALL), (-0.4, 0.36, 0.25, 0.45, ROOF), (-0.12, 0.1, 0.0, 0.28, BLUE), (0.32, 0.08, 0.42, 0.33, CLOTH)],
    [(-0.5, 0, 0.5, 0.24, BLUE), (-0.5, 0.24, 0.5, 0.34, HILL), (-0.2, 0.14, 0.2, 0.2, CLOTH), (-0.02, 0.2, 0.02, 0.48, ROOF), (0.03, 0.24, 0.2, 0.44, WHITE)],
]


def build():
    stone, tiles = Model(), Model()
    box(stone, (-0.25, -2.3, -0.2), (0.0, 2.3, 1.25), STONE)
    box(stone, (-0.3, -2.36, 1.25), (0.05, 2.36, 1.35), STONE_PALE, underside=True)
    box(stone, (0.0, -2.3, 0.36), (0.45, 2.3, 0.46), STONE_PALE, underside=True)
    for y in (-2.0, -0.7, 0.7, 2.0):
        box(stone, (0.0, y - 0.1, -0.2), (0.38, y + 0.1, 0.36), STONE)
    for i, scene in enumerate(SCENES):
        panel(tiles.at(0, (i - 1) * 1.45, 0.58), scene)
    bench = Model()
    bench.faces += aged(stone, 0.4, 0.72, MOSS, 0.3, 0.15).faces + tiles.faces
    return {"tile-bench": bench}


def panel(tiles, scene):
    def patch(y0, z0, y1, z1, x, color):
        tiles.face([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], color)

    box(tiles, (0.0, -0.62, 0.0), (0.012, 0.62, 0.62), BLUE, underside=True)
    patch(-0.58, 0.03, 0.58, 0.59, 0.015, WHITE)
    patch(-0.5, 0.06, 0.5, 0.56, 0.018, SKY)
    for i, (y0, z0, y1, z1, color) in enumerate(scene):
        patch(y0, z0 + 0.06, y1, z1 + 0.06, 0.021 + 0.003 * i, color)
