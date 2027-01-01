"""Estadio Municipal de Pasarón: four concrete stands around the pitch and four lattice floodlight towers."""
from shapes.model import Model
from shapes.outlines import circle, rectangle
from shapes.palette import CONCRETE, GLASS, GRASS, OPENING, WHITE, srgb
from shapes.solids import beam, box
from shapes.walls import along, panel
from sites.site import Site

SITE = Site(x=239, z=-846, references=["9687002NG2998N"])

# Plan in metres along the west stand: x towards the south, y towards the east.
WEST_START, WEST_END = (202.5, -892.2), (181.7, -833.5)
PITCH = (-27.5, 84.3, 12.6, 90.4)
STANDS = [((-41, 0), (105, 0), 11.5), ((105, 0), (105, 107), 19), ((87, 107), (-24.3, 107), 15.5), ((-41, 107), (-41, 0), 12)]
MASTS = [(-39, 2), (103, 2), (101, 100), (-38, 97)]
SEATS = srgb("7a2136")
SEATS_LIGHT = srgb("b8b4ac")
SHADE = srgb("6c6a65")
STRIPE = srgb("5a9646")
ROWS = 7
EAVES, ROOF = 8.6, 11.2
MAST_HEIGHT = 36


def build():
    stadium = Model()
    frame, _ = along(stadium, SITE.local(*WEST_START), SITE.local(*WEST_END))
    pitch(frame)
    for start, end, depth in STANDS:
        wall, length = along(frame, start, end)
        stand(wall, length, depth)
    for x, y in MASTS:
        floodlight(frame.at(x, y), x < 30, y < 50)
    return {"pasaron": stadium}


def pitch(frame):
    left, right, near, far = PITCH
    box(frame, (-41, 1, -1), (105, 106, 0.12), SHADE)
    count = 14
    for i in range(count):
        start, end = (left + (right - left) * k / count for k in (i, i + 1))
        frame.face([(start, near, 0.2), (end, near, 0.2), (end, far, 0.2), (start, far, 0.2)], GRASS if i % 2 else STRIPE)
    x0, x1, y0, y1 = left + 4, right - 4, near + 5, far - 5
    middle = (x0 + x1) / 2
    lines = [(x0, y0, x1, y0), (x0, y1, x1, y1), (x0, y0, x0, y1), (x1, y0, x1, y1), (middle, y0, middle, y1)]
    for goal, inside in ((x0, 16.5), (x1, -16.5)):
        box_low, box_high = (y0 + y1) / 2 - 20, (y0 + y1) / 2 + 20
        lines += [(goal, box_low, goal + inside, box_low), (goal, box_high, goal + inside, box_high), (goal + inside, box_low, goal + inside, box_high)]
        goal_posts(frame, goal, (y0 + y1) / 2)
    ring = circle(9.15, 20, middle, (y0 + y1) / 2)
    lines += [(*a, *b) for a, b in zip(ring, ring[1:] + ring[:1])]
    for ax, ay, bx, by in lines:
        beam_line(frame, (ax, ay), (bx, by))


def beam_line(frame, start, end):
    line, length = along(frame, start, end, 0.26)
    line.face([(0, -0.09, 0), (length, -0.09, 0), (length, 0.09, 0), (0, 0.09, 0)], WHITE)


def goal_posts(frame, x, middle):
    for y in (middle - 3.66, middle + 3.66):
        beam(frame, (x, y, 0.1), (x, y, 2.6), 0.16, WHITE)
    beam(frame, (x, middle - 3.66, 2.6), (x, middle + 3.66, 2.6), 0.16, WHITE)


def stand(wall, length, depth):
    """Outer wall at y = 0, seats falling towards the pitch, and a deep concrete roof edge."""
    seats(wall, length, depth)
    wall.face([(0, 0, -1.5), (length, 0, -1.5), (length, 0, EAVES), (0, 0, EAVES)], CONCRETE)
    panel(wall, rectangle(length - 2, 2.6, length / 2, 0.2), OPENING, 0.08)
    panel(wall, rectangle(length - 2, 2.2, length / 2, 4.6), GLASS, 0.08)
    for i in range(int(length / 9) + 1):
        box(wall, (i * 9 + 0.6, -0.7, -1.5), (i * 9 + 1.3, 0, EAVES), CONCRETE)
    box(wall, (0, -1.2, EAVES), (length, depth * 0.8, ROOF), CONCRETE, underside=True)
    for i in range(int(length / 4.5)):
        panel(wall.at(0, -1.2), circle(0.32, 6, 3 + 4.5 * i, 9.6 + (i % 3) * 0.35), OPENING)


def seats(wall, length, depth):
    front, back, low, high = depth - 1, 1.2, 1.2, 6.6
    wall.face([(length, front, 0), (0, front, 0), (0, front, low), (length, front, low)], CONCRETE)
    for row in range(ROWS):
        y0, y1 = (front + (back - front) * k / ROWS for k in (row, row + 1))
        z0, z1 = (low + (high - low) * k / ROWS for k in (row, row + 1))
        color = SEATS if row % 3 else SEATS_LIGHT
        wall.face([(0, y1, z1), (0, y0, z1), (length, y0, z1), (length, y1, z1)], color)
        wall.face([(length, y0, z0), (0, y0, z0), (0, y0, z1), (length, y0, z1)], color)
    wall.face([(length, back, high), (0, back, high), (0, back, EAVES), (length, back, EAVES)], SHADE)
    for u, turned in ((0, False), (length, True)):
        side = [(u, 0, 0), (u, 0, EAVES), (u, back, EAVES), (u, back, high), (u, front, low), (u, front, 0)]
        wall.face(side[::-1] if turned else side, CONCRETE)


def floodlight(at, on_north, on_west):
    """A white lattice mast with its lamps turned to the pitch."""
    foot = 1.1
    corners = [(-foot, -foot), (foot, -foot), (foot, foot), (-foot, foot)]
    box(at, (-1.6, -1.6, -1.5), (1.6, 1.6, ROOF + 2), CONCRETE)
    for x, y in corners:
        beam(at, (x, y, ROOF), (x, y, MAST_HEIGHT), 0.24, WHITE, sides=3, caps=False)
    levels = 8
    for i in range(levels):
        z0, z1 = (ROOF + 2 + (MAST_HEIGHT - ROOF - 2) * k / levels for k in (i, i + 1))
        for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
            beam(at, (ax, ay, z0), (bx, by, z1), 0.13, WHITE, sides=3, caps=False)
    turn = {(True, True): 135, (False, True): 225, (False, False): 315, (True, False): 45}[(on_north, on_west)]
    bank = at.at(0, 0, MAST_HEIGHT - 5, turn)
    box(bank, (-2.6, -1.7, 0), (2.6, -1.3, 5), SHADE, underside=True)
    for row in range(4):
        for column in range(4):
            panel(bank.at(0, -1.7), rectangle(0.9, 0.9, -1.8 + 1.2 * column, 0.2 + 1.2 * row), WHITE)


def _collision():
    origin, far = SITE.local(*WEST_START), SITE.local(*WEST_END)
    length = ((far[0] - origin[0]) ** 2 + (far[1] - origin[1]) ** 2) ** 0.5
    ux, uy = (far[0] - origin[0]) / length, (far[1] - origin[1]) / length

    def world(x, y):
        return [round(SITE.x + origin[0] + x * ux - y * uy, 1), round(SITE.z - origin[1] - x * uy - y * ux, 1)]

    blocks = [(-41, 105, 0, 11.5), (86, 105, 0, 107), (-24.3, 87, 91.5, 107), (-41, -29, 0, 107)]
    return [[world(x0, y0), world(x1, y0), world(x1, y1), world(x0, y1)] for x0, x1, y0, y1 in blocks]


SITE.collision = _collision()
