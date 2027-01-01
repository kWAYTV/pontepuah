"""The little houses over the stairs of the car park under the Praza de Barcelos: concrete wedges with a red roof and round red grilles."""
from math import cos, pi, sin

from shapes.outlines import circle, rectangle
from shapes.palette import srgb
from shapes.solids import box
from shapes.walls import panel

CONCRETE, STAINED, PALE = srgb("aaa69b"), srgb("8d8a80"), srgb("c0bcb0")
ROOF, ROOF_SHADE = srgb("b8604a"), srgb("a65542")
RED, SHADE, GLASS = srgb("a83a34"), srgb("2b2625"), srgb("4d5a5e")
LOW, HIGH, FOOT = 2.55, 5.0, -0.8
GABLE, EDGE = 0.28, 0.28
ROW = 0.55


def stair_house(model, width, depth):
    """The door is under the low side, which faces -y."""
    half, front, back = width / 2, -depth / 2, depth / 2
    rise = (HIGH - LOW) / depth

    def roof(y):
        return LOW + (y - front) * rise

    for side in (-1, 1):
        gable(model, side, half, front, back)
    wall = model.at(half, back, 0, 180)
    wall.face([(0, 0, FOOT), (width, 0, FOOT), (width, 0, HIGH + EDGE), (0, 0, HIGH + EDGE)], CONCRETE)
    wall.face([(0, -0.01, FOOT), (width, -0.01, FOOT), (width, -0.01, 0.7), (0, -0.01, 0.7)], STAINED)
    model.face([(-half, back - 0.25, HIGH + EDGE), (half, back - 0.25, HIGH + EDGE), (half, back, HIGH + EDGE), (-half, back, HIGH + EDGE)], PALE)
    model.face([(-half, back - 0.25, HIGH - 0.3), (half, back - 0.25, HIGH - 0.3), (half, back - 0.25, HIGH + EDGE), (-half, back - 0.25, HIGH + EDGE)], CONCRETE)
    rows = round((width - 2 * GABLE) / ROW)
    for i in range(rows):
        left = -half + GABLE + (width - 2 * GABLE) * i / rows
        right = -half + GABLE + (width - 2 * GABLE) * (i + 1) / rows
        crest, lift = left + (right - left) * 0.5, 0.07
        for a, b, low, high, color in ((left, crest, 0, lift, ROOF), (crest, right, lift, 0, ROOF_SHADE)):
            model.face([(a, front - 0.3, roof(front - 0.3) + low), (b, front - 0.3, roof(front - 0.3) + high), (b, back, roof(back) + high), (a, back, roof(back) + low)], color)
    box(model, (-half + GABLE, front - 0.3, LOW - 0.42), (half - GABLE, front - 0.2, LOW - 0.1), RED, underside=True)
    doors(model.at(0, front + 0.35), width - 2 * GABLE)


def covered_flight(model, width, length):
    """The low passage behind a house where its stairs go on, between two walls that rise above its roof. It starts at the origin and runs to +y."""
    half = width / 2
    for x in (-half, half - GABLE):
        box(model, (x, 0, FOOT), (x + GABLE, length, 2.75), CONCRETE)
    box(model, (-half + GABLE, 0, 2.3), (half - GABLE, length - 0.15, 2.45), ROOF_SHADE, underside=True)
    doors(model.at(0, length - 0.3, 0, 180), width - 2 * GABLE)


def gable(model, side, half, front, back):
    """A wall that climbs with the roof, seen from both sides."""
    outline = [(front - 0.35, FOOT), (back, FOOT), (back, HIGH + EDGE), (front - 0.35, LOW + EDGE - 0.1)]
    outer, inner = side * half, side * (half - GABLE)
    for x, is_right in ((outer, side > 0), (inner, side < 0)):
        points = [(x, y, z) for y, z in outline]
        model.face(points if is_right else points[::-1], CONCRETE)
    left, right = sorted((outer, inner))
    (y0, _), (y1, _), (_, z1), (_, z0) = outline
    model.face([(left, y0, z0), (right, y0, z0), (right, y1, z1), (left, y1, z1)], PALE)
    model.face([(left, y0, FOOT), (right, y0, FOOT), (right, y0, z0), (left, y0, z0)], PALE)
    wall = model.at(outer, 0, 0, 90 * side)
    grille(wall, side * (back - 1.75), 2.9, 0.92)


def grille(wall, u, v, radius):
    panel(wall, circle(radius, 20, u, v), RED, 0.03)
    panel(wall, circle(radius - 0.09, 20, u, v), SHADE, 0.04)
    for i in range(7):
        height = (i - 3) * 0.23
        half = ((radius - 0.05) ** 2 - height * height) ** 0.5
        box(wall, (u - half, -0.1, v + height - 0.03), (u + half, -0.03, v + height + 0.03), RED, underside=True)


def doors(wall, width):
    panel(wall, rectangle(width, LOW - FOOT, 0, FOOT), GLASS, 0)
    count = max(2, round(width / 1.15))
    for i in range(count + 1):
        u = -width / 2 + width * i / count
        box(wall, (u - 0.04, -0.06, FOOT), (u + 0.04, 0, LOW), RED)
    for v in (0.02, 1.02, 2.1):
        box(wall, (-width / 2, -0.05, v), (width / 2, 0, v + 0.07), RED, underside=True)
