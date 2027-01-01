"""A patrol car of the Guardia Civil: white, with the bonnet, the front doors and the tailgate in the green of the corps."""
from shapes.carving import REAR, SIDE, TOP
from shapes.palette import WHITE, srgb
from vehicles import suv
from vehicles.bodywork import PAINT, new_meshes
from vehicles.light_bar import light_bar
from vehicles.stencils import checks, round_arms, spanish_flag, words
from vehicles.wheels import wheel

SPEC = suv.SPEC | {"height": 1.77}
GREEN = ("paint", srgb("1c4a40"))
BLACK = ("details", srgb("17191b"))
LETTER = ("details", WHITE)
GOLD = ("details", srgb("cdb06a"))
RED = ("details", srgb("a8302a"))


def build():
    meshes = new_meshes()
    shell = suv.panels()
    livery(shell)
    shell.pour(meshes)
    suv.glasshouse(meshes)
    suv.fittings(meshes, handles=(GREEN[1], WHITE))
    light_bar(meshes, 0, 1.625)
    wheel(meshes["wheel"], suv.RADIUS, 0.23, spokes=5, spread=0.8)
    return meshes


def livery(shell):
    belt = 0.945
    shell.draw(SIDE, [(-0.33, 0.3), (0.92, 0.3), (0.92, belt), (-0.33, belt)], GREEN, over=PAINT)
    shell.draw(TOP, [(0.9, -0.79), (1.55, -0.76), (1.92, -0.66), (2.04, -0.43), (2.07, 0), (2.04, 0.43), (1.92, 0.66), (1.55, 0.76), (0.9, 0.79)], GREEN, over=PAINT)
    shell.draw(REAR, [(-0.6, 0.63), (0.6, 0.63), (0.66, 0.83), (0.62, 1.12), (-0.62, 1.12), (-0.66, 0.83)], GREEN, over=PAINT)
    checks(shell, -1.1, 0.9, belt + 0.01, belt + 0.06, 10, BLACK, PAINT)
    words(shell, SIDE, "GUARDIA", -0.72, 0.77, 0.085, BLACK, PAINT, stroke=0.42)
    words(shell, SIDE, "CIVIL", -0.66, 0.64, 0.085, BLACK, PAINT, stroke=0.42)
    round_arms(shell, SIDE, 0.34, 0.72, 0.1, GOLD, GREEN, RED, GREEN)
    words(shell, TOP, "GUARDIA CIVIL", 0, 1.86, 0.075, LETTER, GREEN)
    round_arms(shell, TOP, 1.52, 0, 0.13, GOLD, GREEN, RED, GREEN)
    words(shell, REAR, "GUARDIA CIVIL", 0, 0.945, 0.055, LETTER, GREEN)
    spanish_flag(shell, REAR, -0.42, 0.57, 0.12, 0.045, PAINT)
