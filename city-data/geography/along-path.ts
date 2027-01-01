import type { Point } from './projection.ts'

export interface PlaceOnPath extends Point {
  /** Radians, towards the end of the path. */
  heading: number
}

/** Places every `spacing` metres, starting at half of it, or the middle of a path that is too short. */
export function placesAlong(points: Point[], spacing: number): PlaceOnPath[] {
  const lengths = points.slice(1).map((b, i) => Math.hypot(b.x - points[i].x, b.z - points[i].z))
  const total = lengths.reduce((sum, length) => sum + length, 0)
  const places: PlaceOnPath[] = []
  let next = Math.min(spacing, total) / 2
  let walked = 0
  lengths.forEach((length, i) => {
    const [a, b] = [points[i], points[i + 1]]
    for (; length > 0 && next <= walked + length; next += spacing) {
      const t = (next - walked) / length
      places.push({ x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t, heading: Math.atan2(b.z - a.z, b.x - a.x) })
    }
    walked += length
  })
  return places
}
