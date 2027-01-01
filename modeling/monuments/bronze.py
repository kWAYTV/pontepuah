"""Metals and stones of the statues, and the clothes that several of them wear."""
from mathutils import Vector

from shapes.limbs import limb, pipe
from shapes.palette import srgb
from shapes.solids import ellipsoid

BRONZE = srgb("5b4c38")
BRONZE_DARK = srgb("40382d")
BRONZE_WORN = srgb("8a6f45")
BRONZE_WARM = srgb("5f5140")
VERDIGRIS = srgb("4f8a78")
GREEN_BRONZE = srgb("4a4b40")
BLACK_BRONZE = srgb("35332f")
RUST = srgb("7a4326")
STEEL = srgb("a9adb0")
STONE = srgb("b3a78f")
STONE_PALE = srgb("cdc3ad")
STONE_DARK = srgb("857b68")
STONE_GREY = srgb("8f8d88")
MOSS = srgb("4b4a35")


def lapels(clay, neck, waist, color, facing=(1, 0, 0), wide=0.075, depth=0.125):
    """The collar and the two crossed fronts of a jacket, with its buttons."""
    neck, waist, ahead = Vector(neck), Vector(waist), Vector(facing).normalized()
    left = Vector((0, 0, 1)).cross(ahead)
    front = waist + ahead * depth
    for side in (-1, 1):
        top = neck + left * side * 0.055 + ahead * 0.045
        middle = neck.lerp(waist, 0.4) + ahead * (depth + 0.012) + left * side * wide
        limb(clay, [(neck + left * side * 0.05 - ahead * 0.045 + Vector((0, 0, 0.02)), 0.018, 0.02), (top + Vector((0, 0, 0.005)), 0.022, 0.018), (neck.lerp(waist, 0.22) + ahead * (depth * 0.86) + left * side * wide * 0.95, 0.04, 0.019), (middle, 0.034, 0.018), (front + left * side * 0.012, 0.012, 0.014)], color, sides=8, up=facing)


def buttons(clay, points, color, size=0.011):
    for point in points:
        ellipsoid(clay, point, (size, size, size), color, rings=4, sides=6)


def folds(clay, starts_and_ends, color, thick=0.014):
    """Ridges of cloth lying on a surface."""
    for start, end in starts_and_ends:
        start, end = Vector(start), Vector(end)
        limb(clay, [(start, thick * 0.4, thick * 0.4), (start.lerp(end, 0.4), thick, thick), (end, thick * 0.5, thick * 0.5)], color, sides=6)


def cane(model, hand, foot, color):
    pipe(model, [Vector(hand) + Vector((0, 0, 0.03)), foot], 0.011, color, sides=6)
