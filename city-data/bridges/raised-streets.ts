import type { HeightGrid } from '../geography/height-grid.ts'
import { pathLength, slicePath } from '../geography/path-slices.ts'
import type { Point } from '../geography/projection.ts'
import { addJunction } from '../streets/added-junctions.ts'
import type { StreetProfile } from '../streets/street-profile.ts'
import type { Street } from '../streets/streets.ts'

const UNPAVED = new Set<Street['kind']>(['steps', 'path', 'track'])
/** The ground can be this much lower than the street before a wall has to hold it. */
const TOO_LOW = 0.4
/** Raised stretches go on until the ground is this close. */
const LEVEL = 0.12
/** And until the edges of the roadway are no lower than this, or the street would end in a heap. */
const LEVEL_EDGES = 0.5
/** Shorter stretches are made this long, so that no step is left where a street meets a bridge. */
const SHORTEST = 6
/** What is left of a street at each end has to be worth keeping. */
const SHORTEST_REST = 4

interface Raised {
  streets: Street[]
  /** Of the streets that stay on the ground. */
  profiles: Map<Street, StreetProfile>
  /** Of the raised ones, along their points. */
  decks: Map<Street, number[]>
}

/**
 * The ground has one height at each place, so it can't follow two streets side by side at different levels.
 * Puts the stretches it leaves in the air on top of retaining walls.
 */
export function raiseStreets(streets: Street[], profiles: Map<Street, StreetProfile>, terrain: HeightGrid): Raised {
  const raised: Raised = { streets: [], profiles: new Map(), decks: new Map() }
  for (const street of streets) {
    const profile = profiles.get(street)
    const stretches = profile && !UNPAVED.has(street.kind) ? findStretches(profile, street.width, terrain) : []
    if (stretches.length === 0) {
      raised.streets.push(street)
      if (profile) raised.profiles.set(street, profile)
      continue
    }
    cut(street, profile!, stretches, raised)
  }
  return raised
}

type Stretch = [start: number, end: number]

function findStretches({ points, heights }: StreetProfile, width: number, terrain: HeightGrid): Stretch[] {
  const walked = distances(points)
  const total = walked.at(-1)!
  const above = points.map((point, i) => heights[i] - terrain.at(point))
  const isLevel = points.map((_, i) => above[i] <= LEVEL && edgesOf(points, i, width).every((edge) => heights[i] - terrain.at(edge) <= LEVEL_EDGES))
  const stretches: Stretch[] = []
  const add = ([start, end]: Stretch) => {
    const previous = stretches.at(-1)
    if (previous && start - previous[1] < SHORTEST_REST) previous[1] = Math.max(previous[1], end)
    else stretches.push([start, end])
  }
  for (let i = 0; i < above.length; i++) {
    if (above[i] < TOO_LOW) continue
    let [first, last] = [i, i]
    while (first > 0 && !isLevel[first]) first--
    while (last < above.length - 1 && !isLevel[last]) last++
    add(lengthen([walked[first], walked[last]], total))
    i = last
  }
  return stretches.map(([start, end]) => [start < SHORTEST_REST ? 0 : start, total - end < SHORTEST_REST ? total : end])
}

function lengthen([start, end]: Stretch, total: number): Stretch {
  const missing = Math.max(SHORTEST - (end - start), 0) / 2
  return [Math.max(start - missing, 0), Math.min(end + missing, total)]
}

function edgesOf(points: Point[], i: number, width: number): Point[] {
  const [before, after] = [points[Math.max(i - 1, 0)], points[Math.min(i + 1, points.length - 1)]]
  const half = width / 2 / (Math.hypot(after.x - before.x, after.z - before.z) || 1)
  const [x, z] = [-(after.z - before.z) * half, (after.x - before.x) * half]
  return [{ x: points[i].x + x, z: points[i].z + z }, { x: points[i].x - x, z: points[i].z - z }]
}

function cut(street: Street, profile: StreetProfile, stretches: Stretch[], raised: Raised) {
  const total = pathLength(profile.points)
  const stops = [...new Set([0, ...stretches.flat(), total])]
  let from = street.from
  for (let i = 1; i < stops.length; i++) {
    const [start, end] = [stops[i - 1], stops[i]]
    const to = i === stops.length - 1 ? street.to : addJunction()
    const points = slicePath(profile.points, start, end)
    const heights = heightsAlong(profile, points, start)
    const isRaised = stretches.some(([a, b]) => a <= start && b >= end)
    const part: Street = { ...street, from, to, nodes: [from, to], points, bridge: isRaised, ...(isRaised && { isEmbankment: true }) }
    raised.streets.push(part)
    if (isRaised) raised.decks.set(part, heights)
    else raised.profiles.set(part, { points, heights })
    from = to
  }
}

function heightsAlong(profile: StreetProfile, points: Point[], start: number): number[] {
  const walked = distances(profile.points)
  return distances(points).map((distance) => {
    const along = start + distance
    const next = Math.max(walked.findIndex((value) => value >= along - 0.001), 1)
    const share = Math.min(Math.max((along - walked[next - 1]) / (walked[next] - walked[next - 1] || 1), 0), 1)
    return profile.heights[next - 1] + (profile.heights[next] - profile.heights[next - 1]) * share
  })
}

function distances(points: Point[]): number[] {
  let walked = 0
  return points.map(({ x, z }, i) => (walked += i === 0 ? 0 : Math.hypot(x - points[i - 1].x, z - points[i - 1].z)))
}
