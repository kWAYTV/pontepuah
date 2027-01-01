"""The terrace under red awnings at the west end of the Praza de Barcelos. The aerial photo shows the awnings; the tables are a guess."""
from shapes.palette import WHITE, srgb
from shapes.printed import printed
from shapes.solids import beam
from venues.cafe_furniture import plastic_chair, square_table

AWNING, AWNING_SHADE, POST = srgb("b3261f"), srgb("8f1d18"), srgb("8c2a25")
TABLE, CHAIR = srgb("2b2b2d"), srgb("8f9397")
LENGTH, DEPTH = 7.2, 3.8
EAVES, RIDGE, VALANCE = 2.4, 2.95, 0.3
POSTS = [(u, v) for u in (-LENGTH / 2 + 0.1, 0, LENGTH / 2 - 0.1) for v in (-DEPTH / 2 + 0.1, DEPTH / 2 - 0.1)]
# A path crosses the terrace from corner to corner, between the tables.
TABLES = [(-2.6, -1), (-0.6, -1.15), (0.7, 1.2), (2.6, 1.15)]


def red_terrace(model, name):
    """Two long awnings that meet in the middle, with the name on both sides."""
    for u, v in POSTS:
        beam(model, (u, v, -0.4), (u, v, EAVES + 0.05), 0.045, POST, sides=8)
    for turn in (0, 180):
        side = model.at(0, 0, 0, turn)
        slope(side)
        printed(side.at(0, -DEPTH / 2), name, -0.45, EAVES - VALANCE + 0.07, 0.17, WHITE, 0.01)
    for u, v in TABLES:
        spot = model.at(u, v)
        square_table(spot, TABLE)
        for turn in (90, 270):
            plastic_chair(spot.at(0, 0, 0, turn).at(0, 0.6), CHAIR)


def slope(side):
    half, edge = LENGTH / 2, -DEPTH / 2
    top = [(-half, edge, EAVES), (half, edge, EAVES), (half, 0, RIDGE), (-half, 0, RIDGE)]
    front = [(-half, edge, EAVES - VALANCE), (half, edge, EAVES - VALANCE), (half, edge, EAVES), (-half, edge, EAVES)]
    end = [(half, edge, EAVES), (half, -edge, EAVES), (half, 0, RIDGE)]
    for cloth in (top, front, end):
        side.face(cloth, AWNING)
        side.face([(x, y, z - 0.01) if cloth is top else (x - 0.01 * (cloth is end), y + 0.01 * (cloth is front), z) for x, y, z in reversed(cloth)], AWNING_SHADE)
