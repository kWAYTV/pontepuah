"""The entrance to the remains of the archbishop's towers under Avenida de Santa María: a dark glass wedge behind the steel letters of its name."""
from math import cos, pi, sin

from shapes.lettering import lettering
from shapes.model import Model
from shapes.outlines import arc, edges, rectangle
from shapes.palette import srgb
from shapes.solids import beam, box
from shapes.upright import Upright
from shapes.walls import along, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import plan_of, solid

# u runs along the front of the letters as seen from the north, v towards the door.
world = plan_of((-249.8, -187.9), (-254.9, -187.6))
WEDGE = [(2, 0.15), (4.75, 0.15), (4.75, 4.6), (2, 4.6)]

SITE = Site(
    x=-252.6,
    z=-185.6,
    references=[],
    collision=[solid(world, WEDGE), solid(world, [(0.4, -0.15), (5.15, -0.15), (5.15, 0.15), (0.4, 0.15)])],
)
GROUND = Ground("torres-arcebispais", SITE)

LEVEL = GROUND.at(-252.6, -187.8)
LOW, HIGH = 0.4, 2.35
STEEL = srgb("6d6f70")
DARK = srgb("232527")
MIRROR = srgb("7d98a8")
DOOR = srgb("85837c")
SUN = srgb("d8c85a")


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*world(0, 0)), SITE.local(*world(5, 0)), LEVEL)
    wedge(plan)
    door(plan)
    letters(plan)
    return {"torres-arcebispais": model}


def wedge(plan):
    """A glass roof that climbs from the letters to the top of the door."""
    left, right, near, far = 2, 4.75, 0.15, 4.6
    box(plan, (-0.1, -0.35, -0.6), (5.3, 0.35, 0.05), DARK)
    slope = lambda v: LOW + (HIGH - LOW) * (v - near) / (far - near)
    plan.face([(left, near, LOW), (right, near, LOW), (right, far, HIGH), (left, far, HIGH)], MIRROR)
    plan.face([(left, near, -0.6), (right, near, -0.6), (right, near, LOW), (left, near, LOW)], DARK)
    plan.face([(right, near, -0.6), (right, far, -0.6), (right, far, HIGH), (right, near, LOW)], DARK)
    plan.face([(left, far, -0.6), (left, near, -0.6), (left, near, LOW), (left, far, HIGH)], DARK)
    for i in range(5):
        v = near + (far - near) * i / 4
        beam(plan, (left, v, slope(v) + 0.02), (right, v, slope(v) + 0.02), 0.06, DARK, sides=4)
    for u in (left, (left + right) / 2, right):
        beam(plan, (u, near, LOW + 0.02), (u, far, HIGH + 0.02), 0.06, DARK, sides=4)


def door(plan):
    """A steel door at the back of a dark funnel, facing the way up from the square."""
    wall = plan.at(4.75, 4.6, 0, 180)
    width, depth = 2.75, 0.9
    outer = rectangle(width, HIGH + 0.6, width / 2, -0.6)
    outer[0], outer[1] = (0, 0), (width, 0)
    inner = [(0.5, 0.02), (width - 0.5, 0.02), (width - 0.5, HIGH - 0.5), (0.5, HIGH - 0.5)]
    for (a, b), (c, d) in zip(edges(outer), edges(inner)):
        wall.face([(a[0], -depth, a[1]), (b[0], -depth, b[1]), (d[0], -0.1, d[1]), (c[0], -0.1, c[1])], DARK)
        wall.face([(b[0], -depth, b[1]), (a[0], -depth, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1])], DARK)
    panel(wall, inner, DOOR, 0.1)
    panel(wall, rectangle(1.3, 0.05, width / 2, 1), DARK, 0.11)
    panel(wall, rectangle(1.3, 0.05, width / 2, 0.88), DARK, 0.11)
    panel(wall, [(2 + 0.12 * cos(a * pi / 4), 1.35 + 0.12 * sin(a * pi / 4)) for a in range(8)], SUN, 0.11)
    for u in (-0.35, width + 0.35):
        for v in (-0.15, -1.1):
            beam(wall, (u, v, -0.3), (u, v, 0.95), 0.05, STEEL, sides=4)
        beam(wall, (u, -0.15, 0.95), (u, -1.1, 0.95), 0.05, STEEL, sides=4)


def letters(plan):
    """A great C, the N drawn by the frame of the wedge, and the rest of the words around them."""
    radius, width = 1.08, 0.3
    rim = arc(radius, 22, pi / 4.2, 2 * pi - pi / 4.6, 1.05, radius + 0.03)
    inside = arc(radius - 0.05, 22, pi / 4.2, 2 * pi - pi / 4.6, 1.05, radius + 0.03)
    for a, b, c, d in zip(rim, rim[1:], inside, inside[1:]):
        front, back = -width / 2, width / 2
        plan.face([(a[0], front, a[1]), (a[0], back, a[1]), (b[0], back, b[1]), (b[0], front, b[1])], STEEL)
        plan.face([(d[0], front, d[1]), (d[0], back, d[1]), (c[0], back, c[1]), (c[0], front, c[1])], STEEL)
        plan.face([(a[0], front, a[1]), (b[0], front, b[1]), (d[0], front, d[1]), (c[0], front, c[1])], DARK)
        plan.face([(b[0], back, b[1]), (a[0], back, a[1]), (c[0], back, c[1]), (d[0], back, d[1])], DARK)
    for start, end in (((2, 0.05), (2, 1.65)), ((5.05, 0.05), (5.05, 2.25))):
        box(plan, (start[0] - 0.04, -0.15, start[1]), (start[0] + 0.04, 0.15, end[1]), DARK)
    slant = [(3.45, 0.05), (3.6, 0.05), (5.09, 2.25), (4.98, 2.25)]
    slanting_stroke(plan, slant)
    lettering(plan, "ENTRO", 2.65, 1.72, 0.46, DARK, 0.1)
    lettering(plan, "TORRES", 3.55, 1.5, 0.18, DARK, 0.1)
    lettering(plan, "RCEBISPAIS", 4.35, 0.12, 0.2, STEEL, 0.17)
    lettering(Upright(plan, 1.97, 0.95), "INTERPRETACION", 0, 0, 0.11, DARK, 0.1)
    box(plan, (1.75, -0.05, 1.64), (3.6, 0.05, 1.71), DARK, underside=True)


def slanting_stroke(plan, outline):
    """The sloping stroke of the N, as deep as the ring."""
    for a, b in edges(outline):
        plan.face([(a[0], -0.15, a[1]), (a[0], 0.15, a[1]), (b[0], 0.15, b[1]), (b[0], -0.15, b[1])], STEEL)
    plan.face([(u, -0.15, v) for u, v in outline], DARK)
    plan.face([(u, 0.15, v) for u, v in reversed(outline)], DARK)
