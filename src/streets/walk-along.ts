import type { Path } from '../geometry/path.ts'

interface PathPosition {
  x: number
  z: number
  /** Radians: 0 is east and a quarter turn is south. */
  heading: number
  /** Index of the point before this position, and how far it is to the next one, from 0 to 1. */
  point: number
  fraction: number
}

export function positionAt(path: Path, distance: number): PathPosition {
  let left = Math.max(distance, 0)
  const last = path.length / 2 - 2
  for (let point = 0; ; point++) {
    const [ax, az, bx, bz] = [path[point * 2], path[point * 2 + 1], path[point * 2 + 2], path[point * 2 + 3]]
    const length = Math.hypot(bx - ax, bz - az)
    if (left <= length || point === last) {
      const fraction = length === 0 ? 0 : Math.min(left / length, 1)
      return {
        x: ax + (bx - ax) * fraction,
        z: az + (bz - az) * fraction,
        heading: Math.atan2(bz - az, bx - ax),
        point,
        fraction,
      }
    }
    left -= length
  }
}
