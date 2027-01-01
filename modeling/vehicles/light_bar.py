"""The blue lights across the roof of a patrol car."""
from shapes.limbs import limb
from shapes.palette import srgb
from vehicles.bodywork import TRIM_COLOR

BLUE, BRIGHT, CLEAR = srgb("1846c4"), srgb("3f86f0"), srgb("c9dcf2")


def light_bar(meshes, x, foot, half=0.52, middle=CLEAR):
    """Two blue lenses swept back from a box in the middle, on feet that stand on the roof."""
    details = meshes["details"]
    for side in (-1, 1):
        limb(details, [((x, side * half * 0.62, foot - 0.03), 0.05, 0.02), ((x, side * half * 0.62, foot + 0.035), 0.05, 0.02)], TRIM_COLOR, sides=6, up=(1, 0, 0))
        lens = [((x, side * 0.13, foot + 0.075), 0.1, 0.045), ((x - 0.03, side * half * 0.7, foot + 0.075), 0.1, 0.045), ((x - 0.1, side * half * 0.96, foot + 0.07), 0.07, 0.038), ((x - 0.13, side * half, foot + 0.07), 0.04, 0.025)]
        limb(details, lens, BLUE, sides=8, square=0.6)
        stripe = [((x, side * 0.14, foot + 0.095), 0.108, 0.012), ((x - 0.03, side * half * 0.7, foot + 0.095), 0.108, 0.012)]
        limb(details, stripe, BRIGHT, sides=8, square=0.5)
    limb(details, [((x, -half * 0.94, foot + 0.03), 0.085, 0.014), ((x, half * 0.94, foot + 0.03), 0.085, 0.014)], TRIM_COLOR, sides=8, square=0.5)
    limb(details, [((x, -0.125, foot + 0.078), 0.112, 0.05), ((x, 0.125, foot + 0.078), 0.112, 0.05)], middle, sides=8, square=0.5)
