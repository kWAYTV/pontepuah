"""The stretch of the town wall that keeps its pointed merlons, over the hanging garden of Rúa Arcebispo Malvar."""
from shapes.facades import guard_rail
from shapes.model import Model
from shapes.outlines import edges
from shapes.palette import GRANITE_DARK, srgb
from shapes.rubble import rubble_wall
from shapes.solids import box, ellipsoid, lathe, prism
from shapes.walls import along, panel
from sites.ground import Ground
from sites.site import Site
from sites.walkway import plan_of, solid

# u runs along the street from north to south as seen from it, v up the slope.
world = plan_of((-305.4, -270.4), (-299.6, -246.6))
LENGTH, WALL, THICKNESS = 24.4, 4.6, 1

SITE = Site(x=-303.5, z=-258.5, references=[], collision=[solid(world, [(0, 0), (LENGTH, 0), (LENGTH, WALL + THICKNESS), (0, WALL + THICKNESS)])])
GROUND = Ground("muralla-arcebispo-malvar", SITE)

# Heights are metres above the sea.
FOOT = 11.5
GARDEN = 16.2
PARAPET = 19.4
HEDGE = srgb("6a8439")
CYPRESS = (srgb("33502f"), srgb("3d5c37"))
SHRUB = srgb("9a9a45")
IVY = srgb("4c6a35")
FLOWERS = srgb("6d4fae")
SOIL = srgb("5c6b3a")


def build():
    model = Model()
    plan, _ = along(model, SITE.local(*world(0, 0)), SITE.local(*world(10, 0)), -GROUND.foot)
    rubble_wall(plan, LENGTH, 0.6, FOOT, lambda u: GARDEN, seed=4, course=0.5, block=0.95, back=False)
    prism(plan, [(0, 0.5), (LENGTH, 0.5), (LENGTH, WALL), (0, WALL)], FOOT, GARDEN - 0.05, SOIL)
    box(plan, (0.1, 0.25, GARDEN - 0.1), (LENGTH - 0.1, 0.95, GARDEN + 0.85), HEDGE)
    guard_rail(plan, 0, LENGTH, 1.3, GARDEN, 1.5, 0.22)
    upper = plan.at(0, WALL)
    rubble_wall(upper, LENGTH, THICKNESS, GARDEN - 0.3, lambda u: PARAPET, seed=8, course=0.45, block=0.8, mossy=False)
    box(upper, (0, -0.12, PARAPET - 0.62), (LENGTH, 0, PARAPET - 0.45), GRANITE_DARK, underside=True)
    for i in range(7):
        merlon(upper.at(1.7 + i * 3.5, 0.45, PARAPET))
    for u, width, height in ((2.4, 3.6, 2.6), (13, 2.4, 1.8), (20.5, 2, 2.2)):
        top = PARAPET - 0.1
        panel(upper, [(u - width / 2, top - height * 0.6), (u - width * 0.2, top - height), (u + width * 0.35, top - height * 0.8), (u + width / 2, top - height * 0.3), (u + width * 0.3, top), (u - width * 0.4, top)], IVY, 0.13)
        for k in range(9):
            x, z = (k * 7 % 9 - 4) * width * 0.09, 0.3 + (k * 5 % 9) * height * 0.075
            panel(upper, [(u + x - 0.07, top - z), (u + x + 0.07, top - z), (u + x, top - z + 0.12)], FLOWERS, 0.15)
    for u in (3.4, 10.2, 16.6):
        lathe(plan.at(u, 3.2, GARDEN), [(0.3, -0.1), (0.95, 0.8), (1.05, 3), (0.8, 5.6), (0, 7.4)], 7, CYPRESS[u > 9])
    for u, size, color in ((1, 0.9, SHRUB), (6.6, 1.1, SHRUB), (13.2, 1.2, SHRUB), (19.8, 0.8, HEDGE), (22.6, 0.9, HEDGE)):
        ellipsoid(plan, (u, 2.6, GARDEN + size * 0.7), (size * 1.1, size * 0.8, size), color, rings=4, sides=7)
    return {"muralla-arcebispo-malvar": model}


def merlon(at):
    """A block that narrows into a blunt wedge, worn by the weather."""
    low = [(-0.52, -0.42), (0.52, -0.42), (0.52, 0.42), (-0.52, 0.42)]
    high = [(-0.4, -0.34), (0.4, -0.34), (0.4, 0.34), (-0.4, 0.34)]
    color = srgb("8d8370")
    for (a, b), (c, d) in zip(edges(low), edges(high)):
        at.face([(*a, 0), (*b, 0), (*d, 0.65), (*c, 0.65)], color)
    peak = [(0, -0.12, 1.3), (0, 0.12, 1.3)]
    corners = [(*p, 0.65) for p in high]
    at.face([corners[0], corners[1], peak[0]], color)
    at.face([corners[2], corners[3], peak[1]], color)
    at.face([corners[1], corners[2], peak[1], peak[0]], color)
    at.face([corners[3], corners[0], peak[0], peak[1]], color)
