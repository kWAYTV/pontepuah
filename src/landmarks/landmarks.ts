import { Group } from 'three'
import type { LandmarkRecord } from '../../city-format/city.ts'
import type { WallCollisions } from '../buildings/wall-collisions.ts'
import type { ModelLibrary } from '../models/model-library.ts'
import { segmentsOf } from './landmark-walls.ts'

/** Lower monuments are too small to see from afar. */
const TALL = 12
/** Statues are downloaded a little before they are shown. */
const AHEAD = 1.5

/** The buildings and monuments everyone in Pontevedra knows, modelled by hand. Each one is downloaded when the player gets near. */
export class Landmarks extends Group {
  private readonly waiting: Set<LandmarkRecord>
  private readonly statues: Group[] = []
  private readonly models: ModelLibrary
  private readonly viewDistance: number
  private readonly detailDistance: number

  constructor(records: LandmarkRecord[], models: ModelLibrary, walls: WallCollisions, viewDistance: number, detailDistance: number) {
    super()
    this.waiting = new Set(records)
    this.models = models
    this.viewDistance = viewDistance
    this.detailDistance = detailDistance
    for (const record of records) walls.add(record.id, segmentsOf(record), 0, 0)
  }

  showNear(x: number, z: number) {
    for (const record of this.waiting) {
      const reach = isStatue(record) ? this.detailDistance * AHEAD : this.viewDistance
      if (distanceTo(record, x, z) < reach) this.bring(record)
    }
    for (const statue of this.statues) statue.visible = distanceTo(statue.position, x, z) < this.detailDistance
  }

  private bring(record: LandmarkRecord) {
    const { id, x, y, z, heading = 0 } = record
    this.waiting.delete(record)
    this.models
      .load(id)
      .then((model) => {
        model.position.set(x, y, z)
        model.rotation.y = (-heading * Math.PI) / 180
        this.add(model)
        if (isStatue(record)) this.statues.push(model)
      })
      .catch((error) => console.error(`The landmark ${id} did not load`, error))
  }
}

function isStatue({ height }: LandmarkRecord): boolean {
  return height !== undefined && height < TALL
}

function distanceTo(place: { x: number; z: number }, x: number, z: number): number {
  return Math.hypot(place.x - x, place.z - z)
}
