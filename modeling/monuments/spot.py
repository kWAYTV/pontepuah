"""Where a monument stands."""
from dataclasses import dataclass


@dataclass
class Spot:
    """`heading` is where its front looks: degrees from east, clockwise seen from above."""

    lat: float
    lon: float
    heading: float
    radius: float
    height: float
