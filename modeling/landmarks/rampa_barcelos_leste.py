"""The ramp to the car park under the big plane trees, off the street on the east side."""
from landmarks.car_park_ramp import Ramp
from sites.ground import Ground
from sites.site import Site

SITE = Site(x=360, z=-38)
RAMP = Ramp(Ground("rampa-barcelos-leste", SITE), (360.6, -28.5), (365.5, -44.7), 7, 3)


def build():
    return {"rampa-barcelos-leste": RAMP.build()}
