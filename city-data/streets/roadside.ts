import type { Point } from '../geography/projection.ts'
import type { NearbyStreets } from './nearby-streets.ts'

const FROM_KERB = 0.6
const PUSHES = 4
const SEARCH_STEP = 1
const SEARCH_REACH = 8
const DIRECTIONS = 12

/** Moves whatever stands on a roadway to the closest free place beside it. There may be none. */
export function standBesideRoad(point: Point, streets: NearbyStreets, isBuilt: (point: Point) => boolean): Point | undefined {
  const isFree = (place: Point) => !streets.isOnRoadway(place) && !isBuilt(place)
  let place = point
  for (let push = 0; push < PUSHES && streets.isOnRoadway(place); push++) place = besideNearest(place, streets)
  if (isFree(place)) return place
  for (let reach = SEARCH_STEP; reach <= SEARCH_REACH; reach += SEARCH_STEP) {
    for (let i = 0; i < DIRECTIONS; i++) {
      const angle = (i / DIRECTIONS) * Math.PI * 2
      const around = { x: point.x + Math.cos(angle) * reach, z: point.z + Math.sin(angle) * reach }
      if (isFree(around)) return around
    }
  }
  return undefined
}

function besideNearest(point: Point, streets: NearbyStreets): Point {
  const { middle, fromMiddle, beyondKerb } = streets.nearest(point)!
  const [dx, dz] = fromMiddle < 0.05 ? [1, 0] : [(point.x - middle.x) / fromMiddle, (point.z - middle.z) / fromMiddle]
  const distance = FROM_KERB - beyondKerb
  return { x: point.x + dx * distance, z: point.z + dz * distance }
}
