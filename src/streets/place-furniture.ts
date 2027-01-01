import { UNITS_PER_METRE } from '../../city-format/area.ts'
import type { FurnitureKind, TileFile } from '../../city-format/city.ts'
import { type HeightPatch, heightInPatch } from '../ground/height-patch.ts'

/** x, y, z from the tile's corner, and heading, of each piece. */
export type FurniturePlacements = Partial<Record<FurnitureKind, Float32Array>>

export function placeFurniture(surveyed: TileFile['furniture'], heights: HeightPatch): FurniturePlacements {
  const pieces: FurniturePlacements = {}
  for (const [kind, values] of Object.entries(surveyed)) {
    const placements = new Float32Array((values.length / 3) * 4)
    for (let i = 0, j = 0; i < values.length; i += 3, j += 4) {
      const [x, z] = [values[i] / UNITS_PER_METRE, values[i + 1] / UNITS_PER_METRE]
      placements.set([x, heightInPatch(heights, x, z), z, (values[i + 2] * Math.PI) / 180], j)
    }
    pieces[kind as FurnitureKind] = placements
  }
  return pieces
}
