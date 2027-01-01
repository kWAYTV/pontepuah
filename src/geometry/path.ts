import { UNITS_PER_METRE } from '../../city-format/area.ts'
import { fromSteps } from '../../city-format/steps.ts'
import type { Bounds } from './spatial-grid.ts'

/** x, z pairs in metres. */
export type Path = Float32Array

export function decodePath(steps: number[]): Path {
  return Float32Array.from(fromSteps(steps, 2), (value) => value / UNITS_PER_METRE)
}

export function pathBounds(path: Path, margin = 0): Bounds {
  const bounds = { minX: Infinity, minZ: Infinity, maxX: -Infinity, maxZ: -Infinity }
  for (let i = 0; i < path.length; i += 2) {
    bounds.minX = Math.min(bounds.minX, path[i] - margin)
    bounds.maxX = Math.max(bounds.maxX, path[i] + margin)
    bounds.minZ = Math.min(bounds.minZ, path[i + 1] - margin)
    bounds.maxZ = Math.max(bounds.maxZ, path[i + 1] + margin)
  }
  return bounds
}

export function pathLength(path: Path): number {
  let length = 0
  for (let i = 2; i < path.length; i += 2) length += Math.hypot(path[i] - path[i - 2], path[i + 1] - path[i - 1])
  return length
}
