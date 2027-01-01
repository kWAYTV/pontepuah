"""Words and emblems painted on the bodywork, which read correctly from wherever they are seen."""
from shapes.carving import FRONT, REAR, SIDE, TOP
from shapes.lettering import ADVANCE, LETTERS
from shapes.outlines import circle, rectangle
from shapes.palette import srgb

RED, YELLOW = ("paint", srgb("b3231f")), ("paint", srgb("edb92a"))
# Which way the words run as seen on each part of the body.
ONWARDS = {FRONT: 1, REAR: -1}


def words(shell, view, text, middle, foot, height, skin, over, stroke=0.36):
    """`middle` and `foot` are (along, up) on the sides, front and rear. On the bonnet, `foot` is the edge of the words nearest to the front."""
    unit = height / 4
    width = (len(text) * ADVANCE - (ADVANCE - 2)) * unit
    for i, letter in enumerate(text):
        for x0, z0, x1, z1 in LETTERS.get(letter, ()):
            length = ((x1 - x0) ** 2 + (z1 - z0) ** 2) ** 0.5
            ax, az = (x1 - x0) / length * stroke, (z1 - z0) / length * stroke
            corners = [(x0 - ax + az, z0 - az - ax), (x1 + ax + az, z1 + az - ax), (x1 + ax - az, z1 + az + ax), (x0 - ax - az, z0 - az + ax)]
            _stroke(shell, view, [(i * ADVANCE * unit + x * unit - width / 2, z * unit) for x, z in corners], middle, foot, skin, over)


def spanish_flag(shell, view, middle, foot, width, height, over, after=0):
    """`after` moves it along the reading direction, to close a word centred on `middle`."""
    for low, high, skin in ((0, 0.28, RED), (0.28, 0.72, YELLOW), (0.72, 1, RED)):
        _stroke(shell, view, [(after - width / 2, low * height), (after + width / 2, low * height), (after + width / 2, high * height), (after - width / 2, high * height)], middle, foot, skin, over)


def _stroke(shell, view, outline, middle, foot, skin, over):
    if view == SIDE:
        shell.draw(SIDE, [(middle + u, foot + v) for u, v in outline], skin, over=over, reach=lambda p: p.y < 0)
        shell.draw(SIDE, [(middle - u, foot + v) for u, v in outline], skin, over=over, reach=lambda p: p.y > 0)
    elif view == TOP:
        shell.draw(TOP, [(foot - v, middle + u) for u, v in outline], skin, over=over)
    else:
        shell.draw(view, [(middle + ONWARDS[view] * u, foot + v) for u, v in outline], skin, over=over)


def round_arms(shell, view, u, v, radius, rim, field, charge, over):
    """A city or corps badge: a ring, its field and a crowned shield."""
    shell.draw(view, circle(radius, 12, u, v), rim, over=over)
    shell.draw(view, circle(radius * 0.74, 12, u, v), field, over=rim)
    if view == TOP:
        shell.draw(view, rectangle(radius * 0.6, radius * 0.7, u, v - radius * 0.35), charge, over=field)
    else:
        shell.draw(view, [(u - radius * 0.35, v + radius * 0.35), (u - radius * 0.35, v - radius * 0.2), (u, v - radius * 0.5), (u + radius * 0.35, v - radius * 0.2), (u + radius * 0.35, v + radius * 0.35)], charge, over=field)


def checks(shell, start, end, low, high, count, skin, over):
    """A band of alternating slanted blocks along both sides."""
    step = (end - start) / count
    middle = (low + high) / 2
    for i in range(count):
        for a, b, shift in ((low, middle, 0), (middle, high, 0.5)):
            left = start + (i + shift) * step
            shell.draw(SIDE, [(left, a), (left + step / 2, a), (left + step / 2, b), (left, b)], skin, over=over)
