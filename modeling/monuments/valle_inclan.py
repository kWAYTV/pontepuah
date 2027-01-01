"""Ramón María del Valle-Inclán walking across Praza de Méndez Núñez with his cane, by César Lombera."""
from monuments.bronze import BRONZE_DARK, BRONZE_WORN, GREEN_BRONZE, STEEL, VERDIGRIS, buttons, cane, folds, lapels
from monuments.spot import Spot
from shapes.clay import lump, melt
from shapes.figure import Head, arm, leg, shoulders, torso
from shapes.model import Model
from shapes.patina import aged

SPOT = Spot(42.432983, -8.644356, 60, 0.45, 1.85)
CLOTH, SKIN, SHOE = GREEN_BRONZE, BRONZE_DARK, BRONZE_WORN
HIPS, NECK = (0, 0, 0.95), (-0.015, 0, 1.47)


def build():
    clay = lump()
    torso(clay, HIPS, NECK, CLOTH, hem=(0, 0, 0.77), broad=0.95)
    lapels(clay, NECK, (0, 0, 1.1), CLOTH)
    buttons(clay, [(0.135, side * 0.055, z) for z in (1.12, 1.0) for side in (-1, 1)], CLOTH)
    for side in (-1, 1):
        folds(clay, [((0.125, side * 0.13, 0.98), (0.12, side * 0.06, 0.965))], CLOTH, 0.012)
    left, right = shoulders(NECK, width=0.185)
    arm(clay, right, (0.16, -0.29, 0.93), (-1, -0.3, 0), CLOTH, SHOE, fist=True)
    arm(clay, left, (-0.13, 0.13, 0.98), (-0.6, 1, 0), CLOTH, CLOTH)
    leg(clay, (0, -0.085, 0.92), (0.15, -0.11, 0.08), (1, 0, 0), CLOTH, SHOE, toes=(1, -0.25, 0), wide=1.12)
    leg(clay, (0, 0.085, 0.92), (-0.1, 0.11, 0.08), (1, 0, 0), CLOTH, SHOE, toes=(1, 0.35, 0), wide=1.12)
    top = lump()
    head = Head(top, (0.02, 0, 1.63), pitch=-3)
    head.face(SKIN, neck=NECK)
    head.hair(SKIN, back=0.08)
    head.beard(SKIN, length=0.25, tip=0.35)
    head.hat(CLOTH, crown=0.1, brim=0.145)
    statue = Model()
    melt(statue, clay, 0.009, 2500)
    melt(statue, top, 0.0045, 1600, soften=1)
    head.glasses(statue, STEEL, radius=0.029)
    cane(statue, (0.185, -0.295, 0.92), (0.3, -0.31, 0), STEEL)
    return {"valle-inclan": aged(statue, 0.3, 0.75, VERDIGRIS, 0.2)}
