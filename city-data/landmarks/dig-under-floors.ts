import type { Corner, LandmarkRecord } from '../../city-format/city.ts'
import { contains, distanceToRing } from '../geography/polygon.ts'
import type { HeightGrid } from '../geography/height-grid.ts'
import type { Point } from '../geography/projection.ts'

const ROUNDS = 12
/** Metres between the points of a floor that are checked. */
const SPACING = 0.8
/** The ground stays this far below the paving. */
const DEPTH = 0.1
/** Floors end at the edge of their cellar, where the ground beside it stays as it is. */
const EDGE = 0.03

/** Lowers the ground wherever it comes through the terraces and stairs of a landmark. Over cellars the game leaves it out. */
export function digUnderFloors(landmarks: LandmarkRecord[], terrain: HeightGrid) {
  const points = landmarks.flatMap(({ floors = [], cellar = [], y: foot }) => {
    const ring = cellar.map(([x, z]) => ({ x, z }))
    return floors.flatMap((floor) => pointsOn(floor).map(([x, z, y]) => ({ x, z, highest: y + foot - DEPTH }))).filter((point) => !isOverCellar(ring, point))
  })
  for (let round = 0; round < ROUNDS; round++) {
    for (const { x, z, highest } of points) {
      if (terrain.at({ x, z }) > highest) terrain.pull({ x, z }, highest, 1)
    }
  }
}

function isOverCellar(ring: Point[], point: Point): boolean {
  return contains(ring, point) || distanceToRing(ring, point, EDGE) < EDGE
}

function pointsOn([a, b, c]: Corner[]): Corner[] {
  const longest = Math.max(...[[a, b], [b, c], [c, a]].map(([p, q]) => Math.hypot(p[0] - q[0], p[1] - q[1])))
  const parts = Math.max(Math.ceil(longest / SPACING), 1)
  const points: Corner[] = []
  for (let i = 0; i <= parts; i++) {
    for (let j = 0; j <= parts - i; j++) {
      const [u, v] = [i / parts, j / parts]
      const at = (axis: number) => a[axis] + (b[axis] - a[axis]) * u + (c[axis] - a[axis]) * v
      points.push([at(0), at(1), at(2)])
    }
  }
  return points
}
