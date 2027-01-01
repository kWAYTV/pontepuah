"""The two blocks where the families of the Garda Civil live: five floors of small windows under a folded metal roof, one of them curved."""
from shapes.outlines import rectangle
from shapes.palette import GLASS, WHITE, srgb
from shapes.solids import prism
from shapes.walls import along, panel

# Pairs of points on the street side and on the yard side of each block, with the street side on the right of the way they run.
CURVED = [
    ((-639.35, -646.5), (-643.82, -634.66)), ((-671.83, -655.37), (-674.33, -642.95)), ((-676.02, -655.71), (-677.2, -642.95)),
    ((-681.02, -655.51), (-680.5, -642.8)), ((-687.2, -654.64), (-684.5, -642.2)), ((-694.22, -652.82), (-690.48, -640.77)),
]
BENT = [((-702.99, -634.82), (-690.57, -634.64)), ((-703.79, -579.98), (-691.2, -588.5)), ((-669.37, -567.01), (-664.98, -578.63))]
# Covered ways along the yard, one floor high, and the shafts that climb beside them.
PORCHES = [
    [(-690.67, -628.14), (-690.94, -609.44), (-689.24, -609.41), (-688.96, -628.11)],
    [(-690.97, -602.94), (-691.18, -592.94), (-688.8, -592.91), (-689.34, -602.94)],
    [(-687.12, -586.99), (-676.39, -584.75), (-675.9, -582.8), (-686.28, -586.2)],
    [(-647.68, -635.67), (-648.3, -633.43), (-674.64, -640.62), (-674.33, -642.95)],
]
SHAFTS = [
    [(-689.3, -604.92), (-689.34, -602.91), (-691.03, -602.94), (-691, -604.94)], [(-689.03, -623.62), (-689.06, -621.61), (-690.76, -621.64), (-690.73, -623.64)],
    [(-674.53, -584.05), (-675.13, -582.46), (-676.99, -583.17), (-676.39, -584.75)], [(-653.63, -635.53), (-655.57, -636.03), (-655.13, -637.7), (-653.19, -637.17)],
    [(-669.36, -639.82), (-671.3, -640.33), (-670.86, -642), (-668.91, -641.47)], [(-683.49, -640.68), (-685.47, -640.38), (-685.71, -641.98), (-683.74, -642.37)],
]
FOOT, FLOOR = 5.9, 2.85
EAVES, RIDGE = 19.5, 22.2
BAND, BAND_HEIGHT = 18.1, 1
RENDER = srgb("c6c9be")
JOINT = srgb("9fa39a")
METAL, SEAM = srgb("c9cfd2"), srgb("aeb5b9")
ROOFS = [srgb("b3b9be"), srgb("c8cccd")]
BLIND = srgb("e4e5e1")
FRAME = srgb("9aa09f")
PORCH = srgb("a9aca6")


def solids():
    return [[*[outer for outer, _ in block], *[inner for _, inner in reversed(block)]] for block in (CURVED, BENT)] + [*PORCHES, *SHAFTS]


def draw(model, site, ground, chance):
    foot = -ground.foot
    for block in (CURVED, BENT):
        outer, inner = ([site.local(*pair[side]) for pair in block] for side in (0, 1))
        sides = [*zip(outer, outer[1:]), *zip(inner[::-1], inner[-2::-1])]
        for start, end in sides:
            facade(*along(model, start, end, foot), chance)
        for start, end in ((inner[0], outer[0]), (outer[-1], inner[-1])):
            gable(*along(model, start, end, foot))
        roof(model.at(0, 0, foot), outer, inner)
    at = model.at(0, 0, foot)
    for ring in PORCHES:
        prism(at, site.ring(ring), FOOT - 1.5, FOOT + 2.8, PORCH)
    for ring in SHAFTS:
        prism(at, site.ring(ring), FOOT - 1.5, EAVES + 0.4, METAL)


def facade(wall, length, chance):
    wall.face([(0, 0, FOOT - 1.5), (length, 0, FOOT - 1.5), (length, 0, EAVES), (0, 0, EAVES)], RENDER)
    bays = max(1, round(length / 3.7))
    width = length / bays
    for bay in range(bays):
        u = (bay + 0.5) * width
        for floor in range(4):
            v = FOOT + 0.95 + floor * FLOOR
            panel(wall, rectangle(1.35, 1.25, u, v), WHITE, 0.03)
            closed = chance.choice((0, 0, 0.45, 1))
            if closed < 1:
                panel(wall, rectangle(1.15, 1.05 * (1 - closed), u, v + 0.1), GLASS, 0.05)
            if closed:
                panel(wall, rectangle(1.15, 1.05 * closed, u, v + 0.1 + 1.05 * (1 - closed)), BLIND, 0.06)
        if bay % 2 == 0 and bay:
            panel(wall, rectangle(0.07, EAVES - FOOT, bay * width, FOOT), JOINT, 0.02)
        for k in range(3):
            color = chance.choice((GLASS, GLASS, BLIND))
            panel(wall, rectangle(width / 3 - 0.12, BAND_HEIGHT, (bay + (k + 0.5) / 3) * width, BAND), color, 0.05)
    panel(wall, rectangle(length, BAND_HEIGHT + 0.2, length / 2, BAND - 0.1), FRAME, 0.03)


def gable(wall, length):
    """The ends are clad in standing sheets up to the folded roof."""
    middle = length / 2
    wall.face([(0, 0, FOOT - 1.5), (length, 0, FOOT - 1.5), (length, 0, EAVES), (middle, 0, RIDGE), (0, 0, EAVES)], METAL)
    for i in range(1, 12):
        u = length * i / 12
        top = RIDGE - (RIDGE - EAVES) * abs(u - middle) / middle
        panel(wall, rectangle(0.06, top - FOOT, u, FOOT), SEAM, 0.02)


def roof(at, outer, inner):
    ridge = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(outer, inner)]
    for i in range(len(outer) - 1):
        for eaves, turned, color in ((outer, False, ROOFS[0]), (inner, True, ROOFS[1])):
            (x0, y0), (x1, y1) = eaves[i], eaves[i + 1]
            (x2, y2), (x3, y3) = ridge[i + 1], ridge[i]
            face = [(x0, y0, EAVES), (x1, y1, EAVES), (x2, y2, RIDGE), (x3, y3, RIDGE)]
            at.face(face[::-1] if turned else face, color)
            count = max(1, round(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 / 3))
            for k in range(1, count):
                seam = []
                for share in (k / count, (k + 0.05) / count):
                    low = (x0 + (x1 - x0) * share, y0 + (y1 - y0) * share, EAVES + 0.03)
                    high = (x3 + (x2 - x3) * share, y3 + (y2 - y3) * share, RIDGE + 0.03)
                    seam.append((low, high))
                line = [seam[0][0], seam[1][0], seam[1][1], seam[0][1]]
                at.face(line[::-1] if turned else line, SEAM)
