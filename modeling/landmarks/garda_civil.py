"""Comandancia of the Garda Civil: long pale offices under a thin slab towards the river, two curved and bent blocks of homes, and a guard house at the gate."""
from random import Random

from landmarks import garda_civil_homes as homes
from landmarks import garda_civil_offices as offices
from landmarks import garda_civil_fence as fence
from shapes.model import Model
from sites.ground import Ground
from sites.site import Site

SITE = Site(x=-640, z=-600, references=["8785001NG2988N"], collision=[offices.BASE, *homes.solids(), *fence.solids()])
GROUND = Ground("garda-civil", SITE)


def build():
    model = Model()
    chance = Random(3)
    offices.draw(model, SITE, GROUND, chance)
    homes.draw(model, SITE, GROUND, chance)
    fence.draw(model, SITE, GROUND)
    return {"garda-civil": model}
