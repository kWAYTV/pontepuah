import { HEIGHTS_PER_SIDE, HEIGHT_STEP } from '../../city-format/area.ts'
import { isSplitFromNorthWest } from '../../city-format/ground-squares.ts'
import type { MeshData } from '../geometry/mesh-data.ts'
import type { HeightPatch } from './height-patch.ts'

export function buildGround(heights: HeightPatch): MeshData {
  const count = HEIGHTS_PER_SIDE * HEIGHTS_PER_SIDE
  const position = new Float32Array(count * 3)
  const normal = new Float32Array(count * 3)
  const last = HEIGHTS_PER_SIDE - 1
  const at = (column: number, row: number) => heights[row * HEIGHTS_PER_SIDE + column]

  for (let row = 0, i = 0; row <= last; row++) {
    for (let column = 0; column <= last; column++, i += 3) {
      const west = Math.max(column - 1, 0)
      const east = Math.min(column + 1, last)
      const north = Math.max(row - 1, 0)
      const south = Math.min(row + 1, last)
      const slopeX = (at(east, row) - at(west, row)) / ((east - west) * HEIGHT_STEP)
      const slopeZ = (at(column, south) - at(column, north)) / ((south - north) * HEIGHT_STEP)
      const length = Math.hypot(slopeX, 1, slopeZ)
      position.set([column * HEIGHT_STEP, at(column, row), row * HEIGHT_STEP], i)
      normal.set([-slopeX / length, 1 / length, -slopeZ / length], i)
    }
  }
  return { vertices: { position: { array: position, size: 3 }, normal: { array: normal, size: 3 } }, index: gridIndex(heights, HEIGHTS_PER_SIDE) }
}

export function gridIndex(heights: ArrayLike<number>, perSide: number): Uint32Array {
  const index: number[] = []
  for (let row = 0; row < perSide - 1; row++) {
    for (let column = 0; column < perSide - 1; column++) {
      const northWest = row * perSide + column
      const southWest = northWest + perSide
      const [northEast, southEast] = [northWest + 1, southWest + 1]
      if (isSplitFromNorthWest(heights[northWest], heights[northEast], heights[southWest], heights[southEast])) {
        index.push(northWest, southWest, southEast, northWest, southEast, northEast)
      } else index.push(northWest, southWest, northEast, northEast, southWest, southEast)
    }
  }
  return Uint32Array.from(index)
}
