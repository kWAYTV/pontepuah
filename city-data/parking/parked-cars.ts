import type { ParkedKind } from '../../city-format/city.ts'
import type { LandArea } from '../ground/land.ts'
import { contains } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { NearbyStreets } from '../streets/nearby-streets.ts'

export interface ParkedCar extends Point {
  /** Radians. */
  heading: number
  kind: ParkedKind
}

const BAY = { width: 2.7, length: 5 }
const PARALLEL_BAY = 5.9
const AISLE = 6
/** Strips narrower than this only fit cars parked in line. */
const NARROW = 4
const EDGE = 0.3
const OCCUPIED = 0.66
const CAR = { length: 4.4, width: 1.8 }

/** Cars in the bays of every car park on the map. */
export function parkCars(land: LandArea[], streets: NearbyStreets, isTaken: (point: Point) => boolean): ParkedCar[] {
  return land.filter(({ kind }) => kind === 'parking').flatMap(({ ring }) => {
    const { along, across, length, width, start } = alignWith(ring)
    const at = (u: number, v: number) => ({ x: start.x + along.x * u + across.x * v, z: start.z + along.z * u + across.z * v })
    const turn = Math.atan2(along.z, along.x)
    const bays = width < NARROW ? lineUp(length, width, turn) : rowUp(length, width, turn)
    return bays.flatMap(({ u, v, heading }) => {
      const place = at(u, v)
      const isFree = footprint(place, heading).every((corner) => contains(ring, corner) && !streets.isOnRoadway(corner) && !isTaken(corner))
      return isFree && chance(place) < OCCUPIED ? [{ ...place, kind: 'everyday' as const, heading: chance(place, 1) < 0.25 ? heading + Math.PI : heading }] : []
    })
  })
}

interface Bay {
  u: number
  v: number
  heading: number
}

function lineUp(length: number, width: number, turn: number): Bay[] {
  return Array.from({ length: Math.floor(length / PARALLEL_BAY) }, (_, i) => ({ u: (i + 0.5) * PARALLEL_BAY, v: width / 2, heading: turn }))
}

/** Rows of bays back to back, with aisles between them. */
function rowUp(length: number, width: number, turn: number): Bay[] {
  const bays: Bay[] = []
  let v = EDGE + BAY.length / 2
  for (let row = 0; v + BAY.length / 2 <= width + 0.4; row++) {
    const heading = turn + (row % 2 === 0 ? 1 : -1) * (Math.PI / 2)
    for (let u = EDGE + BAY.width / 2; u < length; u += BAY.width) bays.push({ u, v, heading })
    v += BAY.length + (row % 2 === 0 ? AISLE : 0)
  }
  return bays
}

/** The frame of the longest side of a car park. */
function alignWith(ring: Point[]) {
  let along = { x: 1, z: 0 }
  let longest = 0
  ring.forEach((a, i) => {
    const b = ring[(i + 1) % ring.length]
    const length = Math.hypot(b.x - a.x, b.z - a.z)
    if (length <= longest) return
    longest = length
    along = { x: (b.x - a.x) / length, z: (b.z - a.z) / length }
  })
  const across = { x: -along.z, z: along.x }
  const us = ring.map(({ x, z }) => x * along.x + z * along.z)
  const vs = ring.map(({ x, z }) => x * across.x + z * across.z)
  const [u, v] = [Math.min(...us), Math.min(...vs)]
  return {
    along,
    across,
    length: Math.max(...us) - u,
    width: Math.max(...vs) - v,
    start: { x: along.x * u + across.x * v, z: along.z * u + across.z * v },
  }
}

function footprint({ x, z }: Point, heading: number): Point[] {
  const [cos, sin] = [Math.cos(heading), Math.sin(heading)]
  return [[1, 1], [1, -1], [-1, 1], [-1, -1], [0, 0]].map(([front, side]) => {
    const [u, v] = [(front * CAR.length) / 2.2, (side * CAR.width) / 2.2]
    return { x: x + cos * u - sin * v, z: z + sin * u + cos * v }
  })
}

function chance({ x, z }: Point, salt = 0): number {
  const value = Math.sin(x * 12.9898 + z * 78.233 + salt * 37.7) * 43758.5453
  return value - Math.floor(value)
}
