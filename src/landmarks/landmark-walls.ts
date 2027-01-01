import type { LandmarkRecord } from '../../city-format/city.ts'
import type { WallSegments } from '../buildings/wall-segments.ts'

const WALL_HEIGHT = 14
const FOUNDATION = 5
const RAIL_HEIGHT = 1

/** What nobody can cross: the outlines of a landmark, the edges of its terraces and stairs, and what is inside. */
export function segmentsOf({ walls, rails = [], partitions = [], y, height = WALL_HEIGHT }: LandmarkRecord): WallSegments {
  const outlines = walls.flatMap((ring) =>
    ring.flatMap(([x, z], i) => [...ring[(i + ring.length - 1) % ring.length], x, z, y + height, y - FOUNDATION]),
  )
  const edges = rails.flatMap(([[ax, az, from], [bx, bz, to]]) => [ax, az, bx, bz, y + (from + to) / 2 + RAIL_HEIGHT, y - FOUNDATION])
  const inner = partitions.flatMap(([ax, az, bx, bz, bottom, top]) => [ax, az, bx, bz, y + top, y + bottom])
  return Float32Array.from([...outlines, ...edges, ...inner])
}
