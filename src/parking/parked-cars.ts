import { Group } from 'three'
import { PARKED_KINDS, type ParkedKind } from '../../city-format/city.ts'
import { addWallSegment } from '../buildings/wall-segments.ts'
import type { WallCollisions } from '../buildings/wall-collisions.ts'
import { DistantCars } from '../driving/distant-cars.ts'
import type { VehiclePose } from '../driving/fleet.ts'
import { paintFor } from '../driving/paint.ts'
import { VEHICLES, type VehicleKind } from '../driving/vehicle-catalog.ts'
import { seededRandom } from '../geometry/random.ts'
import { NUMBERS_PER_PARKED, type ParkedPlacements } from './placed-cars.ts'

const EVERYDAY_KINDS: VehicleKind[] = ['car', 'car', 'hatch-small', 'hatch-small', 'hatch-small', 'suv', 'suv', 'estate', 'van']
const DETAILED_WITHIN = 45
const MOST = 900
/** How far the player goes before the detailed cars are chosen again. */
const REFRESH_DISTANCE = 6

interface ParkedCar {
  id: string
  pose: VehiclePose
}

/** The cars in the car parks. Any of them can be driven away. */
export class ParkedCars extends Group {
  private readonly tiles = new Map<string, ParkedCar[]>()
  private readonly distant = new DistantCars(MOST)
  private readonly walls: WallCollisions
  private readonly mostDetailed: number
  private detailed: ParkedCar[] = []
  private last = { x: Infinity, z: Infinity }

  constructor(walls: WallCollisions, mostDetailed: number) {
    super()
    this.walls = walls
    this.mostDetailed = mostDetailed
    this.add(this.distant)
  }

  park(tile: string, placements: ParkedPlacements, left: number, top: number) {
    const cars: ParkedCar[] = []
    for (let i = 0; i < placements.length; i += NUMBERS_PER_PARKED) {
      const [x, y, z, heading, whose] = placements.subarray(i, i + NUMBERS_PER_PARKED)
      const pose = poseOf(x + left, y, z + top, heading, PARKED_KINDS[whose])
      const id = `${tile}-parked-${i}`
      cars.push({ id, pose })
      this.walls.add(id, wallsAround(pose), 0, 0)
    }
    this.tiles.set(tile, cars)
    this.last.x = Infinity
  }

  removeTile(tile: string) {
    for (const { id } of this.tiles.get(tile) ?? []) this.walls.remove(id)
    this.tiles.delete(tile)
    this.last.x = Infinity
  }

  /** The ones close enough to need all their details. */
  *poses(): Generator<VehiclePose> {
    for (const { pose } of this.detailed) yield pose
  }

  update(x: number, z: number) {
    if (Math.hypot(x - this.last.x, z - this.last.z) < REFRESH_DISTANCE) return
    this.last = { x, z }
    const cars = [...this.tiles.values()].flat().map((car) => ({ car, distance: Math.hypot(car.pose.x - x, car.pose.z - z) }))
    cars.sort((a, b) => a.distance - b.distance)
    const near = Math.min(cars.findIndex(({ distance }) => distance > DETAILED_WITHIN) + 1 || cars.length, this.mostDetailed)
    this.detailed = cars.slice(0, near).map(({ car }) => car)
    this.distant.show(cars.slice(near).map(({ car }) => car.pose))
  }

  takeNearest(x: number, z: number, reach: number): VehiclePose | undefined {
    const distanceTo = ({ pose }: ParkedCar) => Math.hypot(pose.x - x, pose.z - z) - VEHICLES[pose.kind].length / 3
    const [nearest] = this.detailed.filter((car) => distanceTo(car) < reach).sort((a, b) => distanceTo(a) - distanceTo(b))
    if (!nearest) return undefined
    this.walls.remove(nearest.id)
    this.detailed = this.detailed.filter((car) => car !== nearest)
    for (const [tile, cars] of this.tiles) this.tiles.set(tile, cars.filter((car) => car !== nearest))
    return nearest.pose
  }

  hasCarWithin(x: number, z: number, reach: number): boolean {
    return this.detailed.some(({ pose }) => Math.hypot(pose.x - x, pose.z - z) < reach)
  }
}

function poseOf(x: number, y: number, z: number, heading: number, whose: ParkedKind): VehiclePose {
  const kind = whose === 'everyday' ? EVERYDAY_KINDS[Math.floor(seededRandom(x, z) * EVERYDAY_KINDS.length)] : whose
  return { x, y, z, heading, pitch: 0, roll: 0, steering: 0, wheelTurn: 0, kind, color: paintFor(kind) }
}

function wallsAround({ x, y, z, heading, kind }: VehiclePose): Float32Array {
  const { length, width, height } = VEHICLES[kind]
  const [cos, sin] = [Math.cos(heading), Math.sin(heading)]
  const corners = [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([front, side]) => {
    const [u, v] = [(front * length) / 2, (side * width) / 2]
    return [x + cos * u - sin * v, z + sin * u + cos * v]
  })
  const walls: number[] = []
  corners.forEach(([ax, az], i) => {
    const [bx, bz] = corners[(i + 1) % 4]
    addWallSegment(walls, [ax, az, bx, bz], y + height, y - 0.5)
  })
  return Float32Array.from(walls)
}
