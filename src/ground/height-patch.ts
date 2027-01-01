import { HEIGHTS_PER_SIDE, HEIGHT_STEP, UNITS_PER_METRE } from '../../city-format/area.ts'
import { isSplitFromNorthWest } from '../../city-format/ground-squares.ts'
import { fromSteps } from '../../city-format/steps.ts'

/** Heights of one tile, in metres, row by row from its north-west corner. */
export type HeightPatch = Float32Array

export function decodeHeights(steps: number[]): HeightPatch {
  return Float32Array.from(fromSteps(steps, 1), (height) => height / UNITS_PER_METRE)
}

/** Height at a point measured from the tile's corner, on the same triangles the ground is drawn with. */
export function heightInPatch(patch: HeightPatch, x: number, z: number): number {
  const column = Math.min(Math.max(x / HEIGHT_STEP, 0), HEIGHTS_PER_SIDE - 1.001)
  const row = Math.min(Math.max(z / HEIGHT_STEP, 0), HEIGHTS_PER_SIDE - 1.001)
  const c = Math.floor(column)
  const r = Math.floor(row)
  const u = column - c
  const v = row - r
  const corner = r * HEIGHTS_PER_SIDE + c
  const [northWest, northEast] = [patch[corner], patch[corner + 1]]
  const [southWest, southEast] = [patch[corner + HEIGHTS_PER_SIDE], patch[corner + HEIGHTS_PER_SIDE + 1]]
  if (isSplitFromNorthWest(northWest, northEast, southWest, southEast)) {
    return u > v
      ? northWest + (northEast - northWest) * u + (southEast - northEast) * v
      : northWest + (southEast - southWest) * u + (southWest - northWest) * v
  }
  if (u + v < 1) return northWest + (northEast - northWest) * u + (southWest - northWest) * v
  return southEast + (southWest - southEast) * (1 - u) + (northEast - southEast) * (1 - v)
}
