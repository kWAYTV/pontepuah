"""Petite Folie à Pontevedra, by Anne and Patrick Poirier: a line of gateways covered in ivy beside the water."""
from mathutils import noise, Vector

from monuments.spot import Spot
from shapes.clay import lump, melt
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import box

SPOT = Spot(42.441522, -8.634797, 90, 0, 3.3)
APART = 9.5
IVY = [srgb(code) for code in ("34502a", "466434", "27401f", "5a7a3e")]
STONE, POST = srgb("8a8070"), srgb("6f6557")


def build():
    group, gate = Model(), Model()
    ivy_gate(gate)
    for i, turn in ((0, 0), (1, 180), (3, 0)):
        place = group.at((i - 1.5) * APART, 0, 0, turn)
        for points, color in gate.faces:
            place.face(points, color)
    bare_gate(group.at(0.5 * APART, 0, 0))
    kerb(group)
    return {"folie": aged(group, 0.6, 0.6, mottle=0.2)}


def ivy_gate(gate):
    """Two thick pillars and a lintel, seen as a mass of leaves."""
    clay = lump()
    for side in (-1, 1):
        box(clay, (-0.42, side * 1.25 - 0.45, -0.3), (0.42, side * 1.25 + 0.45, 3.0), IVY[0], underside=True)
    box(clay, (-0.45, -1.8, 2.35), (0.45, 1.8, 3.25), IVY[0], underside=True)
    leaves = Model()
    melt(leaves, clay, 0.085, 1400, soften=2, roughness=0.17, rough_size=0.2)
    for points, _ in leaves.faces:
        middle = sum(points, Vector()) / len(points)
        pick = noise.noise(middle * 3.1) + 0.6 * noise.noise(middle * 9)
        gate.face(points, IVY[1 if pick > 0.15 else 2 if pick < -0.3 else 3 if pick > 0.5 else 0])


def bare_gate(group):
    """The one where the ivy never took: only the framework."""
    for y in (-1.6, -0.95, 0.95, 1.6):
        for x in (-0.33, 0.33):
            box(group, (x - 0.06, y - 0.06, -0.3), (x + 0.06, y + 0.06, 3.05), POST)
    for z in (0.7, 1.5, 2.4, 3.0):
        for side in (-1, 1):
            low, high = sorted((side * 0.9, side * 1.65))
            for x in (-0.36, 0.3):
                box(group, (x, low, z), (x + 0.06, high, z + 0.09), POST, underside=True)
    for x in (-0.38, 0.28):
        for z in (2.42, 2.98):
            box(group, (x, -1.7, z), (x + 0.1, 1.7, z + 0.13), POST, underside=True)


def kerb(group):
    for i in range(34):
        x = (i - 16.5) * 0.95
        tint = tuple(c * (0.85 + 0.1 * (i % 4)) for c in STONE)
        box(group.at(x, 2.5 + 0.15 * ((i * 5) % 3), 0, (i * 37) % 25), (-0.33, -0.18, -0.2), (0.33, 0.18, 0.16 + 0.04 * (i % 3)), tint)
