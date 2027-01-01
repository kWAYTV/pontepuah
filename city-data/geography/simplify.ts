import { distanceToSegment } from './polygon.ts'
import type { Point } from './projection.ts'

/** Leaves out the points that are closer than `precision` to the line without them. */
export function simplify(points: Point[], precision: number): Point[] {
  const last = points.length - 1
  if (last < 2) return points
  let [farthest, split] = [0, 0]
  for (let i = 1; i < last; i++) {
    const distance = distanceToSegment(points[i], points[0], points[last])
    if (distance > farthest) [farthest, split] = [distance, i]
  }
  if (farthest <= precision) return [points[0], points[last]]
  return [...simplify(points.slice(0, split + 1), precision).slice(0, -1), ...simplify(points.slice(split), precision)]
}
