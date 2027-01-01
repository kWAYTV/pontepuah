import type { Point } from '../geography/projection.ts'
import type { Building } from './buildings.ts'

/** Takes away the walls that stand in the way of the bars with an inside, and leaves the floors above. */
export function openGroundFloors(buildings: Building[], openings: Point[][]): Building[] {
  return buildings.map((building) => openings.reduce(openOne, building))
}

/** `opening` is convex. */
function openOne(building: Building, opening: Point[]): Building {
  const [outer, ...courtyards] = building.rings
  const alreadyOpen = new Set(building.passages)
  const ring: Point[] = []
  const passages: number[] = []
  let isTouched = false
  outer.forEach((a, i) => {
    const b = outer[(i + 1) % outer.length]
    const length = Math.hypot(b.x - a.x, b.z - a.z)
    const [start, end] = stretchInside(a, b, opening)
    const at = (share: number) => ({ x: a.x + (b.x - a.x) * share, z: a.z + (b.z - a.z) * share })
    ring.push(a)
    if (alreadyOpen.has(i)) passages.push(ring.length - 1)
    else if ((end - start) * length > 0.05) {
      isTouched = true
      if (start * length > 0.05) ring.push(at(start))
      passages.push(ring.length - 1)
      if ((1 - end) * length > 0.05) ring.push(at(end))
    }
  })
  return isTouched ? { ...building, rings: [ring, ...courtyards], passages } : building
}

/** The part of a wall that lies within a convex ring, as shares of its length. */
function stretchInside(a: Point, b: Point, ring: Point[]): [start: number, end: number] {
  const middle = { x: ring.reduce((sum, { x }) => sum + x, 0) / ring.length, z: ring.reduce((sum, { z }) => sum + z, 0) / ring.length }
  let [start, end] = [0, 1]
  ring.forEach((p, i) => {
    const q = ring[(i + 1) % ring.length]
    const side = (point: Point) => (q.x - p.x) * (point.z - p.z) - (q.z - p.z) * (point.x - p.x)
    const inward = Math.sign(side(middle))
    const [from, to] = [side(a) * inward, side(b) * inward]
    if (from < 0 && to < 0) end = -1
    else if (from < 0) start = Math.max(start, from / (from - to))
    else if (to < 0) end = Math.min(end, from / (from - to))
  })
  return [start, end]
}
