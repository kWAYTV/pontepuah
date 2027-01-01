import type { HeightGrid } from '../geography/height-grid.ts'
import type { StreetProfile } from '../streets/street-profile.ts'
import type { Street } from '../streets/streets.ts'

const ROUNDS = 40
const STRENGTH = 0.7
/** The ground beside a street can be this much above or below it, as it has to follow its slope. */
const MARGIN = 0.6

/**
 * The ground is a grid of heights, and a street rarely runs along its points. Adjusts the points around
 * each street little by little until the ground between them has the height the street should have.
 */
export function fitStreets(terrain: HeightGrid, profiles: Map<Street, StreetProfile>, lowest: number) {
  const streets = [...profiles].filter(([{ kind }]) => kind !== 'steps')
  const limits = limitsOf(terrain, streets.map(([, profile]) => profile))
  for (let round = 0; round < ROUNDS; round++) {
    for (const [, { points, heights }] of streets) {
      points.forEach((point, i) => terrain.pull(point, Math.max(heights[i], lowest), STRENGTH))
    }
    for (const [corner, { lowest: low, highest: high }] of limits) terrain.keepBetween(corner, low - MARGIN, high + MARGIN)
  }
}

interface Limits {
  lowest: number
  highest: number
}

/** Without limits, two streets at different levels would raise heaps and dig holes between them. */
function limitsOf(terrain: HeightGrid, profiles: StreetProfile[]): Map<number, Limits> {
  const limits = new Map<number, Limits>()
  for (const { points, heights } of profiles) {
    points.forEach((point, i) => {
      for (const corner of terrain.cornersAround(point)) {
        const known = limits.get(corner)
        if (!known) limits.set(corner, { lowest: heights[i], highest: heights[i] })
        else Object.assign(known, { lowest: Math.min(known.lowest, heights[i]), highest: Math.max(known.highest, heights[i]) })
      }
    })
  }
  return limits
}
