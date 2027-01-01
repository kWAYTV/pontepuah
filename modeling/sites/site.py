"""Where a landmark stands in the world, and its real ground plan."""
import json
from dataclasses import dataclass, field
from pathlib import Path

FOOTPRINTS = json.loads(Path(__file__).with_name("footprints.json").read_text(encoding="utf-8"))


@dataclass
class Site:
    """Game coordinates in metres: x east, z south."""

    x: float
    z: float
    references: list = field(default_factory=list)
    collision: list = field(default_factory=list)
    deck: float | None = None
    floors: list = field(default_factory=list)
    rails: list = field(default_factory=list)
    cellar: list = field(default_factory=list)

    def local(self, x, z):
        """A world point as the model's east and north."""
        return x - self.x, self.z - z

    def ring(self, points):
        return [self.local(x, z) for x, z in points]

    def placement(self, model_id):
        placement = {"id": model_id, "x": self.x, "z": self.z, "references": self.references, "collision": self.collision}
        if self.deck is not None:
            placement |= {"absoluteHeight": True, "deck": self.deck}
        for name, shapes in (("floors", self.floors), ("rails", self.rails), ("cellar", self.cellar)):
            if shapes:
                placement[name] = shapes
        return placement


def footprint(landmark):
    """Rings of the building's parts in game coordinates."""
    return [part["outer"] for part in FOOTPRINTS[landmark]]
