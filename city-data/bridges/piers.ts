import type { HeightGrid } from '../geography/height-grid.ts'
import type { Point } from '../geography/projection.ts'
import type { NearbyStreets } from '../streets/nearby-streets.ts'
import type { Street } from '../streets/streets.ts'

/** Metres from the start of the bridge, and the height of the ground it stands on. */
export interface Pier {
  along: number
  foot: number
}

const SPAN = 26
const NARROWEST = 3.4
const LOWEST = 3
const CLEAR_OF_ROAD = 1.6
const SHIFTS = [0, 3, -3, 6, -6, 9, -9]
/** These have their own supports in the Blender models. */
const MODELLED = new Set(['Ponte do Burgo', 'Ponte dos Tirantes'])

/** Stands a pier under every span of the higher bridges, out of the way of the streets below. */
export function placePiers(street: Street, deck: number[], terrain: HeightGrid, below: NearbyStreets): Pier[] {
  if (street.width < NARROWEST || MODELLED.has(street.name)) return []
  const stops = distancesAlong(street.points)
  const total = stops.at(-1)!
  const count = Math.round(total / SPAN)
  return Array.from({ length: Math.max(count - 1, 0) }, (_, i) => (total * (i + 1)) / count).flatMap((wanted) => {
    for (const shift of SHIFTS) {
      const along = wanted + shift
      if (along < 2 || along > total - 2) continue
      const { point, height } = at(street.points, deck, stops, along)
      const foot = terrain.at(point)
      if (height - foot < LOWEST) continue
      if (!below.isStreetWithin(point, CLEAR_OF_ROAD)) return [{ along, foot }]
    }
    return []
  })
}

function distancesAlong(points: Point[]): number[] {
  let walked = 0
  return points.map(({ x, z }, i) => (i === 0 ? 0 : (walked += Math.hypot(x - points[i - 1].x, z - points[i - 1].z))))
}

function at(points: Point[], deck: number[], stops: number[], along: number) {
  const next = Math.max(stops.findIndex((stop) => stop >= along), 1)
  const share = (along - stops[next - 1]) / (stops[next] - stops[next - 1] || 1)
  const [a, b] = [points[next - 1], points[next]]
  return {
    point: { x: a.x + (b.x - a.x) * share, z: a.z + (b.z - a.z) * share },
    height: deck[next - 1] + (deck[next] - deck[next - 1]) * share,
  }
}
