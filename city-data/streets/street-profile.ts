import { densify } from '../geography/densify.ts'
import type { Point } from '../geography/projection.ts'
import type { Street } from './streets.ts'

/** How far back from a bridge the road can have slumped in the survey. */
const SLUMPED = 15
const STEEPEST_APPROACH = 0.08

/** Junctions where a bridge meets the ground. */
export function findBridgeEnds(streets: Street[]): Set<number> {
  const onBridge = new Set(streets.filter(({ bridge }) => bridge).flatMap(({ from, to }) => [from, to]))
  return new Set(streets.filter(({ bridge }) => !bridge).flatMap(({ from, to }) => [from, to]).filter((node) => onBridge.has(node)))
}

/**
 * Where bridges are removed from the survey, the road falls away before it reaches them.
 * Holds it up to the height it has a few metres back. `heights` go along `points`, which start at the bridge.
 */
export function holdUpApproach(points: Point[], heights: number[]): number[] {
  const walked: number[] = [0]
  for (let i = 1; i < points.length; i++) {
    walked.push(walked[i - 1] + Math.hypot(points[i].x - points[i - 1].x, points[i].z - points[i - 1].z))
  }
  const end = walked.findIndex((distance) => distance > SLUMPED)
  const near = end === -1 ? points.length : end
  return heights.map((height, i) => {
    if (i >= near) return height
    let held = height
    for (let j = i + 1; j < near; j++) held = Math.max(held, heights[j] - (walked[j] - walked[i]) * STEEPEST_APPROACH)
    return held
  })
}

const SPACING = 2.5
/** How far along a street its height is averaged, each way. */
const SMOOTHED = 15

/** The height of a street along its length. */
export interface StreetProfile {
  points: Point[]
  heights: number[]
}

export function profileStreets(streets: Street[], groundAt: (point: Point) => number): Map<Street, StreetProfile> {
  const bridgeEnds = findBridgeEnds(streets)
  return new Map(
    streets.filter(({ bridge }) => !bridge).map((street) => {
      const points = densify(street.points, SPACING)
      let heights = smooth(points.map(groundAt))
      if (bridgeEnds.has(street.from)) heights = holdUpApproach(points, heights)
      if (bridgeEnds.has(street.to)) heights = holdUpApproach(points.toReversed(), heights.toReversed()).toReversed()
      return [street, { points, heights }]
    }),
  )
}

/** The height of the ground where each bridge lands. */
export function landingHeights(profiles: Map<Street, StreetProfile>): Map<number, number> {
  const landings = new Map<number, number>()
  const raise = (node: number, height: number) => landings.set(node, Math.max(landings.get(node) ?? -Infinity, height))
  for (const [{ from, to }, { heights }] of profiles) {
    raise(from, heights[0])
    raise(to, heights.at(-1)!)
  }
  return landings
}

function smooth(heights: number[]): number[] {
  const reach = Math.round(SMOOTHED / SPACING)
  return heights.map((_, i) => {
    // The same reach both ways keeps slopes straight up to the ends, where streets meet.
    const near = Math.min(reach, Math.max(i, 1), Math.max(heights.length - 1 - i, 1))
    const around = heights.slice(Math.max(i - near, 0), i + near + 1)
    return around.reduce((sum, height) => sum + height, 0) / around.length
  })
}
