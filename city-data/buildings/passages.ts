import { boundsOf, contains } from '../geography/polygon.ts'
import type { Point } from '../geography/projection.ts'
import type { Building } from './buildings.ts'
import { densify } from '../geography/densify.ts'
import type { Street } from '../streets/streets.ts'

interface Stretch {
  a: Point
  b: Point
  width: number
}

interface IndoorPlace extends Point {
  /** Room needed around it, in metres. */
  reach: number
}

const CELL = 30
const NARROW = 3
const FOOT_ROOM = 0.7
const CAR_ROOM = 1.3
const SIDE_ROOM = 0.8
const NARROWEST = 1.6
/** A street that only brushes against a wall doesn't go through it. */
const SHARPEST_CROSSING = 0.2

/** Opens the walls of buildings that streets go through. Each opening becomes a wall of its own, without a ground floor. */
export function openPassages(buildings: Building[], streets: Street[]): Building[] {
  const cells = new Map<string, Stretch[]>()
  const indoors = placesIndoors(buildings, streets)
  for (const { points, width } of streets) {
    for (let i = 1; i < points.length; i++) {
      const stretch = { a: points[i - 1], b: points[i], width: Math.max(width, NARROWEST) + SIDE_ROOM * 2 }
      for (const key of cellsOf([stretch.a, stretch.b])) cells.set(key, [...(cells.get(key) ?? []), stretch])
    }
  }
  return buildings.map((building) => {
    const near = new Set([...cellsOf(building.rings[0])].flatMap((key) => cells.get(key) ?? []))
    const within = [...cellsOf(building.rings[0], CAR_ROOM)].flatMap((key) => indoors.get(key) ?? [])
    return near.size === 0 && within.length === 0 ? building : openBuilding(building, [...near], within)
  })
}

function openBuilding(building: Building, streets: Stretch[], indoors: IndoorPlace[]): Building {
  const [outer, ...courtyards] = building.rings
  const ring: Point[] = []
  const passages: number[] = []
  outer.forEach((a, i) => {
    const b = outer[(i + 1) % outer.length]
    const length = Math.hypot(b.x - a.x, b.z - a.z)
    const openings = merge([...streets.flatMap((street) => openingIn(a, b, street)), ...openingsAlong(a, b, length, indoors)])
    const at = (metres: number) => ({ x: a.x + ((b.x - a.x) * metres) / length, z: a.z + ((b.z - a.z) * metres) / length })
    ring.push(a)
    for (const [start, end] of openings) {
      if (start > 0.05) ring.push(at(start))
      passages.push(ring.length - 1)
      if (end < length - 0.05) ring.push(at(end))
    }
  })
  return passages.length === 0 ? building : { ...building, rings: [ring, ...courtyards], passages }
}

/** Where a street crosses a wall, in metres from the start of the wall. */
function openingIn(a: Point, b: Point, street: Stretch): [start: number, end: number][] {
  const wall = { x: b.x - a.x, z: b.z - a.z }
  const way = { x: street.b.x - street.a.x, z: street.b.z - street.a.z }
  const [wallLength, wayLength] = [Math.hypot(wall.x, wall.z), Math.hypot(way.x, way.z)]
  const cross = wall.x * way.z - wall.z * way.x
  const sharpness = Math.abs(cross) / (wallLength * wayLength || 1)
  if (sharpness < SHARPEST_CROSSING) return []
  const alongWall = ((street.a.x - a.x) * way.z - (street.a.z - a.z) * way.x) / cross
  const alongWay = ((street.a.x - a.x) * wall.z - (street.a.z - a.z) * wall.x) / cross
  if (alongWall < 0 || alongWall > 1 || alongWay < 0 || alongWay > 1) return []
  const half = street.width / 2 / sharpness
  const middle = alongWall * wallLength
  return [[Math.max(middle - half, 0), Math.min(middle + half, wallLength)]]
}

/** A street inside a building can run along a wall instead of crossing it, and then the wall is open all along. */
function openingsAlong(a: Point, b: Point, length: number, indoors: IndoorPlace[]): [start: number, end: number][] {
  return indoors.flatMap(({ x, z, reach }): [number, number][] => {
    const along = ((x - a.x) * (b.x - a.x) + (z - a.z) * (b.z - a.z)) / (length || 1)
    const aside = Math.abs((x - a.x) * (b.z - a.z) - (z - a.z) * (b.x - a.x)) / (length || 1)
    if (aside >= reach) return []
    const half = Math.sqrt(reach ** 2 - aside ** 2)
    const [start, end] = [Math.max(along - half, 0), Math.min(along + half, length)]
    return end - start > 0.05 ? [[start, end]] : []
  })
}

function placesIndoors(buildings: Building[], streets: Street[]): Map<string, IndoorPlace[]> {
  const rings = new Map<string, Point[][]>()
  for (const { rings: [ring] } of buildings) for (const key of cellsOf(ring)) rings.set(key, [...(rings.get(key) ?? []), ring])
  const places = streets.filter(({ bridge }) => !bridge).flatMap(({ points, width }) =>
    densify(points, 1)
      .filter((point) => rings.get(cellOf(point))?.some((ring) => contains(ring, point)))
      .map(({ x, z }) => ({ x, z, reach: width < NARROW ? FOOT_ROOM : CAR_ROOM })),
  )
  return Map.groupBy(places, cellOf)
}

function merge(openings: [start: number, end: number][]): [start: number, end: number][] {
  const merged: [start: number, end: number][] = []
  for (const [start, end] of openings.sort((a, b) => a[0] - b[0])) {
    const last = merged.at(-1)
    if (last && start <= last[1] + 0.3) last[1] = Math.max(last[1], end)
    else merged.push([start, end])
  }
  return merged
}

function cellOf({ x, z }: Point): string {
  return `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`
}

function cellsOf(points: Point[], margin = 0): Set<string> {
  const { minX, minZ, maxX, maxZ } = boundsOf(points)
  const keys = new Set<string>()
  for (let x = Math.floor((minX - margin) / CELL); x <= (maxX + margin) / CELL; x++) {
    for (let z = Math.floor((minZ - margin) / CELL); z <= (maxZ + margin) / CELL; z++) keys.add(`${x},${z}`)
  }
  return keys
}
