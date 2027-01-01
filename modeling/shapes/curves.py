"""Smooth curves through a few points, used to draw bodywork and statues."""


def curve(points):
    """A function through (x, y) points, in any order, that never swings past them."""
    points = sorted(points)
    xs, ys = zip(*points)
    spans = [b - a for a, b in zip(xs, xs[1:])]
    slopes = [(b - a) / span for a, b, span in zip(ys, ys[1:], spans)]
    tangents = [slopes[0], *(_between(*pair) for pair in zip(slopes, slopes[1:])), slopes[-1]]

    def at(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = max(k for k, start in enumerate(xs) if start <= x)
        t, h = (x - xs[i]) / spans[i], spans[i]
        start = (1 + 2 * t) * (1 - t) ** 2 * ys[i] + t * (1 - t) ** 2 * h * tangents[i]
        end = t * t * (3 - 2 * t) * ys[i + 1] - t * t * (1 - t) * h * tangents[i + 1]
        return start + end

    return at


def _between(before, after):
    return 0 if before * after <= 0 else 2 * before * after / (before + after)
