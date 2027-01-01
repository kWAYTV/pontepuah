import { Group } from 'three'
import type { LandmarkRecord } from '../../city-format/city.ts'
import type { WallCollisions } from '../buildings/wall-collisions.ts'
import type { ModelLibrary } from '../models/model-library.ts'
import { segmentsOf } from './landmark-walls.ts'

/** Taller monuments are seen from afar, so they never disappear. */
const TALL = 12

/** The buildings and monuments everyone in Pontevedra knows, modelled by hand. */
export class Landmarks extends Group {
  private readonly statues: Group[] = []
  private readonly detailDistance: number

  constructor(records: LandmarkRecord[], models: ModelLibrary, walls: WallCollisions, detailDistance: number) {
    super()
    this.detailDistance = detailDistance
    for (const record of records) {
      const { id, x, y, z, heading = 0, height } = record
      walls.add(id, segmentsOf(record), 0, 0)
      models
        .load(id)
        .then((model) => {
          model.position.set(x, y, z)
          model.rotation.y = (-heading * Math.PI) / 180
          this.add(model)
          if (height !== undefined && height < TALL) this.statues.push(model)
        })
        .catch((error) => console.error(`The landmark ${id} did not load`, error))
    }
  }

  showStatuesNear(x: number, z: number) {
    for (const statue of this.statues) {
      statue.visible = Math.hypot(statue.position.x - x, statue.position.z - z) < this.detailDistance
    }
  }
}
