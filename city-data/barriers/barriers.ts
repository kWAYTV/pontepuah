import type { BarrierKind } from '../../city-format/city.ts'
import { isInsideArea } from '../../city-format/area.ts'
import { densify } from '../geography/densify.ts'
import { contains, distanceToSegment } from '../geography/polygon.ts'
import { fromLatLon, type LatLon, type Point } from '../geography/projection.ts'
import type { MapElement, Tags } from '../sources/openstreetmap.ts'
import type { NearbyStreets } from '../streets/nearby-streets.ts'

export interface Barrier {
  kind: BarrierKind
  /** Metres. */
  height: number
  points: Point[]
}

const KINDS: Record<string, { kind: BarrierKind; height: number }> = {
  wall: { kind: 'wall', height: 1.8 },
  retaining_wall: { kind: 'wall', height: 1.1 },
  city_wall: { kind: 'wall', height: 5 },
  fence: { kind: 'fence', height: 1.6 },
  hedge: { kind: 'hedge', height: 1.5 },
}
const PIECE = 2.5
const GATE_WIDTH = 2.2
const SHORTEST = 1

const RAILING_HEIGHT = 1.1
/** From the shoreline to where the bank is level enough to walk on. */
const SHORE_TO_RAILING = 3.8
/** Railings only stand where people walk or drive beside the water. */
const STREET_TO_RAILING = 16

export function readBarriers(elements: MapElement[], streets: NearbyStreets): Barrier[] {
  const gates = new Set(elements.filter(({ tags }) => /gate|entrance|bollard/.test(tags?.barrier ?? '')).map(nodeKey))
  return elements.flatMap(({ type, tags, geometry }) => {
    const look = type === 'way' && tags?.barrier ? KINDS[tags.barrier] : undefined
    if (!look || !geometry) return []
    const isOpen = (point: Point) =>
      !isInsideArea(point.x, point.z) || streets.isOnRoadway(point) || nearGate(point, geometry, gates)
    return cut(geometry.map(fromLatLon), isOpen).map((points) => ({ kind: look.kind, height: heightOf(tags!) ?? look.height, points }))
  })
}

/** The map doesn't draw the railings along the river, so they follow its shore wherever there is a street beside it. */
export function railShore(sea: Point[], streets: NearbyStreets): Barrier[] {
  const inland = moveInland(densify([...sea, sea[0]], PIECE))
  const isOpen = (point: Point) =>
    !isInsideArea(point.x, point.z) ||
    contains(sea, point) ||
    streets.isOnRoadway(point) ||
    !streets.isStreetWithin(point, STREET_TO_RAILING)
  return cut(inland, isOpen).map((points) => ({ kind: 'railing', height: RAILING_HEIGHT, points }))
}

function moveInland(shore: Point[]): Point[] {
  return shore.map((point, i) => {
    const before = shore[Math.max(i - 2, 0)]
    const after = shore[Math.min(i + 2, shore.length - 1)]
    const length = Math.hypot(after.x - before.x, after.z - before.z) || 1
    const side = { x: ((after.z - before.z) / length) * SHORE_TO_RAILING, z: ((before.x - after.x) / length) * SHORE_TO_RAILING }
    const left = { x: point.x + side.x, z: point.z + side.z }
    return contains(shore, left) ? { x: point.x - side.x, z: point.z - side.z } : left
  })
}

/** Splits a line where something has to pass through it. */
function cut(line: Point[], isOpen: (point: Point) => boolean): Point[][] {
  const pieces: Point[][] = []
  let piece: Point[] = []
  const finish = () => {
    if (lengthOf(piece) > SHORTEST) pieces.push(withoutMiddles(piece))
    piece = []
  }
  for (const point of densify(line, PIECE)) {
    if (isOpen(point)) finish()
    else piece.push(point)
  }
  finish()
  return pieces
}

function withoutMiddles(points: Point[]): Point[] {
  return points.filter(
    (point, i) => i === 0 || i === points.length - 1 || distanceToSegment(point, points[i - 1], points[i + 1]) > 0.02,
  )
}

function lengthOf(points: Point[]): number {
  return points.reduce((sum, { x, z }, i) => (i === 0 ? 0 : sum + Math.hypot(x - points[i - 1].x, z - points[i - 1].z)), 0)
}

function nearGate({ x, z }: Point, geometry: LatLon[], gates: Set<string>): boolean {
  return geometry.some((node) => {
    if (!gates.has(nodeKey(node))) return false
    const gate = fromLatLon(node)
    return Math.hypot(gate.x - x, gate.z - z) < GATE_WIDTH
  })
}

function nodeKey({ lat, lon }: { lat?: number; lon?: number }): string {
  return `${lat},${lon}`
}

function heightOf(tags: Tags): number | undefined {
  const height = Number.parseFloat(tags.height)
  return height > 0.3 && height < 15 ? height : undefined
}
