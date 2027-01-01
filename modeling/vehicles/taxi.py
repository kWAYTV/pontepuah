"""An estate car with the blue band, the city's arms and the roof sign of Pontevedra's taxis. They are white."""
from shapes.carving import FRONT, REAR, SIDE, Carving
from shapes.limbs import limb
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import WHITE, srgb
from vehicles import estate
from vehicles.bodywork import PAINT, TRIM_COLOR, new_meshes
from vehicles.wheels import wheel

SPEC = estate.SPEC | {"height": 1.63}
BLUE = ("details", srgb("1d3f8f"))
SIGN = ("headlights", srgb("f1f0dc"))
FREE = ("details", srgb("37b34a"))
LETTER = ("details", srgb("17191b"))


def build():
    meshes = new_meshes()
    shell = estate.panels()
    livery(shell)
    shell.pour(meshes)
    estate.glasshouse(meshes)
    estate.fittings(meshes)
    roof_sign(meshes)
    wheel(meshes["wheel"], estate.RADIUS, 0.21, spokes=6, spread=0.9)
    return meshes


def livery(shell):
    """A band across the front doors, broken by the bridge and the three towers of the city's arms."""
    middle = 0.42
    for start, end in ((-0.31, middle - 0.14), (middle + 0.14, 0.93)):
        shell.draw(SIDE, [(start, 0.6), (end, 0.6), (end, 0.67), (start, 0.67)], BLUE, over=PAINT)
    shell.draw(SIDE, [(middle - 0.07, 0.56), (middle, 0.51), (middle + 0.07, 0.56), (middle + 0.075, 0.67), (middle - 0.075, 0.67)], BLUE, over=PAINT)
    for z in (0.57, 0.605):
        shell.draw(SIDE, rectangle(0.11, 0.012, middle, z), PAINT, over=BLUE)
    for offset, top in ((-0.055, 0.73), (0, 0.76), (0.055, 0.73)):
        shell.draw(SIDE, [(middle + offset - 0.02, 0.67), (middle + offset + 0.02, 0.67), (middle + offset + 0.02, top), (middle + offset - 0.02, top)], BLUE, over=PAINT)
    shell.draw(SIDE, rectangle(0.2, 0.022, middle, 0.47), BLUE, over=PAINT)


def roof_sign(meshes):
    x, foot = -0.1, 1.465
    limb(meshes["details"], [((x, -0.32, foot), 0.05, 0.016), ((x, 0.32, foot), 0.05, 0.016)], TRIM_COLOR, sides=8, square=0.5)
    block = Model()
    limb(block, [((x, -0.27, 1.545), 0.05, 0.055), ((x, -0.24, 1.55), 0.065, 0.075), ((x, 0.24, 1.55), 0.065, 0.075), ((x, 0.27, 1.545), 0.05, 0.055)], WHITE, sides=12, square=0.5)
    sign = Carving(block, SIGN)
    for view, side in ((FRONT, 1), (REAR, -1)):
        sign.draw(view, rectangle(0.045, 0.09, side * -0.2, 1.505), FREE, over=SIGN)
        for strokes, start in zip(LETTERS, (-0.13, -0.045, 0.04, 0.125)):
            for low, high in strokes:
                corners = [(side * (start + u), 1.51 + v) for u, v in ((low[0], low[1]), (high[0], low[1]), (high[0], high[1]), (low[0], high[1]))]
                sign.draw(view, corners, LETTER, over=SIGN)
    sign.pour(meshes)


LETTERS = [
    [((0.0, 0.065), (0.06, 0.08)), ((0.022, 0), (0.038, 0.065))],
    [((0.0, 0), (0.015, 0.08)), ((0.045, 0), (0.06, 0.08)), ((0.015, 0.065), (0.045, 0.08)), ((0.015, 0.03), (0.045, 0.042))],
    [((0.0, 0.05), (0.015, 0.08)), ((0.045, 0.05), (0.06, 0.08)), ((0.015, 0.03), (0.045, 0.05)), ((0.0, 0), (0.015, 0.03)), ((0.045, 0), (0.06, 0.03))],
    [((0.022, 0), (0.038, 0.08))],
]
