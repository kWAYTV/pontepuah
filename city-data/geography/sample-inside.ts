import { boundsOf, contains } from './polygon.ts'
import type { Point } from './projection.ts'

/** Evenly spaced points inside a shape and outside its courtyards. */
export function sampleInside([outer, ...courtyards]: Point[][], spacing: number): Point[] {
  const { minX, minZ, maxX, maxZ } = boundsOf(outer)
  const points: Point[] = []
  for (let x = minX + spacing / 2; x < maxX; x += spacing) {
    for (let z = minZ + spacing / 2; z < maxZ; z += spacing) {
      const point = { x, z }
      if (contains(outer, point) && !courtyards.some((ring) => contains(ring, point))) points.push(point)
    }
  }
  return points
}
