"""The curved shells of the vehicles and what every vehicle carries. They face +x and are symmetrical about y = 0."""
from dataclasses import dataclass
from math import cos, exp, hypot, pi, sin

from mathutils import Vector

from shapes.carving import REAR, SIDE, Carving, rod, rounded
from shapes.curves import curve
from shapes.model import Model
from shapes.outlines import circle, grow, rectangle
from shapes.palette import WHITE, srgb
from shapes.solids import beam, box, ellipsoid, loft

PAINT = ("paint", WHITE)
TRIM_COLOR = srgb("1c1e20")
TRIM = ("details", TRIM_COLOR)
GAP = ("details", srgb("101112"))
WELL = ("details", srgb("0c0d0e"))
CHROME_COLOR = srgb("b4b9bc")
CHROME = ("details", CHROME_COLOR)
PLATE = ("details", srgb("eceeea"))
PLATE_STRIP = ("details", srgb("1f4a9c"))
PLATE_TEXT = ("details", srgb("2a2c30"))
GLASS_COLOR = srgb("222b32")
GLASS = ("glass", GLASS_COLOR)
HEADLIGHT = ("headlights", srgb("e6ecef"))
TAILLIGHT = ("taillights", srgb("a8161a"))
INDICATOR = ("details", srgb("d9771e"))

# How the flank bulges between the sill (0) and the shoulder (1), as a part of the half width.
FLANK = [(0.04, 0.955), (0.14, 0.985), (0.34, 1.0), (0.52, 0.992), (0.68, 0.99), (0.8, 1.0), (0.93, 0.985), (1.0, 0.955)]
BONNET = [(0.85, 0.42), (0.62, 0.78), (0.32, 0.95)]


def spread(start, end, count, *extra):
    """Positions between two ends, closer together near them, plus some exact ones."""
    middle, half = (start + end) / 2, (end - start) / 2
    even = [middle - half * cos(pi * i / count) for i in range(count + 1)]
    kept = [x for x in even if all(abs(x - y) > half * 0.02 for y in extra)]
    return sorted([*kept, *extra])


@dataclass
class Shell:
    """The lower body, by curves along x: half width, underside, shoulder height and height at the middle."""

    half: list
    sill: list
    shoulder: list
    deck: list
    flank: list = None

    def build(self, stations):
        half, sill, shoulder, deck = map(curve, (self.half, self.sill, self.shoulder, self.deck))
        solid, rings = Model(), []
        for x in stations:
            w, low, side, top = half(x), sill(x), shoulder(x), deck(x)
            right = [(0, low), (0.8 * w, low)]
            right += [(w * part, low + (side - low) * up) for up, part in self.flank or FLANK]
            right += [(w * part, side + (top - side) * up) for part, up in BONNET]
            rings.append([(x, y, z) for y, z in [*right, (0, top)]] + [(x, -y, z) for y, z in reversed(right[1:])])
        loft(solid, rings, WHITE, start_cap=True, end_cap=True)
        return Carving(solid, PAINT)


@dataclass
class Cabin:
    """The glasshouse, by curves along x: half width at `belt` height and the line of the roof."""

    half: list
    roof: list
    belt: float
    base: float
    lean: float = 0.4
    corner: float = 0.1
    crown: float = 0.035
    sweep: tuple = (0.16, 0.12)

    def width(self, x, z):
        rise = max(0, z - self.belt)
        return curve(self.half)(x) - self.lean * rise * (0.72 + 0.5 * rise)

    def build(self, stations):
        roof = curve(self.roof)
        solid, rings = Model(), []
        for x in stations:
            top = max(roof(x), self.base + 0.02)
            corner = min(self.corner, (top - self.base) * 0.45)
            crown = self.crown * min(1, (top - self.base) / 0.3)
            edge = top - crown
            foot = edge - corner
            right = [(self.width(x, z), z) for z in (self.base + (foot - self.base) * t for t in (0, 0.35, 0.7, 1))]
            reach = right[-1][0]
            inner = reach - corner * 1.05
            for angle in (30, 58, 86):
                turn = angle * pi / 180
                right.append((inner + (reach - inner) * cos(turn), foot + corner * sin(turn)))
            right += [(inner * part, edge + crown * (1 - part**2)) for part in (0.75, 0.4)]
            rings.append([(x, y, z) for y, z in [*right, (0, top)]] + [(x, -y, z) for y, z in reversed(right)])
        loft(solid, rings, WHITE, start_cap=True, end_cap=True)
        cabin = Carving(solid, PAINT)
        back, front = stations[0], stations[-1]
        wide = max(y for _, y in self.half)

        def swept(point):
            ahead = max(0, min(1, point.x / (front * 0.3))) if front > 0 else 0
            behind = max(0, min(1, (point.x - back * 0.45) / (back * 0.35))) if back < 0 else 0
            bow = (point.y / wide) ** 2
            return Vector((point.x + bow * (self.sweep[1] * behind - self.sweep[0] * ahead), point.y, point.z))

        cabin.bend(swept)
        return cabin


def glaze(carving, view, outline, panes=None, border=0.022, depth=0.006, mirrored=False, corner=0.05):
    """Glass inside a black seal. `panes` divides it when there are pillars in between."""
    carving.draw(view, rounded(outline, corner), TRIM, mirrored=mirrored)
    for pane in panes or [grow(outline, -border)]:
        carving.draw(view, rounded(pane, corner * 0.8), GLASS, mirrored=mirrored, over=TRIM)
    carving.sink(GLASS, depth, TRIM)


def wheel_arches(shell, axles, radius, wheel_radius, inner, flare=0.016, lip=None):
    """Swells the body around each wheel and hollows out the space for it."""
    for x in axles:
        ring = circle(radius + 0.05, 24, x, wheel_radius)
        shell.draw(SIDE, ring, lip or PAINT, over=PAINT)
        shell.draw(SIDE, ring, lip or TRIM, over=TRIM)

    def swollen(point):
        near = max(exp(-(((hypot(point.x - x, point.z - wheel_radius) - radius) / 0.09) ** 2)) for x in axles)
        side = min(1, abs(point.y) / 0.6) ** 4
        return Vector((point.x, point.y + (flare * near * side if point.y > 0 else -flare * near * side), point.z))

    shell.bend(swollen)
    for x in axles:
        for side in (-1, 1):
            cutter = Model()
            rod(cutter, (x, side * (inner + 1), wheel_radius), radius, 1, sides=24)
            shell.subtract(cutter, WELL)


def number_plate(carving, view, height, width=0.5):
    tall = 0.11 if width >= 0.4 else 0.16
    carving.draw(view, rectangle(width + 0.02, tall + 0.02, 0, height - 0.01), GAP)
    carving.draw(view, rectangle(width, tall, 0, height), PLATE)
    left = 1 if view == REAR else -1
    strip = left * (width / 2 - 0.022)
    carving.draw(view, rectangle(0.044, tall, strip, height), PLATE_STRIP)
    for i in range(7):
        at = left * (width / 2 - 0.09 - i * (width - 0.12) / 7 - (0.02 if i > 3 else 0))
        carving.draw(view, rectangle(0.034, tall * 0.6, at, height + tall * 0.2), PLATE_TEXT)


def door_mirror(meshes, x, y, z, size=(0.075, 0.11, 0.07), housing="paint"):
    """A pair of mirrors on short stalks."""
    color = WHITE if housing == "paint" else TRIM_COLOR
    for side in (-1, 1):
        shell = Model()
        ellipsoid(shell, (0, 0, 0), size, color, rings=8, sides=12)
        carving = Carving(shell, (housing, color))
        carving.bend(lambda p: Vector((max(p.x, -size[0] * 0.35), p.y, p.z)))
        carving.draw(REAR, circle(0.8, 10, 0, 0), ("glass", GLASS_COLOR))
        carving.bend(lambda p: p + Vector((x, side * (y + size[1] * 0.95), z)))
        carving.pour(meshes)
        beam(meshes["details"], (x + 0.015, side * (y - 0.05), z - 0.06), (x + 0.01, side * (y + 0.06), z - 0.035), 0.05, TRIM_COLOR, sides=6)


def door_handle(meshes, x, y, z, color=WHITE, name="paint", length=0.17, lean=0.0):
    for side in (-1, 1):
        ends = [(x - length / 2, side * (y - 0.012), z), (x - length * 0.36, side * (y + 0.022), z + 0.002),
                (x + length * 0.36, side * (y + 0.022 - lean), z + 0.002), (x + length / 2, side * (y - 0.012 - lean), z)]
        for a, b in zip(ends, ends[1:]):
            beam(meshes[name], a, b, 0.024, color, sides=6)


def wiper(meshes, foot, tip, thickness=0.018):
    beam(meshes["details"], foot, tip, thickness, TRIM_COLOR, end_thickness=thickness * 0.6)


def aerial(meshes, x, z):
    """The fin at the back of the roof."""
    foot = [(x - 0.1, -0.022, z - 0.01), (x + 0.1, -0.008, z - 0.01), (x + 0.1, 0.008, z - 0.01), (x - 0.1, 0.022, z - 0.01)]
    tip = [(x - 0.1, -0.006, z + 0.06), (x - 0.06, -0.004, z + 0.06), (x - 0.06, 0.004, z + 0.06), (x - 0.1, 0.006, z + 0.06)]
    loft(meshes["details"], [foot, tip], TRIM_COLOR, end_cap=True)


def fuel_flap(shell, x, z):
    right = {"reach": lambda point: point.y < 0}
    shell.draw(SIDE, circle(0.075, 10, x, z), GAP, over=PAINT, **right)
    shell.draw(SIDE, circle(0.069, 10, x, z), PAINT, over=GAP, **right)


def new_meshes():
    return {name: Model() for name in ("paint", "details", "glass", "headlights", "taillights", "wheel")}
