"""What stands on the railway land beside the station: the shopping centre, the canopies of the platforms and the sheds.

The Cadastre keeps all of it under one reference, so it has to be drawn with the station.
"""
from shapes.outlines import rectangle
from shapes.palette import IRON, srgb
from shapes.solids import beam, box, prism
from shapes.walls import along, panel

PANELS = srgb("d5d4cf")
DARK_PANELS = srgb("8d8790")
GLASS = srgb("6f8f9c")
CONCRETE = srgb("b3afa5")
GREEN = srgb("2f5a4c")
PAVING = srgb("a87f68")
FOOT = -3
PLATFORM = 0.15
# The outlines are in the station's plan: u southwards along its front, v towards the tracks.
CENTRE = [(-45.3, -36.4), (-41.1, -40.2), (1, -37.2), (0.2, -1.5), (0.2, 18.5), (-44.7, 19.1)]
CANOPIES = [[(-1.9, 30.9), (73.7, 30.7), (73.8, 37.4), (-1.8, 37.6)], [(-2, 43.8), (74, 43.7), (74.1, 50.8), (-1.9, 50.9)]]
NEAR_CANOPY = [(0.3, 13.6), (71.9, 12.9), (71.8, 24.2), (0.3, 24.4)]
SHEDS = [
    [(61, -25), (61, -29), (110.9, -29.2), (110.9, -25.1)], [(125, 3.7), (182, 3.5), (182, 14), (125, 14.2)],
    [(-312.7, 60.5), (-273.8, 60.4), (-273.5, 80.2), (-312.5, 80.3)], [(296, 38), (308, 38.6), (308, 44.5), (296, 44)],
]


def shopping_centre(plan):
    """Pale panels over glass, lower towards the square."""
    prism(plan, CENTRE, FOOT, 8.6, PANELS)
    prism(plan, [(-32, -22), (-6, -20), (-6, 17), (-32, 17)], 8.6, 12.5, PANELS)
    ring = CENTRE
    for start, end in zip(ring, [*ring[1:], ring[0]]):
        wall, length = along(plan, start, end)
        bays = max(1, round(length / 3))
        for i in range(bays):
            u = length * (i + 0.5) / bays
            panel(wall, rectangle(length / bays - 0.15, 4.2, u, 0.2), GLASS, 0.05)
            if i % 3 == 1:
                panel(wall, rectangle(length / bays - 0.15, 3.1, u, 5.1), DARK_PANELS, 0.04)
        box(wall, (0, -0.25, 4.6), (length, 0, 4.95), DARK_PANELS, underside=True)


def platforms(plan):
    """Slanted concrete canopies on green posts."""
    for ring in (NEAR_CANOPY, *CANOPIES):
        (left, near), (right, _), (_, far), _ = ring
        middle = (near + far) / 2
        box(plan, (left, near + 0.4, FOOT), (right, far - 0.4, PLATFORM), PAVING)
        for low, high in ((near, middle), (middle, far)):
            edge, inner = (near, middle) if low == near else (far, middle)
            slab = [(left, edge, 4.9), (right, edge, 4.9), (right, inner, 4.3), (left, inner, 4.3)]
            plan.face(slab if low == near else slab[::-1], CONCRETE)
            under = [(u, v, z - 0.25) for u, v, z in slab]
            plan.face(under[::-1] if low == near else under, CONCRETE)
            side = [(left, edge, 4.65), (right, edge, 4.65), (right, edge, 4.9), (left, edge, 4.9)]
            plan.face(side if low == near else side[::-1], CONCRETE)
        posts = 10
        for i in range(posts):
            u = left + 2 + (right - left - 4) * i / (posts - 1)
            beam(plan, (u, middle, PLATFORM), (u, middle, 4.2), 0.38, GREEN)


def sheds(plan):
    for ring in SHEDS:
        prism(plan, ring, FOOT, 3.6, CONCRETE)
        wall, length = along(plan, ring[0], ring[1])
        for i in range(max(1, round(length / 8))):
            panel(wall, rectangle(2.4, 2.5, 4 + i * 8 if length > 10 else length / 2, 0.1), IRON, 0.03)
