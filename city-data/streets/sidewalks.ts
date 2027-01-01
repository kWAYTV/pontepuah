import type { StreetKind, SurfaceKind } from '../../city-format/city.ts'
import type { WallDistance } from '../buildings/wall-distance.ts'
import { placesAlong } from '../geography/along-path.ts'
import { fromLatLon, type Point } from '../geography/projection.ts'
import type { MapElement } from '../sources/openstreetmap.ts'
import type { Street } from './streets.ts'
import { surfaceOf } from './street-surfaces.ts'

export interface Sidewalks {
  /** Metres. */
  left: number
  right: number
  surface: SurfaceKind
}

/** Metres of pavement where no wall says how much there is. */
const USUAL: Partial<Record<StreetKind, number>> = { trunk: 2.2, primary: 2.2, secondary: 2.2, tertiary: 2, residential: 1.8 }
/** These have pavements even where there are no buildings. */
const CITY_ROADS = new Set<StreetKind>(['primary', 'secondary', 'tertiary'])
/** People share these from wall to wall. */
const SHARED = new Set<StreetKind>(['pedestrian', 'living'])
const SPACING = 5
const FARTHEST_WALL = 14
/** Streets with fewer walls than this beside them are roads through the countryside. */
const BUILT_UP = 0.25
const WIDEST = 4
const NARROWEST = 0.7
const COMFORTABLE = 1.2
const NARROWEST_LANE = 3
/** The centre was paved with granite, and the rest of the city has cement tiles. */
const GRANITE_CENTRE = 700
const SAME_STREET = 10

/** Measures how much room there is between each street and the walls beside it, and lays the pavements there. */
export function laySidewalks(streets: Street[], walls: WallDistance, elements: MapElement[]): Street[] {
  const mapped = mappedSidewalks(elements)
  const rooms = new Map(streets.filter(canHavePavement).map((street) => [street, { left: roomBeside(street, walls, -1), right: roomBeside(street, walls, 1) }]))
  const builtUp = builtUpNames(rooms)
  return streets.map((street) => {
    const room = rooms.get(street)
    if (!room) return street
    const fitting = narrowToFit(street, room)
    const [left, right] = (['left', 'right'] as const).map((side) => widthOf(fitting, room[side], street.sidewalkTags[side] ?? (builtUp.has(street.name) || undefined)))
    return left + right > 0 ? { ...fitting, sidewalks: { left, right, surface: surfaceBeside(fitting, mapped) } } : fitting
  })
}

function canHavePavement({ bridge, kind }: Street): boolean {
  return !bridge && (kind in USUAL || SHARED.has(kind))
}

/** Streets with buildings along most of them, whose pavement goes on past the gaps. */
function builtUpNames(rooms: Map<Street, { left?: number; right?: number }>): Set<string> {
  const pieces = Map.groupBy([...rooms].filter(([{ name }]) => name), ([{ name }]) => name)
  return new Set([...pieces].filter(([, beside]) => beside.filter(([, { left, right }]) => left ?? right).length > beside.length / 2).map(([name]) => name))
}

/** From the middle of the street to the walls on one side, in metres, or undefined out of town. */
function roomBeside({ points }: Street, walls: WallDistance, side: -1 | 1): number | undefined {
  const places = placesAlong(points, SPACING)
  const found = places
    .map((place) => walls.from(place, place.heading + (side * Math.PI) / 2, FARTHEST_WALL))
    .filter((distance) => distance !== undefined)
    .sort((a, b) => a - b)
  return found.length < places.length * BUILT_UP ? undefined : found[Math.floor(found.length / 2)]
}

/** A typical roadway can be too wide for the real street, and then there is no room for people. */
function narrowToFit(street: Street, { left, right }: { left?: number; right?: number }): Street {
  if (!street.isWidthGuessed || SHARED.has(street.kind) || left === undefined || right === undefined) return street
  const room = 2 * Math.min(left, right)
  const width = Math.max(Math.min(street.width, room - COMFORTABLE * 2), NARROWEST_LANE)
  return width < street.width ? { ...street, width } : street
}

function widthOf({ kind, width, name }: Street, room: number | undefined, isMapped: boolean | undefined): number {
  if (isMapped === false || !name) return 0
  if (room === undefined) return isMapped || (name && CITY_ROADS.has(kind)) ? (USUAL[kind] ?? 0) : 0
  const free = Math.min(room - width / 2, WIDEST)
  return free >= NARROWEST ? free : 0
}

function surfaceBeside({ kind, surface, points }: Street, mapped: { places: Point[]; surface: SurfaceKind }[]): SurfaceKind {
  if (SHARED.has(kind) || surface === 'slabs' || surface === 'sett') return surface === 'asphalt' ? 'slabs' : surface
  const middle = points[Math.floor(points.length / 2)]
  const beside = mapped.find(({ places }) => places.some(({ x, z }) => Math.hypot(x - middle.x, z - middle.z) < SAME_STREET))
  return beside?.surface ?? (Math.hypot(middle.x, middle.z) < GRANITE_CENTRE ? 'slabs' : 'tiles')
}

function mappedSidewalks(elements: MapElement[]): { places: Point[]; surface: SurfaceKind }[] {
  return elements
    .filter(({ tags, geometry }) => tags?.footway === 'sidewalk' && tags.surface && geometry)
    .map(({ tags, geometry }) => ({ places: placesAlong(geometry!.map(fromLatLon), SPACING), surface: surfaceOf(tags!, 'footway') }))
}
