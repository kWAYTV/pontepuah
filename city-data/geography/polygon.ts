import type { Point } from './projection.ts'

export function contains(ring: readonly Point[], { x, z }: Point): boolean {
  let inside = false
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const a = ring[i]
    const b = ring[j]
    if (a.z > z !== b.z > z && x < ((b.x - a.x) * (z - a.z)) / (b.z - a.z) + a.x) inside = !inside
  }
  return inside
}

export function area(ring: readonly Point[]): number {
  let twice = 0
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) twice += ring[j].x * ring[i].z - ring[i].x * ring[j].z
  return Math.abs(twice / 2)
}

export function center(ring: readonly Point[]): Point {
  const bounds = boundsOf(ring)
  return { x: (bounds.minX + bounds.maxX) / 2, z: (bounds.minZ + bounds.maxZ) / 2 }
}

export function boundsOf(ring: readonly Point[]) {
  let [minX, minZ, maxX, maxZ] = [Infinity, Infinity, -Infinity, -Infinity]
  for (const { x, z } of ring) {
    minX = Math.min(minX, x)
    minZ = Math.min(minZ, z)
    maxX = Math.max(maxX, x)
    maxZ = Math.max(maxZ, z)
  }
  return { minX, minZ, maxX, maxZ }
}

/** Distance from a point to a segment. */
export function distanceToSegment(point: Point, a: Point, b: Point): number {
  const { x, z } = closestOn(point, a, b)
  return Math.hypot(point.x - x, point.z - z)
}

/** The point of a segment that is closest to another point. */
export function closestOn({ x, z }: Point, a: Point, b: Point): Point {
  const dx = b.x - a.x
  const dz = b.z - a.z
  const t = Math.min(1, Math.max(0, ((x - a.x) * dx + (z - a.z) * dz) / (dx * dx + dz * dz || 1)))
  return { x: a.x + t * dx, z: a.z + t * dz }
}

/** Distance from a point to the edge of a ring, or `farthest` when the edge is farther than that. */
export function distanceToRing(ring: readonly Point[], point: Point, farthest: number): number {
  let nearest = farthest
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const a = ring[j]
    const b = ring[i]
    if (Math.min(a.z, b.z) - point.z > nearest || point.z - Math.max(a.z, b.z) > nearest) continue
    if (Math.min(a.x, b.x) - point.x > nearest || point.x - Math.max(a.x, b.x) > nearest) continue
    nearest = Math.min(nearest, distanceToSegment(point, a, b))
  }
  return nearest
}
