import { Group } from 'three'
import type { LandmarkRecord } from '../../city-format/city.ts'
import type { ModelLibrary } from '../models/model-library.ts'

/** Far enough to see through the door by the time it is in sight. */
const SHOWN_WITHIN = 55

/** What there is behind the doors of the landmarks that are open. It is only downloaded when someone comes near. */
export class LandmarkInsides extends Group {
  private readonly open: LandmarkRecord[]
  private readonly shown = new Map<string, Group>()
  private readonly models: ModelLibrary

  constructor(open: LandmarkRecord[], models: ModelLibrary) {
    super()
    this.models = models
    this.open = open
  }

  showNear(playerX: number, playerZ: number) {
    for (const { id, x, y, z } of this.open) {
      const isNear = Math.hypot(x - playerX, z - playerZ) < SHOWN_WITHIN
      const known = this.shown.get(id)
      if (known) known.visible = isNear
      else if (isNear) {
        const place = new Group()
        place.position.set(x, y, z)
        this.shown.set(id, place)
        this.add(place)
        this.models
          .loadLit(`${id}-inside`)
          .then((model) => place.add(model))
          .catch((error) => console.error(`The inside of ${id} did not load`, error))
      }
    }
  }
}
