import { addWallSegment } from '../buildings/wall-segments.ts'
import type { BridgeMesh } from './bridge-mesh.ts'
import { heightAlong } from './height-along.ts'
import type { Street } from './street.ts'
import { positionAt } from './walk-along.ts'

const CONCRETE = [158, 155, 148]
const DEPTH = 1.3
const FOUNDATION = 3
const HEADSTOCK = { depth: 1.7, height: 1.1 }

/** Draws the piers of a bridge up to the underside of its deck, and returns their walls. */
export function buildPiers(mesh: BridgeMesh, bridge: Street, thickness: number, left: number, top: number): number[] {
  const walls: number[] = []
  const width = Math.max(bridge.width * 0.45, 1.6)
  for (const { along, foot } of bridge.piers) {
    const { x, z, heading } = positionAt(bridge.path, along)
    const underside = heightAlong(bridge, along)! - thickness
    const middle = { x, z, heading }
    mesh.column({ ...middle, depth: DEPTH, width, bottom: foot - FOUNDATION, top: underside }, CONCRETE)
    mesh.column({ ...middle, depth: HEADSTOCK.depth, width: bridge.width * 0.85, bottom: underside - HEADSTOCK.height, top: underside }, CONCRETE)
    const [dx, dz] = [Math.cos(heading), Math.sin(heading)]
    const corners = [[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([a, b]) => [
      x - left + (dx * a * DEPTH - dz * b * width) / 2,
      z - top + (dz * a * DEPTH + dx * b * width) / 2,
    ])
    corners.forEach(([ax, az], i) => {
      const [bx, bz] = corners[(i + 1) % 4]
      addWallSegment(walls, [ax, az, bx, bz], underside, foot - FOUNDATION)
    })
  }
  return walls
}
