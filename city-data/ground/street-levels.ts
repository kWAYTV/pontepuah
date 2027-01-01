import { HALF_SIZE, HEIGHT_STEP } from '../../city-format/area.ts'
import type { Point } from '../geography/projection.ts'
import type { StreetProfile } from '../streets/street-profile.ts'
import type { Street } from '../streets/streets.ts'

export interface StreetLevel {
  height: number
  /** 1 on the street, fading to 0 where the natural ground takes over. */
  weight: number
}

/** Beyond the kerb: level for the pavements first, then a slope back to the ground. */
const LEVEL_MARGIN = 3
const SLOPE = 6
/** The ground has a point every 5 m, so level ground goes on a little past the pavement. */
const SPARE = 2

interface Sum {
  height: number
  weight: number
  strongest: number
}

/**
 * The laser survey is bumpy where cars, walls and terraces were, but streets are built level from side to side.
 * Returns the level of the street at each point of the terrain grid that has one nearby.
 */
export function levelStreets(profiles: Map<Street, StreetProfile>): (point: Point) => StreetLevel | undefined {
  const sums = new Map<string, Sum>()
  for (const [street, { points, heights }] of profiles) {
    if (street.kind === 'steps' || street.kind === 'path') continue
    const level = Math.max(LEVEL_MARGIN, Math.max(street.sidewalks?.left ?? 0, street.sidewalks?.right ?? 0) + SPARE)
    const nearest = new Map<string, { distance: number; height: number }>()
    points.forEach((point, i) => reachGrid(point, street.width / 2 + level + SLOPE, (key, distance) => {
      const known = nearest.get(key)
      if (!known || distance < known.distance) nearest.set(key, { distance, height: heights[i] })
    }))
    for (const [key, { distance, height }] of nearest) add(sums, key, height, distance - street.width / 2, level)
  }
  return (point) => {
    const sum = sums.get(keyOf(toColumn(point.x), toColumn(point.z)))
    return sum && { height: sum.height / sum.weight, weight: sum.strongest }
  }
}

function add(sums: Map<string, Sum>, key: string, height: number, beyondKerb: number, level: number) {
  const weight = fade(beyondKerb, level)
  if (weight <= 0) return
  // The closest street decides, so that roads side by side at different levels both stay flat.
  const share = 1 / (0.6 + Math.max(beyondKerb, 0)) ** 5
  const sum = sums.get(key) ?? { height: 0, weight: 0, strongest: 0 }
  sum.height += height * share
  sum.weight += share
  sum.strongest = Math.max(sum.strongest, weight)
  sums.set(key, sum)
}

function fade(beyondKerb: number, level: number): number {
  const t = Math.min(Math.max((level + SLOPE - beyondKerb) / SLOPE, 0), 1)
  return t * t * (3 - 2 * t)
}

function reachGrid({ x, z }: Point, reach: number, visit: (key: string, distance: number) => void) {
  for (let column = Math.ceil((x - reach + HALF_SIZE) / HEIGHT_STEP); column <= (x + reach + HALF_SIZE) / HEIGHT_STEP; column++) {
    for (let row = Math.ceil((z - reach + HALF_SIZE) / HEIGHT_STEP); row <= (z + reach + HALF_SIZE) / HEIGHT_STEP; row++) {
      const distance = Math.hypot(column * HEIGHT_STEP - HALF_SIZE - x, row * HEIGHT_STEP - HALF_SIZE - z)
      if (distance <= reach) visit(keyOf(column, row), distance)
    }
  }
}

function toColumn(metres: number): number {
  return Math.round((metres + HALF_SIZE) / HEIGHT_STEP)
}

function keyOf(column: number, row: number): string {
  return `${column},${row}`
}
