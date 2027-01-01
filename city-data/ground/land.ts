import type { LandKind, SurfaceKind } from '../../city-format/city.ts'
import { joinLines } from '../geography/join-lines.ts'
import { area } from '../geography/polygon.ts'
import { fromLatLon, type LatLon, type Point } from '../geography/projection.ts'
import type { MapElement, Tags } from '../sources/openstreetmap.ts'
import { surfaceOf } from '../streets/street-surfaces.ts'

export interface LandArea {
  kind: LandKind
  ring: Point[]
  /** Only for squares. */
  surface?: SurfaceKind
}

const LANDUSE: Record<string, LandKind> = {
  residential: 'urban',
  retail: 'urban',
  commercial: 'urban',
  religious: 'urban',
  construction: 'urban',
  brownfield: 'scrub',
  industrial: 'industrial',
  harbour: 'industrial',
  military: 'industrial',
  farmyard: 'farmland',
  farmland: 'farmland',
  orchard: 'farmland',
  forest: 'forest',
  grass: 'grass',
  meadow: 'grass',
  village_green: 'grass',
  greenfield: 'grass',
  recreation_ground: 'grass',
  flowerbed: 'garden',
  cemetery: 'cemetery',
}

const NATURAL: Record<string, LandKind> = {
  wood: 'forest',
  scrub: 'scrub',
  heath: 'scrub',
  grassland: 'grass',
  beach: 'sand',
  sand: 'sand',
  wetland: 'marsh',
  mud: 'marsh',
  water: 'water',
}

const LEISURE: Record<string, LandKind> = {
  park: 'grass',
  garden: 'garden',
  pitch: 'pitch',
  track: 'playground',
  playground: 'playground',
}

const STREAM_WIDTH: Record<string, number> = { stream: 1.5, canal: 5, river: 0 }
const SMALLEST_AREA = 12

export function readLand(elements: MapElement[]): LandArea[] {
  const areas: LandArea[] = []
  for (const element of elements) {
    if (!element.tags) continue
    const kind = kindOf(element.tags)
    const surface = kind === 'plaza' ? surfaceOf(element.tags, 'pedestrian') : undefined
    if (kind) areas.push(...ringsOf(element).map((ring) => ({ kind, ring, ...(surface && { surface }) })))
    const width = STREAM_WIDTH[element.tags.waterway]
    if (width && element.geometry && !element.tags.tunnel) {
      areas.push({ kind: 'stream', ring: element.geometry.map(fromLatLon) })
    }
  }
  return areas
    .filter(({ kind, ring }) => kind === 'stream' || area(ring) > SMALLEST_AREA)
    .sort(byArea)
}

/** Larger areas come first, so smaller ones are painted over them. */
export function byArea(a: LandArea, b: LandArea): number {
  return rank(b) - rank(a)
}

function rank({ kind, ring }: LandArea): number {
  return kind === 'stream' ? 0 : area(ring)
}

function kindOf(tags: Tags): LandKind | undefined {
  if (tags.place === 'square' || (tags.highway === 'pedestrian' && tags.area === 'yes')) return 'plaza'
  if (tags.amenity === 'parking' && !['underground', 'multi-storey'].includes(tags.parking)) return 'parking'
  return LEISURE[tags.leisure] ?? NATURAL[tags.natural] ?? LANDUSE[tags.landuse]
}

function ringsOf(element: MapElement): Point[][] {
  if (element.type === 'way' && element.geometry) return [element.geometry.map(fromLatLon)]
  const outer = (element.members ?? [])
    .filter(({ role, geometry }) => role !== 'inner' && geometry)
    .map(({ geometry }) => geometry!.filter((position): position is LatLon => position !== null).map(fromLatLon))
  return joinLines(outer)
}
