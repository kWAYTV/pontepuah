import type { Point } from '../geography/projection.ts'
import type { StreetProfile } from '../streets/street-profile.ts'
import type { Street } from '../streets/streets.ts'

interface Span {
  bridge: Street
  a: Point
  b: Point
  heights: [number, number]
}

const CELL = 30
const CAR_CLEARANCE = 4.4
const FOOT_CLEARANCE = 2.9
const NARROW = 3
/** Streets are never dug deeper than this: then it is the bridge that is wrong. */
const DEEPEST = 4
const RAMP = 0.12

/** The survey fills in the ground under some bridges. Digs the streets that cross below deep enough to pass. */
export function digUnderpasses(profiles: Map<Street, StreetProfile>, decks: Map<Street, number[]>): Map<Street, StreetProfile> {
  const spans = new Map<string, Span[]>()
  for (const [bridge, deck] of decks) {
    if (bridge.width < NARROW) continue
    for (let i = 1; i < bridge.points.length; i++) {
      const span: Span = { bridge, a: bridge.points[i - 1], b: bridge.points[i], heights: [deck[i - 1], deck[i]] }
      const middle = { x: (span.a.x + span.b.x) / 2, z: (span.a.z + span.b.z) / 2 }
      spans.set(cellOf(middle), [...(spans.get(cellOf(middle)) ?? []), span])
    }
  }
  return new Map([...profiles].map(([street, profile]) => [street, dig(street, profile, spans)]))
}

function dig(street: Street, profile: StreetProfile, spans: Map<string, Span[]>): StreetProfile {
  const { points } = profile
  let { heights } = profile
  const clearance = street.width < NARROW ? FOOT_CLEARANCE : CAR_CLEARANCE
  const walked = distances(points)
  for (let i = 1; i < points.length; i++) {
    for (const { bridge, a, b, heights: deck } of around(points[i], spans)) {
      const isJoined = [bridge.from, bridge.to].some((node) => node === street.from || node === street.to)
      if (isJoined || !cross(points[i - 1], points[i], a, b)) continue
      const floor = Math.min(...deck) - clearance
      const depth = heights[i] - floor
      if (depth <= 0 || depth > DEEPEST) continue
      const flat = bridge.width / 2 + 1
      heights = heights.map((height, k) => Math.min(height, floor + Math.max(Math.abs(walked[k] - walked[i]) - flat, 0) * RAMP))
    }
  }
  return { points, heights }
}

function around({ x, z }: Point, spans: Map<string, Span[]>): Span[] {
  const found: Span[] = []
  for (const dx of [-CELL, 0, CELL]) for (const dz of [-CELL, 0, CELL]) found.push(...(spans.get(cellOf({ x: x + dx, z: z + dz })) ?? []))
  return found
}

function cross(a: Point, b: Point, c: Point, d: Point): boolean {
  return side(a, b, c) !== side(a, b, d) && side(c, d, a) !== side(c, d, b)
}

function side(a: Point, b: Point, { x, z }: Point): boolean {
  return (b.x - a.x) * (z - a.z) > (b.z - a.z) * (x - a.x)
}

function distances(points: Point[]): number[] {
  let walked = 0
  return points.map(({ x, z }, i) => (walked += i === 0 ? 0 : Math.hypot(x - points[i - 1].x, z - points[i - 1].z)))
}

function cellOf({ x, z }: Point): string {
  return `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`
}
