import { UNITS_PER_METRE } from '../../city-format/area.ts'
import type { TileFile, TreeKind } from '../../city-format/city.ts'
import { type HeightPatch, heightInPatch } from '../ground/height-patch.ts'

/** x, y, z from the tile's corner, and height, of each tree. */
export type TreePlacements = Partial<Record<TreeKind, Float32Array>>

export function placeTrees(trees: TileFile['trees'], heights: HeightPatch): TreePlacements {
  return Object.fromEntries(
    Object.entries(trees).map(([kind, values]) => {
      const placements = new Float32Array((values.length / 3) * 4)
      for (let i = 0, j = 0; i < values.length; i += 3, j += 4) {
        const x = values[i] / UNITS_PER_METRE
        const z = values[i + 1] / UNITS_PER_METRE
        placements.set([x, heightInPatch(heights, x, z), z, values[i + 2] / UNITS_PER_METRE], j)
      }
      return [kind, placements]
    }),
  )
}
