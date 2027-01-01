"""The iron tree of the Praza de Barcelos, by José Luis Penado: a waisted trunk, two long arms that end in claws and a short branch."""
from monuments.spot import Spot
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.patina import aged
from shapes.solids import beam, box

SPOT = Spot(42.430656, -8.640616, 90, 0.75, 6.1)
IRON, RUST = srgb("5b3528"), srgb("8a4a2c")
STONE = srgb("9a9486")


def build():
    """Seen from its front, y runs to the right."""
    tree = Model()
    box(tree, (-0.75, -0.9, -0.4), (0.75, 0.9, 0.06), STONE)
    trunk = [(0, 0.62, 0.5), (0.25, 0.56, 0.45), (0.7, 0.42, 0.34), (1.5, 0.27, 0.26), (2.4, 0.37, 0.33), (3.0, 0.36, 0.32), (3.7, 0.3, 0.28), (4.1, 0.36, 0.3)]
    plates(tree, [((0, 0.02 * i, z), wide, deep) for i, (z, wide, deep) in enumerate(trunk)], sides=6)
    plates(tree, [((0, 0.05, 3.95), 0.4, 0.3), ((0.05, 0.35, 4.45), 0.5, 0.3), ((0, 0.72, 4.85), 0.34, 0.22), ((0, 0.86, 5.1), 0.05, 0.05)])
    left = [((0, 0.1, 4.3), 0.3, 0.26), ((0.12, -0.55, 4.28), 0.24, 0.16), ((0.16, -0.95, 4.55), 0.2, 0.14), ((0.05, -1.6, 4.72), 0.16, 0.12), ((-0.1, -2.3, 4.98), 0.14, 0.1), ((-0.1, -2.9, 5.32), 0.1, 0.07), ((0, -3.25, 5.48), 0.07, 0.05)]
    plates(tree, left)
    claws(tree, (0, -3.2, 5.46), [(0, -3.75, 5.72), (0.15, -3.7, 5.5), (-0.1, -3.55, 5.3)])
    right = [((0, 0.3, 4.4), 0.34, 0.28), ((-0.12, 1.0, 4.42), 0.26, 0.17), ((-0.14, 1.35, 4.75), 0.22, 0.15), ((0, 1.85, 5.1), 0.2, 0.14), ((0.12, 2.6, 5.35), 0.18, 0.12), ((0.1, 3.2, 5.5), 0.17, 0.1), ((0, 3.65, 5.68), 0.16, 0.08)]
    plates(tree, right)
    claws(tree, (0, 3.6, 5.66), [(0.05, 4.4, 6.05), (-0.15, 4.45, 5.72), (0.2, 4.2, 5.38), (0, 3.85, 5.0), (-0.1, 3.95, 6.08)])
    branch = [((0.1, 0.1, 4.1), 0.26, 0.24), ((0.34, 0.6, 3.98), 0.2, 0.17), ((0.4, 1.05, 4.05), 0.18, 0.14), ((0.38, 1.28, 3.72), 0.13, 0.1), ((0.34, 1.24, 3.35), 0.07, 0.06)]
    plates(tree, branch)
    claws(tree, (0.34, 1.24, 3.4), [(0.34, 1.05, 3.05), (0.42, 1.32, 2.9), (0.25, 1.42, 3.05)])
    return {"arbore-barcelos": aged(tree, 0.6, 0.7, RUST, 0.55, 0.2)}


def plates(tree, path, sides=4):
    """Welded sheets with sharp edges."""
    limb(tree, path, IRON, sides=sides, up=(1, 0, 0))


def claws(tree, root, tips):
    for tip in tips:
        beam(tree, root, tip, 0.2, IRON, sides=4, end_thickness=0.015)
