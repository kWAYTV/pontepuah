import { densify } from '../geography/densify.ts'
import { pathLength, pointAt, slicePath } from '../geography/path-slices.ts'
import type { Point } from '../geography/projection.ts'
import { addJunction } from '../streets/added-junctions.ts'
import { BRIDGE_POINT_SPACING, type Street } from '../streets/streets.ts'

const FAST_ROADS = new Set<Street['kind']>(['motorway', 'trunk'])
const STEEPEST = 0.08
/** Shorter falls are only the survey's slump at the end of a bridge. */
const SLUMPED = 15
const LONGEST = 220
const SPACING = 5

/**
 * The map often marks only the river span of a viaduct as a bridge. The survey has no viaducts, so the rest looks
 * like a fast road that drops to the ground and then climbs a wall. Turns those stretches into bridges too.
 */
export function revealViaducts(streets: Street[], groundAt: (point: Point) => number): Street[] {
  const byNode = new Map<number, Street[]>()
  for (const street of streets) {
    for (const node of [street.from, street.to]) byNode.set(node, [...(byNode.get(node) ?? []), street])
  }
  const cuts = new Map<Street, { fromStart: number; fromEnd: number }>()
  for (const bridge of streets) {
    if (!bridge.bridge || !FAST_ROADS.has(bridge.kind)) continue
    for (const node of [bridge.from, bridge.to]) {
      const approach = followRoad(bridge, node, byNode)
      const length = hiddenLength(approach, groundAt)
      markHidden(approach, length, cuts)
    }
  }
  return streets.flatMap((street) => {
    const cut = cuts.get(street)
    return cut ? divide(street, cut) : [street]
  })
}

interface Stretch {
  street: Street
  forward: boolean
  points: Point[]
  length: number
}

/** The same road beyond the end of a bridge, up to the first place where it forks. */
function followRoad(bridge: Street, node: number, byNode: Map<number, Street[]>): Stretch[] {
  const road: Stretch[] = []
  let current = bridge
  let walked = 0
  while (walked < LONGEST) {
    const others = byNode.get(node)!.filter((street) => street !== current)
    if (others.length !== 1 || others[0].bridge || !FAST_ROADS.has(others[0].kind)) break
    const [street] = others
    const forward = street.from === node
    const points = forward ? street.points : street.points.toReversed()
    const length = pathLength(points)
    road.push({ street, forward, points, length })
    walked += length
    node = forward ? street.to : street.from
    current = street
  }
  return road
}

/** How far the road has to stay up to reach its later height without a climb no road has. */
function hiddenLength(road: Stretch[], groundAt: (point: Point) => number): number {
  const points = road.flatMap(({ points }) => points)
  const total = Math.min(pathLength(points), LONGEST)
  if (points.length === 0) return 0
  const start = groundAt(points[0])
  let best = { above: 0.8, distance: 0 }
  for (let distance = SPACING; distance <= total; distance += SPACING) {
    const above = groundAt(pointAt(points, distance)) - start - distance * STEEPEST
    if (above > best.above) best = { above, distance }
  }
  return best.distance > SLUMPED ? best.distance : 0
}

function markHidden(road: Stretch[], length: number, cuts: Map<Street, { fromStart: number; fromEnd: number }>) {
  let left = length
  for (const stretch of road) {
    if (left <= 0) return
    const cut = cuts.get(stretch.street) ?? { fromStart: 0, fromEnd: 0 }
    const side = stretch.forward ? 'fromStart' : 'fromEnd'
    cut[side] = Math.max(cut[side], Math.min(left, stretch.length))
    cuts.set(stretch.street, cut)
    left -= stretch.length
  }
}

function divide(street: Street, { fromStart, fromEnd }: { fromStart: number; fromEnd: number }): Street[] {
  const total = pathLength(street.points)
  if (fromStart + fromEnd > total - SPACING) return [{ ...street, points: densify(street.points, BRIDGE_POINT_SPACING), bridge: true }]
  const stops = [0, fromStart, total - fromEnd, total]
  const nodes = [street.from, fromStart > 0 ? addJunction() : street.from, fromEnd > 0 ? addJunction() : street.to, street.to]
  return [0, 1, 2].flatMap((part) =>
    stops[part + 1] - stops[part] < 0.01
      ? []
      : [{
          ...street,
          from: nodes[part],
          to: nodes[part + 1],
          nodes: [nodes[part], nodes[part + 1]],
          points: densify(slicePath(street.points, stops[part], stops[part + 1]), BRIDGE_POINT_SPACING),
          bridge: part !== 1,
        }],
  )
}
