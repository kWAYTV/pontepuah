import { boundsOf, contains, distanceToRing, distanceToSegment } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Building } from '../buildings/buildings.ts'
import type { Street } from '../streets/streets.ts'

const CELL = 25
const STREET_MARGIN = 0.8
const WALL_MARGIN = 2
const TOUCHING = 0.35
/** The laser survey takes the edges of bridges for plants. */
const BRIDGE_MARGIN = 5

/** Answers whether something already stands on a point, so trees don't grow through it. */
export class OccupiedGround {
  private readonly built = new TestGrid()
  private readonly insides = new TestGrid()
  private readonly streets = new TestGrid()

  constructor(buildings: Pick<Building, 'rings'>[], streets: Street[]) {
    for (const { rings } of buildings) {
      const isWithin = (margin: number) => (point: Point) => contains(rings[0], point) || distanceToRing(rings[0], point, margin) < margin
      this.built.add(rings[0], WALL_MARGIN, isWithin(WALL_MARGIN))
      this.insides.add(rings[0], TOUCHING, isWithin(TOUCHING))
    }
    for (const { points, width, bridge } of streets) {
      const reach = width / 2 + (bridge ? BRIDGE_MARGIN : STREET_MARGIN)
      for (let i = 1; i < points.length; i++) {
        const segment = [points[i - 1], points[i]]
        this.streets.add(segment, reach, (point) => distanceToSegment(point, segment[0], segment[1]) < reach)
      }
    }
  }

  has(point: Point): boolean {
    return this.built.has(point) || this.streets.has(point)
  }

  /** Whether a building stands there. */
  isInside(point: Point): boolean {
    return this.insides.has(point)
  }

  /** Whether a building stands there, or right beside it. */
  isBuilt(point: Point): boolean {
    return this.built.has(point)
  }
}

/** Shapes that can be asked whether they cover a point. */
class TestGrid {
  private readonly cells = new Map<string, ((point: Point) => boolean)[]>()

  has(point: Point): boolean {
    const tests = this.cells.get(`${Math.floor(point.x / CELL)},${Math.floor(point.z / CELL)}`)
    return tests?.some((test) => test(point)) ?? false
  }

  add(shape: Point[], margin: number, test: (point: Point) => boolean) {
    const { minX, minZ, maxX, maxZ } = boundsOf(shape)
    for (let x = Math.floor((minX - margin) / CELL); x <= (maxX + margin) / CELL; x++) {
      for (let z = Math.floor((minZ - margin) / CELL); z <= (maxZ + margin) / CELL; z++) {
        const key = `${x},${z}`
        const tests = this.cells.get(key)
        if (tests) tests.push(test)
        else this.cells.set(key, [test])
      }
    }
  }
}
