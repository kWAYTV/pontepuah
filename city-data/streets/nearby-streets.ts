import { boundsOf, closestOn, distanceToSegment } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Street } from './streets.ts'

interface Stretch {
  a: Point
  b: Point
  halfWidth: number
  street: Street
}

interface NearestStreet {
  street: Street
  /** The closest point in the middle of the street. */
  middle: Point
  fromMiddle: number
  /** Negative on the roadway. */
  beyondKerb: number
  side: 'left' | 'right'
}

const CELL = 25
const FARTHEST = 25
/** Every way needs room to pass through a wall, however narrow the map says it is. */
const NARROWEST_PASSAGE = 1.4

export class NearbyStreets {
  private readonly cells = new Map<string, Stretch[]>()

  constructor(streets: Street[]) {
    for (const street of streets) {
      const halfWidth = Math.max(street.width / 2, NARROWEST_PASSAGE)
      for (let i = 1; i < street.points.length; i++) {
        this.add({ a: street.points[i - 1], b: street.points[i], halfWidth, street })
      }
    }
  }

  isOnRoadway(point: Point): boolean {
    return this.near(point).some(({ a, b, halfWidth }) => distanceToSegment(point, a, b) < halfWidth)
  }

  /** Up to 25 m. */
  isStreetWithin(point: Point, distance: number): boolean {
    return this.near(point).some(({ a, b, halfWidth }) => distanceToSegment(point, a, b) - halfWidth < distance)
  }

  nearest(point: Point): NearestStreet | undefined {
    let nearest: NearestStreet | undefined
    for (const { a, b, halfWidth, street } of this.near(point)) {
      const middle = closestOn(point, a, b)
      const fromMiddle = Math.hypot(middle.x - point.x, middle.z - point.z)
      if (nearest && fromMiddle - halfWidth >= nearest.beyondKerb) continue
      const isRight = (b.x - a.x) * (point.z - a.z) - (b.z - a.z) * (point.x - a.x) > 0
      nearest = { street, middle, fromMiddle, beyondKerb: fromMiddle - halfWidth, side: isRight ? 'right' : 'left' }
    }
    return nearest
  }

  private near({ x, z }: Point): Stretch[] {
    return this.cells.get(`${Math.floor(x / CELL)},${Math.floor(z / CELL)}`) ?? []
  }

  private add(stretch: Stretch) {
    const { minX, minZ, maxX, maxZ } = boundsOf([stretch.a, stretch.b])
    const cell = (metres: number) => Math.floor(metres / CELL)
    for (let x = cell(minX - FARTHEST); x <= cell(maxX + FARTHEST); x++) {
      for (let z = cell(minZ - FARTHEST); z <= cell(maxZ + FARTHEST); z++) {
        const key = `${x},${z}`
        const stretches = this.cells.get(key)
        if (stretches) stretches.push(stretch)
        else this.cells.set(key, [stretch])
      }
    }
  }
}
