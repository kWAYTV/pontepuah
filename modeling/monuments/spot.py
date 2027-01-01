"""Where a monument stands."""
from dataclasses import dataclass


@dataclass
class Spot:
    """`heading` is where its front looks: degrees from east, clockwise seen from above. `above` is how high over the street it stands."""

    lat: float
    lon: float
    heading: float
    radius: float
    height: float
    above: float = 0
