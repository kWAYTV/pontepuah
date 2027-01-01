import { boundsOf, contains } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Building } from './buildings.ts'

const CELL = 40
const TOUCHING = 0.7
const CHECKED = [0.2, 0.5, 0.8]

/** For each building, which walls of its outline stand against another building, or one of the `others`, and so have no windows. */
export function findBlindWalls(buildings: Building[], others: Pick<Building, 'rings'>[] = []): Map<Building, number[]> {
  const cells = new Map<string, Point[][]>()
  for (const { rings } of [...buildings, ...others]) {
    const { minX, minZ, maxX, maxZ } = boundsOf(rings[0])
    for (let x = Math.floor((minX - TOUCHING) / CELL); x <= (maxX + TOUCHING) / CELL; x++) {
      for (let z = Math.floor((minZ - TOUCHING) / CELL); z <= (maxZ + TOUCHING) / CELL; z++) {
        const key = `${x},${z}`
        const rows = cells.get(key)
        if (rows) rows.push(rings[0])
        else cells.set(key, [rings[0]])
      }
    }
  }
  const isBuilt = (point: Point, own: Point[]) =>
    cells.get(`${Math.floor(point.x / CELL)},${Math.floor(point.z / CELL)}`)?.some((ring) => ring !== own && contains(ring, point))

  return new Map(
    buildings.map((building) => {
      const ring = building.rings[0]
      const blind = ring.flatMap((a, i) => {
        const b = ring[(i + 1) % ring.length]
        const length = Math.hypot(b.x - a.x, b.z - a.z) || 1
        const out = { x: ((b.z - a.z) / length) * TOUCHING, z: ((a.x - b.x) / length) * TOUCHING }
        const covered = CHECKED.filter((share) => {
          const on = { x: a.x + (b.x - a.x) * share, z: a.z + (b.z - a.z) * share }
          // Outside is on one side only, and the building itself is never counted.
          return [1, -1].some((side) => isBuilt({ x: on.x + out.x * side, z: on.z + out.z * side }, ring))
        })
        return covered.length * 2 > CHECKED.length ? [i] : []
      })
      return [building, blind]
    }),
  )
}
