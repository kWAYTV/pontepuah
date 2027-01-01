"""A tall street light with a flat LED head that reaches over the road towards +x."""
from shapes.limbs import limb
from shapes.model import Model
from shapes.palette import srgb
from shapes.solids import box, lathe

POST, HEAD, LIGHT = srgb("6d7478"), srgb("3c4246"), srgb("fff6df")
HIGH = 8.0


def build():
    lamp, light = Model(), Model()
    lathe(lamp, [(0.2, -0.1), (0.2, 0.03), (0.1, 0.05), (0.095, 1.1), (0.075, 1.16), (0.05, HIGH - 0.1), (0.05, HIGH), (0, HIGH + 0.02)], 10, POST)
    box(lamp, (0.085, -0.045, 0.45), (0.105, 0.045, 0.85), HEAD, underside=True)
    limb(lamp, [((0, 0, HIGH - 0.15), 0.035, 0.035), ((0.5, 0, HIGH + 0.02), 0.032, 0.032), ((1.15, 0, HIGH + 0.08), 0.028, 0.028)], POST, sides=8)
    head = [((1.05, 0, HIGH + 0.08), 0.07, 0.03), ((1.2, 0, HIGH + 0.095), 0.15, 0.045), ((1.65, 0, HIGH + 0.12), 0.15, 0.035), ((1.8, 0, HIGH + 0.125), 0.1, 0.02)]
    limb(lamp, head, HEAD, sides=8, square=0.6, up=(0, 0, 1))
    light.face([(1.2, 0.11, HIGH + 0.043), (1.65, 0.11, HIGH + 0.075), (1.65, -0.11, HIGH + 0.075), (1.2, -0.11, HIGH + 0.043)], LIGHT)
    return {"modern-lamp": lamp, "light": light}
