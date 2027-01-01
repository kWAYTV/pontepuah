import { UNITS_PER_METRE } from './area.ts'

/**
 * Each square of the ground is drawn as two triangles, split along its flatter diagonal, so that banks and
 * terraces have clean edges. Compares whole decimetres, because that is what the files keep.
 * True when the split goes from the north-west to the south-east corner.
 */
export function isSplitFromNorthWest(northWest: number, northEast: number, southWest: number, southEast: number): boolean {
  return Math.abs(units(northWest) - units(southEast)) < Math.abs(units(northEast) - units(southWest))
}

function units(height: number): number {
  return Math.round(height * UNITS_PER_METRE)
}
