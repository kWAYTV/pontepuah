import { boundsOf, contains } from '../geography/polygon.ts'
import { fromLatLon, fromUtm, type Point } from '../geography/projection.ts'
import { sampleInside } from '../geography/sample-inside.ts'
import type { CadastrePart } from '../sources/cadastre.ts'
import type { MapElement } from '../sources/openstreetmap.ts'

export interface BuildingOutline {
  reference: string
  floors: number
  /** Outer ring first, then courtyards. */
  rings: Point[][]
}

const CELL = 50
const SPACING = 1.5
const MOST_COVERED = 0.25
const NOT_STANDING = new Set(['no', 'construction', 'ruins', 'roof'])

export function cadastreOutlines(parts: CadastrePart[]): BuildingOutline[] {
  return parts.map(({ reference, floors, rings }) => ({ reference, floors, rings: rings.map(toPoints).filter(isShape) }))
}

/** Buildings on the map that the Cadastre doesn't have, mostly new ones and public ones. */
export function unregisteredOutlines(elements: MapElement[], registered: BuildingOutline[]): BuildingOutline[] {
  const covered = groupByCell(registered)
  return elements.flatMap(({ id, tags, geometry }) => {
    if (!tags?.building || !geometry || NOT_STANDING.has(tags.building) || tags.historic === 'ruins') return []
    const ring = withoutStraightPoints(geometry.slice(0, -1).map(fromLatLon))
    if (!isShape(ring)) return []
    const samples = sampleInside([ring], SPACING)
    const taken = samples.filter((point) => covered.get(cellOf(point))?.some((outer) => contains(outer, point)))
    if (samples.length === 0 || taken.length > samples.length * MOST_COVERED) return []
    return [{ reference: `osm-${id}`, floors: Math.max(Math.round(Number(tags['building:levels'])) || 1, 1), rings: [ring] }]
  })
}

function groupByCell(outlines: BuildingOutline[]): Map<string, Point[][]> {
  const cells = new Map<string, Point[][]>()
  for (const { rings } of outlines) {
    if (rings.length === 0) continue
    const { minX, minZ, maxX, maxZ } = boundsOf(rings[0])
    for (let x = Math.floor(minX / CELL); x <= maxX / CELL; x++) {
      for (let z = Math.floor(minZ / CELL); z <= maxZ / CELL; z++) {
        cells.set(`${x},${z}`, [...(cells.get(`${x},${z}`) ?? []), rings[0]])
      }
    }
  }
  return cells
}

function cellOf({ x, z }: Point): string {
  return `${Math.floor(x / CELL)},${Math.floor(z / CELL)}`
}

function isShape(ring: Point[]): boolean {
  return ring.length > 2
}

/** Drops the repeated last point. */
function toPoints(ring: number[]): Point[] {
  const points: Point[] = []
  for (let i = 0; i < ring.length - 2; i += 2) points.push(fromUtm(ring[i], ring[i + 1]))
  return withoutStraightPoints(points)
}

function withoutStraightPoints(points: Point[]): Point[] {
  return points.filter((point, i) => {
    const before = points[(i + points.length - 1) % points.length]
    const after = points[(i + 1) % points.length]
    const cross = (point.x - before.x) * (after.z - point.z) - (point.z - before.z) * (after.x - point.x)
    return Math.abs(cross) > 0.02 * Math.hypot(after.x - before.x, after.z - before.z)
  })
}
