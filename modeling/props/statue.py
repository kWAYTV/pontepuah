"""A bronze man in a long coat on a granite pedestal."""
from mathutils import Vector

from monuments.bronze import BRONZE, MOSS, STONE_PALE, VERDIGRIS
from monuments.stonework import tapered
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, ring_body, shoulders, torso
from shapes.model import Model
from shapes.patina import aged

TOP = 1.35


def build():
    stone, bronze, clay = Model(), Model(), lump()
    tapered(stone, [(0.75, -0.2), (0.75, 0.18), (0.55, 0.24), (0.5, TOP - 0.2), (0.6, TOP - 0.1), (0.6, TOP)], STONE_PALE)
    neck = Vector((0, 0, 1.47))
    torso(clay, (0, 0, 0.95), neck, BRONZE, stout=1.08)
    ring_body(clay, [((-0.02, 0, 0.42), 0.24, 0.17), ((-0.01, 0, 0.7), 0.21, 0.155), ((0, 0, 0.98), 0.175, 0.135)], BRONZE)
    left, right = shoulders(neck)
    arm(clay, left, (0.2, 0.05, 1.12), (-0.3, 1, -0.2), BRONZE, BRONZE, fist=True)
    arm(clay, right, (0.08, -0.27, 0.86), (-0.6, -1, 0), BRONZE, BRONZE)
    leg(clay, (0, 0.09, 0.92), (0.12, 0.12, 0.08), (1, 0, 0), BRONZE, BRONZE)
    leg(clay, (0, -0.09, 0.92), (-0.02, -0.12, 0.08), (1, 0, 0), BRONZE, BRONZE, toes=(1, -0.4, 0))
    head = Head(clay, (0.04, 0, 1.63), yaw=12)
    head.face(BRONZE, neck=neck)
    head.hair(BRONZE)
    head.beard(BRONZE, 0.03, 0.5)
    melt(bronze.at(0, 0, TOP - 0.03), clay, 0.011, 2400, soften=1, scale=1.15)
    statue = Model()
    statue.faces += aged(stone, 0.4, 0.75, MOSS, 0.2).faces
    statue.faces += aged(bronze, 0.4, 0.75, VERDIGRIS, 0.2).faces
    return {"statue": statue}
