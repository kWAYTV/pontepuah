"""Culebra Studio, Rúa San Antoniño 4: clothes of its own, painted denim and vintage, with its own printing press.

The front follows a photo of the street: the black wall, the open shutter, the two rows of old factory windows, the yellow
letters and the snake among lightning, painted again for the game. Inside, the mannequins at the door, the rails, the wire
grids with jackets and caps and the press with blue screens follow photos. How they are arranged is a guess.
"""
from shapes.model import Model
from shapes.outlines import rectangle
from shapes.palette import WHITE, srgb
from shapes.printed import printed
from shapes.solids import beam, box
from shapes.walls import panel
from venues.lamplight import Lights
from venues.mural import Mural
from venues.room import beside, flat_ceiling, flat_floor, plain_wall, plan_box, wall_frames
from venues.shop_furniture import BLACK, STEEL, cap, clothes_rail, folded_shirts, grid_panel, hung_jacket, hung_shirt, mannequin, screen_press
from venues.venue import Venue, box_plan

WIDTH, TOP = 8.58, 5.25
DOOR = (1.13, 4.09, 2.91)
SILL, HEAD = 3.33, 4.55
WINDOWS = ((1.13, 4.09), (4.45, 7.92))
FOOT, FLOOR, CEILING = -2.0, -0.12, 4.63
# The pavement is this far below the door's height, and the picture starts there.
PAVEMENT, PICTURE = -0.17, 5.42
# The building leans to the left as it goes back, and its courtyard starts behind the shop.
SHOP = [(0.0, 0.25), (8.45, 0.25), (6.4, 6.2), (-3.05, 6.2)]
COUNTER = (3.0, 5.2, 0.75, 1.3)
ISLANDS = ((2.5, 3.3, 2.2), (4.9, 3.9, 1.5))
MANNEQUINS = ((1.55, 1.05), (3.95, 1.25), (5.9, 1.1))
PRESS = (-0.7, 4.75)

YELLOW, DARK_YELLOW = srgb("ffe02a"), srgb("a98a08")
WALL = srgb("26272c")
CONCRETE = srgb("5d5957")
PLASTER = srgb("d9d7d2")
CHARCOAL = srgb("3a3b41")
RED, PINK = srgb("c9242c"), srgb("e88fb0")
COOL, DAY = (0.92, 0.97, 1.0), (0.9, 0.95, 1.0)

VENUE = Venue("Culebra Studio", [], (423.7, -38.03), (416.3, -42.38), door=(DOOR[0] + DOOR[1]) / 2)
RIGHT = beside(SHOP[2], SHOP[1])


def build():
    frame = VENUE.frame()
    outside, room, glow = (Model(frame=frame.frame) for _ in range(3))
    mural = front(outside)
    lights = Lights(room, (0.2, 0.2, 0.22))
    shells(room)
    shop(room, lights)
    ceiling_lamps(room, glow, lights)
    painted = lights.paint(room)
    painted.faces += glow.faces
    walkable()
    return {"outside": outside, "inside": painted, "mural": mural}


def front(model):
    """Everything but the painting. Returns the mural, which covers the wall around the door and the windows."""
    left, right, lintel = DOOR
    panel(model, [(0, FOOT), (left, FOOT), (left, PAVEMENT), (0, PAVEMENT)], WALL, 0.06)
    panel(model, [(right, FOOT), (WIDTH, FOOT), (WIDTH, PAVEMENT), (right, PAVEMENT)], WALL, 0.06)
    panel(model, [(left, FOOT), (right, FOOT), (right, FLOOR), (left, FLOOR)], CONCRETE, 0.06)
    jambs(model, left, right, FLOOR, lintel, PLASTER)
    for start, end in WINDOWS:
        jambs(model, start, end, SILL, HEAD, WALL)
        model.face([(start, -0.06, SILL), (end, -0.06, SILL), (end, 0.25, SILL), (start, 0.25, SILL)], WALL)
        for i in range(5):
            u = start + (end - start) * i / 4
            box(model, (u - 0.022, 0.0, SILL), (u + 0.022, 0.05, HEAD), WALL)
        box(model, (start, 0.0, (SILL + HEAD) / 2 - 0.02), (end, 0.05, (SILL + HEAD) / 2 + 0.02), WALL, underside=True)
    box(model, (1.0, -0.14, SILL - 0.1), (8.1, -0.06, SILL - 0.03), WALL, underside=True)
    for word, u in (("CULEBRA", 1.3), ("STUDIO", 5.14)):
        for reach in (0.1, 0.13, 0.16):
            printed(model, word, u, 2.96 if u < 2 else 3.03, 0.4, DARK_YELLOW, reach)
        printed(model, word, u, 2.96 if u < 2 else 3.03, 0.4, YELLOW, 0.19)
    box(model, (7.6, -0.09, 0.21), (8.1, -0.06, 0.57), BLACK, underside=True)
    panel(model, rectangle(0.3, 0.18, 7.85, 0.3), STEEL, 0.095)
    for u, low, color in ((0.1, 4.3, WHITE), (0.55, 4.5, WHITE), (8.42, FOOT, WALL), (8.52, FOOT, WALL)):
        beam(model, (u, -0.11, low), (u, -0.11, TOP), 0.09, color, sides=8, caps=False)
    # The flats above stand out over the pavement.
    under = [(WIDTH, 0), (7.64, -0.41), (6.75, -0.65), (6.16, -0.55), (5.05, -0.38), (0, 0)]
    model.face([(*point, TOP) for point in under[::-1]], srgb("b3b1ab"))
    return painting(model)


def jambs(model, left, right, low, high, color):
    for u, facing in ((left, 1), (right, -1)):
        side = [(u, -0.06, low), (u, 0.25, low), (u, 0.25, high), (u, -0.06, high)]
        model.face(side if facing > 0 else side[::-1], color)
    model.face([(left, -0.06, high), (left, 0.25, high), (right, 0.25, high), (right, -0.06, high)], color)


def painting(model):
    left, right, lintel = DOOR
    pillar, last = WINDOWS[1]
    mural = Mural(model, "culebra-studio.webp", WIDTH, PICTURE)
    for patch in (
        (0, left, PAVEMENT, TOP), (left, right, lintel, SILL), (left, right, HEAD, TOP), (right, pillar, PAVEMENT, TOP),
        (pillar, WIDTH, PAVEMENT, SILL), (pillar, last, HEAD, TOP), (last, WIDTH, SILL, TOP),
    ):
        mural.patch(*patch, 0.06, shift=(0, -PAVEMENT))
    return mural


def shells(room):
    left, right, lintel = DOOR
    edge = SHOP[1][0]
    holes = ((edge - right, edge - left, FLOOR, lintel), (edge - right, edge - left, SILL, HEAD), (edge - WINDOWS[1][1], edge - WINDOWS[1][0], SILL, HEAD))
    (front_wall, width), (right_wall, side), (back_wall, across), (left_wall, far_side) = wall_frames(room, SHOP)
    # The door and the window above it share their sides, so that stretch is drawn apart.
    plain_wall(front_wall, edge - right, FLOOR, CEILING, CHARCOAL, holes[2:])
    plain_wall(front_wall.at(edge - right, 0), right - left, lintel, SILL, CHARCOAL)
    plain_wall(front_wall.at(edge - right, 0), right - left, HEAD, CEILING, CHARCOAL)
    plain_wall(front_wall.at(edge - left, 0), width - edge + left, FLOOR, CEILING, CHARCOAL)
    plain_wall(right_wall, side, FLOOR, CEILING, CHARCOAL)
    plain_wall(left_wall, far_side, FLOOR, CEILING, CHARCOAL)
    plain_wall(back_wall, across, FLOOR, CEILING, PLASTER)
    flat_floor(room, [(left, -0.06), (right, -0.06), (right, 0.25), (left, 0.25)], FLOOR, CONCRETE)
    flat_floor(room, SHOP, FLOOR, CONCRETE)
    flat_ceiling(room, SHOP, CEILING, srgb("55565c"))


def shop(room, lights):
    _, (right_wall, _), (back_wall, _), (left_wall, _) = wall_frames(room, SHOP)
    looks = ((srgb("c43b52"), BLACK, WHITE), (RED, WHITE, WHITE), (BLACK, srgb("4f7ea6"), YELLOW))
    for (u, v), look in zip(MANNEQUINS, looks):
        mannequin(room.at(u, v, FLOOR), *look)
    for i, (u, v, length) in enumerate(ISLANDS):
        clothes_rail(room.at(u, v, FLOOR), length, i)
    # Jackets on the left, with a rail below them.
    grid_panel(left_wall, 1.2, 6.2, 1.55, 3.2)
    for i, drawing in enumerate((WHITE, srgb("f08a24"), PINK, YELLOW, RED)):
        hung_jacket(left_wall, 1.7 + i * 1.0, 1.9 + 0.55 * (i % 2), drawing)
    clothes_rail(left_wall.at(2.2, -0.35, FLOOR), 2.2, 4)
    # Shirts and caps on the right, behind the counter.
    grid_panel(right_wall, 0.5, 5.9, 1.3, 3.3)
    for i, (color, drawing) in enumerate(((BLACK, RED), (WHITE, BLACK), (RED, WHITE), (srgb("1f3fa8"), WHITE), (BLACK, YELLOW))):
        hung_shirt(right_wall, 1.1 + i * 1.05, 2.45, color, drawing)
    for i in range(8):
        cap(right_wall.at(1.0 + i * 0.6, -0.12, 2.1 - 0.35 * (i % 2)), (WHITE, RED, BLACK, srgb("4f7ea6"))[i % 4])
    counter(right_wall.at(0, 0, FLOOR))
    words = printed(back_wall, "CULEBRA", 4.9, 2.6, 0.42, RED, 0.03)
    printed(back_wall, "STUDIO", 4.9, 2.0, 0.42, BLACK, 0.03)
    panel(back_wall, [(4.93, 1.88), (words - 0.2, 1.88), (words - 0.2, 1.92), (4.93, 1.92)], RED, 0.03)
    clothes_rail(back_wall.at(6.3, -0.4, FLOOR), 2.8, 9)
    screen_press(room.at(*PRESS, FLOOR))
    for z in (0.9, 1.4, 1.9, 2.4):
        box(back_wall, (0.5, -0.36, z), (4.1, -0.02, z + 0.03), BLACK, underside=True)
        folded_shirts(back_wall.at(2.3, -0.19, z + 0.03), 3.4, int(z * 4))
    lights.tube([(1.3, 0.0, 2.2), (3.9, 0.0, 2.2)], DAY, 1.1, 1.7)


def counter(wall):
    left, right, near, far = COUNTER
    box(wall, (left, -far, 0), (right, -near, 1.0), BLACK)
    box(wall, (left - 0.05, -far - 0.05, 1.0), (right + 0.05, -near + 0.05, 1.05), srgb("b98a56"), underside=True)
    box(wall, (left + 0.25, -far + 0.1, 1.05), (left + 0.6, -near - 0.1, 1.09), BLACK)
    box(wall, (left + 0.3, -near - 0.16, 1.09), (left + 0.56, -near - 0.13, 1.38), BLACK)
    for i, color in enumerate((YELLOW, RED, WHITE, PINK, srgb("7ed0a8"), BLACK)):
        box(wall, (right - 0.9 + i * 0.13, -far + 0.1, 1.05), (right - 0.8 + i * 0.13, -far + 0.22, 1.12), color)


def ceiling_lamps(room, glow, lights):
    """Bare fluorescent tubes that hang on wires."""
    for u, v in ((1.6, 2.0), (5.6, 2.0), (0.2, 4.6), (4.2, 4.6)):
        z = 3.5
        box(room, (u - 0.75, v - 0.05, z), (u + 0.75, v + 0.05, z + 0.05), WHITE)
        glow.face([(u - 0.72, v + 0.035, z - 0.01), (u + 0.72, v + 0.035, z - 0.01), (u + 0.72, v - 0.035, z - 0.01), (u - 0.72, v - 0.035, z - 0.01)], WHITE)
        for du in (-0.6, 0.6):
            beam(room, (u + du, v, z + 0.05), (u + du, v, CEILING), 0.01, BLACK, sides=3, caps=False)
        lights.tube([(u - 0.7, v, z - 0.1), (u + 0.7, v, z - 0.1)], COOL, 1.0, 2.0)


def walkable():
    left, right, lintel = DOOR
    VENUE.opening([(-0.1, -0.9), (8.75, -0.9), (8.75, 0.15), (-0.1, 0.15)], top=TOP)
    VENUE.clear([(-0.5, -7.5), (9.0, -7.5), (9.0, -0.2), (-0.5, -0.2)])
    VENUE.dig([(0.0, 0.3), (8.4, 0.3), (6.35, 6.15), (-3.0, 6.15)])
    VENUE.room(SHOP, FLOOR, CEILING, [0.95, 0.97, 1.0])
    VENUE.floor(*((*point, FLOOR) for point in SHOP))
    VENUE.floor((left, -0.5, PAVEMENT), (right, -0.5, PAVEMENT), (right, 0.0, FLOOR), (left, 0.0, FLOOR))
    VENUE.floor((left, 0.0, FLOOR), (right, 0.0, FLOOR), (right, 0.3, FLOOR), (left, 0.3, FLOOR))
    VENUE.partition((0, 0.1), (left, 0.1), FOOT, TOP)
    VENUE.partition((right, 0.1), (WIDTH, 0.1), FOOT, TOP)
    VENUE.partition((left, 0.1), (right, 0.1), lintel, TOP)
    for a, b in ((SHOP[1], SHOP[2]), (SHOP[2], SHOP[3]), (SHOP[3], SHOP[0])):
        VENUE.partition(a, b, FOOT, CEILING)
    furniture()
    people()


def furniture():
    VENUE.obstacle(plan_box(RIGHT, *COUNTER), FLOOR, 1.05)
    for u, v, length in ISLANDS:
        VENUE.obstacle(box_plan(u, v, length, 0.5), FLOOR, 1.5)
    for u, v in MANNEQUINS:
        VENUE.obstacle(box_plan(u, v, 0.45, 0.45), FLOOR, 1.6)
    VENUE.obstacle(plan_box(beside(SHOP[0], SHOP[3]), 1.1, 3.3, 0, 0.6), FLOOR, 1.5)
    VENUE.obstacle(box_plan(3.25, 5.8, 2.8, 0.5), FLOOR, 1.5)
    VENUE.obstacle(box_plan(*PRESS, 1.5, 1.5), FLOOR, 1.4)
    VENUE.obstacle(box_plan(-0.75, 6.0, 3.6, 0.4), FLOOR, 2.4)

def people():
    VENUE.patron(*RIGHT(3.9, 0.4), FLOOR, RIGHT(3.9, 2))
    VENUE.patron(*RIGHT(3.6, 1.95), FLOOR, RIGHT(3.6, 0.5))
    for spot, towards in (((2.8, 4.15), (2.8, 3.3)), ((0.5, 2.6), (-0.9, 2.5)), ((4.7, 4.75), (4.7, 3.9)), ((0.55, 5.3), PRESS)):
        VENUE.patron(*spot, FLOOR, towards)
