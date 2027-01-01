import { placesAlong } from '../geography/along-path.ts'
import type { Point } from '../geography/projection.ts'
import type { Street } from '../streets/streets.ts'
import type { FurniturePiece } from './surveyed-furniture.ts'

const SPACING = 26
const FROM_KERB = 0.5
const FROM_WALL = 0.4
const SHORTEST_STREET = 18
/** Nothing else stands this close to a lamp. */
const APART = 2.5

/** Lamps on alternate sides of every street with pavements. Nobody has mapped the real ones. */
export function lightStreets(streets: Street[], isFree: (point: Point) => boolean, others: Point[]): FurniturePiece[] {
  const taken = new TakenPlaces(others)
  return streets.flatMap((street) => {
    const room = street.sidewalks
    if (!room || street.bridge || isShort(street.points)) return []
    return placesAlong(street.points, SPACING).flatMap((middle, i) => {
      const sides = i % 2 === 0 ? ([1, -1] as const) : ([-1, 1] as const)
      for (const side of sides) {
        const width = side === 1 ? room.right : room.left
        if (width < FROM_KERB) continue
        const isShared = street.kind === 'pedestrian' || street.kind === 'living'
        const away = street.width / 2 + (isShared ? width - FROM_WALL : FROM_KERB)
        const place = { x: middle.x - Math.sin(middle.heading) * away * side, z: middle.z + Math.cos(middle.heading) * away * side }
        if (!isFree(place) || !taken.claim(place)) continue
        return [{ kind: 'street-lamp' as const, ...place, heading: middle.heading - (side * Math.PI) / 2 }]
      }
      return []
    })
  })
}

function isShort(points: Point[]): boolean {
  let length = 0
  for (let i = 1; i < points.length; i++) length += Math.hypot(points[i].x - points[i - 1].x, points[i].z - points[i - 1].z)
  return length < SHORTEST_STREET
}

class TakenPlaces {
  private readonly cells = new Map<string, Point[]>()

  constructor(points: Point[]) {
    for (const point of points) this.add(point)
  }

  claim(point: Point): boolean {
    const [column, row] = [Math.floor(point.x / APART), Math.floor(point.z / APART)]
    for (let c = column - 1; c <= column + 1; c++) {
      for (let r = row - 1; r <= row + 1; r++) {
        if (this.cells.get(`${c},${r}`)?.some(({ x, z }) => Math.hypot(x - point.x, z - point.z) < APART)) return false
      }
    }
    this.add(point)
    return true
  }

  private add(point: Point) {
    const key = `${Math.floor(point.x / APART)},${Math.floor(point.z / APART)}`
    this.cells.set(key, [...(this.cells.get(key) ?? []), point])
  }
}
