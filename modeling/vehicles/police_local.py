"""A patrol car of Pontevedra's Policía Local: white, with a dark blue tail that breaks into diamonds over the doors."""
from shapes.carving import REAR, SIDE, TOP
from shapes.outlines import rectangle
from shapes.palette import WHITE, srgb
from vehicles import car
from vehicles.bodywork import PAINT, new_meshes
from vehicles.light_bar import light_bar
from vehicles.stencils import checks, round_arms, words
from vehicles.wheels import wheel

SPEC = car.SPEC | {"height": 1.6}
NAVY = ("paint", srgb("1b2440"))
SKY = ("paint", srgb("4f8fd0"))
LETTER = ("details", WHITE)
GOLD = ("details", srgb("c9a23a"))
ROYAL = ("details", srgb("1f4f9e"))


def build():
    meshes = new_meshes()
    shell = car.panels()
    livery(shell)
    shell.pour(meshes)
    car.glasshouse(meshes)
    car.fittings(meshes)
    light_bar(meshes, 0, 1.46, half=0.48, middle=srgb("25355f"))
    wheel(meshes["wheel"], car.RADIUS, 0.21, spokes=7, spread=0.85)
    return meshes


def livery(shell):
    shell.draw(SIDE, [(-2.2, 0.38), leaning(-0.95, 0.38), leaning(-0.95, 1.1), (-2.2, 1.1)], NAVY, over=PAINT)
    wide, tall = 0.125, 0.085
    for row in range(4):
        for column in range(5 if row in (1, 2) else 4):
            x, z = -0.95 + column * 2 * wide, 0.45 + row * 2 * tall
            shell.draw(SIDE, [leaning(x - wide, z), leaning(x, z - tall), leaning(x + wide, z), leaning(x, z + tall)], NAVY, over=PAINT)
    words(shell, SIDE, "POLICIA LOCAL", -1.36, 0.825, 0.075, LETTER, NAVY)
    round_arms(shell, SIDE, 0.6, 0.66, 0.1, GOLD, ROYAL, LETTER, PAINT)
    for x, z in ((1.02, 0.79), (1.12, 0.74), (1.02, 0.69), (1.12, 0.84)):
        shell.draw(SIDE, [(x - 0.05, z), (x, z - 0.05), (x + 0.05, z), (x, z + 0.05)], NAVY, over=PAINT)
    checks(shell, -0.85, 0.85, 0.3, 0.35, 12, SKY, PAINT)
    round_arms(shell, TOP, 1.5, 0, 0.13, GOLD, ROYAL, LETTER, PAINT)
    for i in range(-3, 4):
        for row in (0, 1):
            if (i + row) % 2:
                shell.draw(TOP, [(1.84 - row * 0.07, i * 0.13 - 0.065), (1.91 - row * 0.07, i * 0.13 - 0.065), (1.91 - row * 0.07, i * 0.13 + 0.065), (1.84 - row * 0.07, i * 0.13 + 0.065)], NAVY, over=PAINT)
    shell.draw(REAR, rectangle(1.1, 0.05, 0, 0.46), NAVY, over=PAINT)
    words(shell, REAR, "POLICIA", 0, 0.9, 0.05, NAVY, PAINT)


def leaning(x, z):
    """The diamonds lean forwards."""
    return x + (z - 0.38) * 0.4, z
