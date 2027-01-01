import type { Point } from './projection.ts'

/** Adds points so that none are farther apart than `spacing`. */
export function densify(points: Point[], spacing: number): Point[] {
  return points.flatMap((point, i) => {
    const next = points[i + 1]
    if (!next) return [point]
    const parts = Math.ceil(Math.hypot(next.x - point.x, next.z - point.z) / spacing) || 1
    return Array.from({ length: parts }, (_, k) => ({
      x: point.x + ((next.x - point.x) * k) / parts,
      z: point.z + ((next.z - point.z) * k) / parts,
    }))
  })
}
