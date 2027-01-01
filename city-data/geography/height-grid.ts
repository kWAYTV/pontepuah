import { HALF_SIZE, HEIGHT_STEP } from '../../city-format/area.ts'
import { isSplitFromNorthWest } from '../../city-format/ground-squares.ts'
import type { Point } from './projection.ts'

const PER_SIDE = (HALF_SIZE * 2) / HEIGHT_STEP + 1

/** Terrain heights on the same grid the game draws, so streets and bridges agree with the ground. */
export class HeightGrid {
  private readonly heights = new Float32Array(PER_SIDE * PER_SIDE)

  constructor(sample: (point: Point) => number) {
    for (let row = 0; row < PER_SIDE; row++) {
      for (let column = 0; column < PER_SIDE; column++) {
        this.heights[row * PER_SIDE + column] = sample({
          x: column * HEIGHT_STEP - HALF_SIZE,
          z: row * HEIGHT_STEP - HALF_SIZE,
        })
      }
    }
  }

  sample(column: number, row: number): number {
    return this.heights[row * PER_SIDE + column]
  }

  /** Moves the ground at a point towards a height, by moving the corners of the triangle around it. */
  pull(point: Point, height: number, strength: number) {
    const corners = this.triangleAround(point)
    const step = ((height - this.at(point)) * strength) / corners.reduce((sum, [, share]) => sum + share * share, 0)
    for (const [corner, share] of corners) this.heights[corner] += step * share
  }

  /** The points of the grid that decide the height at a place. */
  cornersAround(point: Point): number[] {
    return this.triangleAround(point).map(([corner]) => corner)
  }

  keepBetween(corner: number, lowest: number, highest: number) {
    this.heights[corner] = Math.min(Math.max(this.heights[corner], lowest), highest)
  }

  at(point: Point): number {
    return this.triangleAround(point).reduce((height, [corner, share]) => height + this.heights[corner] * share, 0)
  }

  /** The corners of the drawn triangle a point is on, and how much each one counts. */
  private triangleAround({ x, z }: Point): [corner: number, share: number][] {
    const column = clamp((x + HALF_SIZE) / HEIGHT_STEP)
    const row = clamp((z + HALF_SIZE) / HEIGHT_STEP)
    const c = Math.min(Math.floor(column), PER_SIDE - 2)
    const r = Math.min(Math.floor(row), PER_SIDE - 2)
    const [u, v] = [column - c, row - r]
    const northWest = r * PER_SIDE + c
    const [northEast, southWest] = [northWest + 1, northWest + PER_SIDE]
    const southEast = southWest + 1
    const { heights } = this
    if (isSplitFromNorthWest(heights[northWest], heights[northEast], heights[southWest], heights[southEast])) {
      return u > v ? [[northWest, 1 - u], [northEast, u - v], [southEast, v]] : [[northWest, 1 - v], [southWest, v - u], [southEast, u]]
    }
    if (u + v < 1) return [[northWest, 1 - u - v], [northEast, u], [southWest, v]]
    return [[southEast, u + v - 1], [southWest, 1 - u], [northEast, 1 - v]]
  }
}

function clamp(value: number): number {
  return Math.min(Math.max(value, 0), PER_SIDE - 1)
}
