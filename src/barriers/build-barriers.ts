import { UNITS_PER_METRE } from '../../city-format/area.ts'
import type { BarrierKind, BarrierRecord } from '../../city-format/city.ts'
import { addWallSegment } from '../buildings/wall-segments.ts'
import { decodePath, type Path } from '../geometry/path.ts'
import { type HeightPatch, heightInPatch } from '../ground/height-patch.ts'
import type { BarrierMesh } from './barrier-mesh.ts'

interface Look {
  thickness: number
  color: readonly number[]
  /** Bars you can see through. */
  isOpen: boolean
}

const LOOKS: Record<BarrierKind, Look> = {
  wall: { thickness: 0.36, color: [150, 142, 126], isOpen: false },
  hedge: { thickness: 0.8, color: [52, 78, 34], isOpen: false },
  fence: { thickness: 0.05, color: [62, 78, 66], isOpen: true },
  railing: { thickness: 0.06, color: [38, 42, 46], isOpen: true },
}
const FOUNDATION = 0.6
/** Short pieces follow the slope of the ground. */
const LONGEST_PIECE = 4

/** Adds barriers to `mesh` and returns the walls to bump into. Positions are from the tile's corner. */
export function buildBarriers(records: BarrierRecord[], heights: HeightPatch, mesh: BarrierMesh): number[] {
  const walls: number[] = []
  for (const { kind, height, path } of records) {
    const { thickness, color, isOpen } = LOOKS[kind]
    const top = height / UNITS_PER_METRE
    const points = shorten(decodePath(path))
    for (let i = 2; i < points.length; i += 2) {
      const [ax, az, bx, bz] = points.slice(i - 2, i + 2)
      const a = { x: ax, y: heightInPatch(heights, ax, az), z: az }
      const b = { x: bx, y: heightInPatch(heights, bx, bz), z: bz }
      if (isOpen) mesh.bars(a, b, top, color)
      else mesh.block(a, b, { thickness, top, foot: FOUNDATION }, color)
      addWallSegment(walls, [ax, az, bx, bz], Math.max(a.y, b.y) + top, Math.min(a.y, b.y) - FOUNDATION)
    }
  }
  return walls
}

function shorten(path: Path): number[] {
  const points = [path[0], path[1]]
  for (let i = 2; i < path.length; i += 2) {
    const [ax, az, bx, bz] = path.slice(i - 2, i + 2)
    const parts = Math.ceil(Math.hypot(bx - ax, bz - az) / LONGEST_PIECE) || 1
    for (let k = 1; k <= parts; k++) points.push(ax + ((bx - ax) * k) / parts, az + ((bz - az) * k) / parts)
  }
  return points
}
