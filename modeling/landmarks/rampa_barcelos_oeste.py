"""The ramp to the car park on the side of the school."""
from landmarks.car_park_ramp import Ramp
from sites.ground import Ground
from sites.site import Site

SITE = Site(x=280, z=8)
RAMP = Ramp(Ground("rampa-barcelos-oeste", SITE), (280.5, -5.0), (271.05, 22.4), 7.6, 3.5)


def build():
    return {"rampa-barcelos-oeste": RAMP.build()}
