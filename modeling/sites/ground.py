"""The lie of the land around a landmark, as the game draws it, so that steps and walls meet the street."""
import json
from math import floor
from pathlib import Path

GROUNDS = json.loads(Path(__file__).with_name("grounds.json").read_text(encoding="utf-8"))


class Ground:
    """Heights every `step` metres. Game coordinates in, metres above the foot of the model out."""

    def __init__(self, landmark, site):
        patch = GROUNDS[landmark]
        self.x, self.z, self.step, self.rows = patch["x"], patch["z"], patch["step"], patch["heights"]
        self.site = site
        self.foot = round(self._blend(site.x, site.z), 2)

    def at(self, x, z):
        """On the drawn surface: every square of the grid is split along its flatter diagonal."""
        (nw, ne, sw, se), across, down = self._square(x, z)
        if abs(_units(nw) - _units(se)) < abs(_units(ne) - _units(sw)):
            if across > down:
                height = nw + (ne - nw) * across + (se - ne) * down
            else:
                height = nw + (se - sw) * across + (sw - nw) * down
        elif across + down <= 1:
            height = nw + (ne - nw) * across + (sw - nw) * down
        else:
            height = se + (sw - se) * (1 - across) + (ne - se) * (1 - down)
        return height - self.foot

    def under(self, point):
        """Below a point given as the model's east and north."""
        return self.at(self.site.x + point[0], self.site.z - point[1])

    def stand(self, model, x, z, heading=90):
        """A frame on the ground whose front, -y, looks that way: 0 is east and 90 is south."""
        return model.at(x - self.site.x, self.site.z - z, self.at(x, z), 90 - heading)

    def lowest(self, ring):
        return min(self.under(point) for point in ring)

    def _blend(self, x, z):
        (nw, ne, sw, se), across, down = self._square(x, z)
        top, bottom = nw + (ne - nw) * across, sw + (se - sw) * across
        return top + (bottom - top) * down

    def _square(self, x, z):
        column, row = (x - self.x) / self.step, (z - self.z) / self.step
        c, r = int(column), int(row)
        above, below = self.rows[r], self.rows[r + 1]
        return (above[c], above[c + 1], below[c], below[c + 1]), column - c, row - r


def _units(height):
    """The game's files keep whole decimetres."""
    return floor(height * 10 + 0.5)
