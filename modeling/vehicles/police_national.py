"""A patrol car of the Policía Nacional: dark blue up to the windows, a white roof and white words."""
from shapes.carving import REAR, SIDE, TOP
from shapes.palette import WHITE, srgb
from vehicles import suv
from vehicles.bodywork import new_meshes
from vehicles.light_bar import light_bar
from vehicles.stencils import spanish_flag, words
from vehicles.wheels import wheel

SPEC = suv.SPEC | {"height": 1.77}
NAVY = ("paint", srgb("1d2b45"))
LETTER = ("details", WHITE)


def build():
    meshes = new_meshes()
    shell = suv.panels()
    shell.skins[0] = NAVY
    livery(shell)
    shell.pour(meshes)
    suv.glasshouse(meshes)
    suv.fittings(meshes, mirrors="details", handles=(NAVY[1], NAVY[1]))
    light_bar(meshes, 0, 1.625)
    wheel(meshes["wheel"], suv.RADIUS, 0.23, spokes=5, spread=0.8)
    return meshes


def livery(shell):
    words(shell, SIDE, "POLICIA", 0, 0.77, 0.115, LETTER, NAVY)
    words(shell, SIDE, "NACIONAL", 0, 0.6, 0.115, LETTER, NAVY)
    spanish_flag(shell, SIDE, 0, 0.77, 0.15, 0.115, NAVY, after=0.43)
    words(shell, TOP, "POLICIA", 0, 1.9, 0.1, LETTER, NAVY)
    spanish_flag(shell, TOP, 0.42, 1.9, 0.13, 0.085, NAVY)
    words(shell, REAR, "POLICIA", 0, 0.94, 0.055, LETTER, NAVY)
