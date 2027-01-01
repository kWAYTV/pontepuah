import { UNITS_PER_METRE } from '../../city-format/area.ts'
import { toSteps } from '../../city-format/steps.ts'
import type { Point } from '../geography/projection.ts'

export function toUnits(metres: number): number {
  return Math.round(metres * UNITS_PER_METRE)
}

export function encodePath(points: readonly Point[], origin: Point = { x: 0, z: 0 }): number[] {
  return toSteps(
    points.flatMap(({ x, z }) => [toUnits(x - origin.x), toUnits(z - origin.z)]),
    2,
  )
}
