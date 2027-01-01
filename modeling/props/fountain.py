"""A village fountain: a granite pillar with a bronze spout over a stone trough."""
from monuments.bronze import BRONZE_DARK, MOSS, STONE, STONE_PALE
from monuments.stonework import WATER, jet, tapered
from shapes.limbs import pipe
from shapes.model import Model
from shapes.patina import aged
from shapes.solids import box, ellipsoid


def build():
    stone, water = Model(), Model()
    pillar = stone.at(-0.5)
    tapered(pillar, [(0.36, -0.2), (0.36, 0.2), (0.28, 0.26), (0.27, 1.35), (0.35, 1.42), (0.35, 1.52), (0.2, 1.66)], STONE)
    ellipsoid(pillar, (0, 0, 1.78), (0.17, 0.17, 0.17), STONE_PALE, rings=8, sides=12)
    box(pillar, (0.2, -0.17, 0.82), (0.3, 0.17, 1.2), STONE_PALE, underside=True)
    trough(stone, water)
    pipe(stone, [(-0.22, 0, 1.0), (-0.05, 0, 1.0), (0.0, 0, 0.96)], 0.022, BRONZE_DARK, sides=6)
    jet(water, (0.0, 0, 0.96), 0.12, 0.53, 0.012)
    return {"fountain": aged(stone, 0.4, 0.7, MOSS, 0.45, 0.16), "water": water}


def trough(stone, water):
    x0, x1, y, wall, top = -0.2, 0.75, 0.62, 0.12, 0.52
    box(stone, (x0, -y, -0.2), (x1, -y + wall, top), STONE_PALE)
    box(stone, (x0, y - wall, -0.2), (x1, y, top), STONE_PALE)
    for a, b in ((x0, x0 + wall), (x1 - wall, x1)):
        box(stone, (a, -y + wall, -0.2), (b, y - wall, top), STONE_PALE)
    water.face([(x0 + wall, -y + wall, 0.43), (x1 - wall, -y + wall, 0.43), (x1 - wall, y - wall, 0.43), (x0 + wall, y - wall, 0.43)], WATER)
