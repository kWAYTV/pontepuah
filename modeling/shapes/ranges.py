"""Plain ranges of old buildings: straight walls, rows of windows and a tiled roof."""
from shapes.facades import DARK_FRAME, GLASS, GRANITE_LIGHT, sash_window
from shapes.outlines import rectangle
from shapes.palette import GRANITE
from shapes.solids import prism
from shapes.tiled_roofs import pitched_roof


def tiled_range(plan, ring, foot, eaves, slope=0.42, color=GRANITE, overhang=0.45, gables=(), row=1.8):
    prism(plan, ring, foot, eaves, color, lid=False)
    pitched_roof(plan, ring, eaves, slope, overhang=overhang, gables=gables, row=row, wall=color)


def window_grid(wall, middles, sills, width=1.05, height=1.6, panes=(3, 4), frame=DARK_FRAME, glass=GLASS, border=0.16, bar=0.07):
    """The same window at every middle and on every sill."""
    for u in middles:
        for v in sills:
            sash_window(wall, rectangle(width, height, u, v), panes, frame, glass, bar, border, GRANITE_LIGHT)


def spread(length, count):
    """The middles of `count` equal bays."""
    return [length * (i + 0.5) / count for i in range(count)]
