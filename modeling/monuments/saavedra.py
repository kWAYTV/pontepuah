"""Saavedra, Zona de Descanso, by Francisco Leiro: a granite sofa and a wall unit on a raft moored in the river. The
origin is on the water."""
from monuments.bronze import MOSS, STONE, STONE_PALE
from monuments.spot import Spot
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import beam, box

SPOT = Spot(42.443816, -8.634347, 100, 5.0, 3.9)
PLANKS, FLOAT, POST = srgb("5a4f43"), srgb("8d9194"), srgb("2f2a26")
DECK = 0.95


def build():
    raft = Model()
    floats(raft)
    deck(raft)
    sofa(raft)
    shelves(raft)
    return {"saavedra": aged(raft, 0.7, 0.72, MOSS, 0.18, 0.14)}


def floats(raft):
    for x in (-1.5, 1.5):
        for y in (-3.0, 3.0):
            box(raft, (x - 0.65, y - 1.25, -0.5), (x + 0.65, y + 1.25, 0.42), FLOAT)
    for y in (-3.9, -2.2, 0, 2.2, 3.9):
        box(raft, (-2.15, y - 0.09, 0.42), (2.15, y + 0.09, 0.66), POST, underside=True)
    for x in (-1.9, 0, 1.9):
        box(raft, (x - 0.1, -4.5, 0.62), (x + 0.1, 4.5, 0.84), POST, underside=True)


def deck(raft):
    for i in range(30):
        y = -4.6 + i * 0.308
        long = 2.3 + 0.07 * ((i * 7) % 3 - 1)
        tint = tuple(c * (0.85 + 0.12 * ((i * 5) % 4)) for c in PLANKS)
        box(raft, (-long, y, 0.84), (long, y + 0.27, DECK), tint, underside=True)
    for x in (-2.1, 2.1):
        for y in (-4.3, 4.3):
            beam(raft, (x, y, 0.4), (x, y, 1.25), 0.16, POST, sides=8)


def sofa(raft):
    box(raft, (-1.5, -3.9, DECK), (-0.1, 0.6, DECK + 0.42), STONE)
    box(raft, (-1.75, -4.1, DECK), (-1.35, 0.8, DECK + 0.92), STONE_PALE)
    for y in (-4.12, 0.6):
        box(raft, (-1.35, y, DECK), (0.02, y + 0.24, DECK + 0.68), STONE_PALE)
    for i in range(3):
        y = -3.85 + i * 1.5
        box(raft, (-1.35, y, DECK + 0.42), (-0.06, y + 1.42, DECK + 0.52), STONE_PALE, underside=True)


def shelves(raft):
    """A tall unit with an open frame beside a solid cupboard, stepped at the top."""
    unit = raft.at(-0.9, 2.55, DECK)
    box(unit, (-0.4, -1.1, 0), (0.45, 1.2, 0.75), STONE)
    for y in (-1.1, 0.25):
        box(unit, (-0.35, y, 0.75), (0.35, y + 0.26, 2.35), STONE)
    for z in (1.4, 2.1):
        box(unit, (-0.35, -0.84, z), (0.35, 0.25, z + 0.22), STONE_PALE, underside=True)
    box(unit, (-0.42, 0.51, 0.75), (0.42, 1.12, 2.6), STONE)
    box(unit, (-0.42, 0.62, 2.6), (0.42, 1.12, 2.92), STONE_PALE)
