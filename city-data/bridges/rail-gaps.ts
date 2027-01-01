import type { HeightGrid } from '../geography/height-grid.ts'
import { boundsOf, distanceToSegment } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Street } from '../streets/streets.ts'

/** A stretch of a bridge without railing, in metres from its start. */
export interface RailGap {
  side: 'left' | 'right'
  start: number
  end: number
}

interface Stretch {
  street: Street
  a: Point
  b: Point
  /** Heights of a bridge's deck at both ends. Streets on the ground have none. */
  heights?: [number, number]
}

const CELL = 25
const STEP = 1
const FROM_KERB = 0.35
const SAME_LEVEL = 1.5
const NARROWEST = 1.4
/** Retaining walls lower than this need no railing. */
const LOW_DROP = 0.6

/** Finds where a bridge needs no railing: where other streets join it from the side, and beside low walls. */
export class RailGaps {
  private readonly cells = new Map<string, Stretch[]>()
  private readonly terrain: HeightGrid

  constructor(streets: Street[], decks: Map<Street, number[]>, terrain: HeightGrid) {
    this.terrain = terrain
    for (const street of streets) {
      const deck = decks.get(street)
      for (let i = 1; i < street.points.length; i++) {
        const [a, b] = [street.points[i - 1], street.points[i]]
        this.add({ street, a, b, ...(deck && { heights: [deck[i - 1], deck[i]] as [number, number] }) })
      }
    }
  }

  of(bridge: Street, deck: number[]): RailGap[] {
    const gaps: RailGap[] = []
    const reach = bridge.width / 2 + FROM_KERB
    let walked = 0
    for (let i = 1; i < bridge.points.length; i++) {
      const [a, b] = [bridge.points[i - 1], bridge.points[i]]
      const length = Math.hypot(b.x - a.x, b.z - a.z)
      if (length === 0) continue
      const [dx, dz] = [(b.x - a.x) / length, (b.z - a.z) / length]
      for (let along = 0; along < length; along += STEP) {
        const height = deck[i - 1] + ((deck[i] - deck[i - 1]) * along) / length
        for (const [side, sign] of [['left', -1], ['right', 1]] as const) {
          const point = { x: a.x + dx * along - dz * reach * sign, z: a.z + dz * along + dx * reach * sign }
          const isLow = bridge.isEmbankment && height - this.terrain.at(point) < LOW_DROP
          if (isLow || this.isOnStreet(point, height, bridge)) extend(gaps, side, walked + along)
        }
      }
      walked += length
    }
    return gaps
  }

  private isOnStreet(point: Point, height: number, bridge: Street): boolean {
    const near = this.cells.get(`${Math.floor(point.x / CELL)},${Math.floor(point.z / CELL)}`) ?? []
    return near.some(({ street, a, b, heights }) => {
      if (street === bridge || distanceToSegment(point, a, b) > Math.max(street.width / 2, NARROWEST)) return false
      const level = heights ? (heights[0] + heights[1]) / 2 : this.terrain.at(point)
      return Math.abs(level - height) < SAME_LEVEL
    })
  }

  private add(stretch: Stretch) {
    const margin = stretch.street.width / 2 + NARROWEST
    const { minX, minZ, maxX, maxZ } = boundsOf([stretch.a, stretch.b])
    for (let x = Math.floor((minX - margin) / CELL); x <= (maxX + margin) / CELL; x++) {
      for (let z = Math.floor((minZ - margin) / CELL); z <= (maxZ + margin) / CELL; z++) {
        const key = `${x},${z}`
        this.cells.set(key, [...(this.cells.get(key) ?? []), stretch])
      }
    }
  }
}

function extend(gaps: RailGap[], side: RailGap['side'], along: number) {
  const last = gaps.findLast((gap) => gap.side === side)
  if (last && along - last.end < STEP * 2.5) last.end = along + STEP
  else gaps.push({ side, start: Math.max(along - STEP, 0), end: along + STEP })
}
