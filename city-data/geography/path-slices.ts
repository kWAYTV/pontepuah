import type { Point } from './projection.ts'

export function pathLength(points: Point[]): number {
  return points.reduce((sum, { x, z }, i) => (i === 0 ? 0 : sum + Math.hypot(x - points[i - 1].x, z - points[i - 1].z)), 0)
}

export function pointAt(points: Point[], distance: number): Point {
  let left = distance
  for (let i = 1; i < points.length; i++) {
    const [a, b] = [points[i - 1], points[i]]
    const length = Math.hypot(b.x - a.x, b.z - a.z)
    if (left <= length && length > 0) return { x: a.x + ((b.x - a.x) * left) / length, z: a.z + ((b.z - a.z) * left) / length }
    left -= length
  }
  return points.at(-1)!
}

/** The part of a path between two distances from its start. */
export function slicePath(points: Point[], start: number, end: number): Point[] {
  let walked = 0
  const inside = points.filter((point, i) => {
    if (i > 0) walked += Math.hypot(point.x - points[i - 1].x, point.z - points[i - 1].z)
    return walked > start + 0.01 && walked < end - 0.01
  })
  return [pointAt(points, start), ...inside, pointAt(points, end)]
}
