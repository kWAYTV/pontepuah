import type { FurnitureKind } from '../../city-format/city.ts'
import { isInsideArea } from '../../city-format/area.ts'
import { fromLatLon, type Point } from '../geography/projection.ts'
import type { MapElement, Tags } from '../sources/openstreetmap.ts'
import type { NearbyStreets } from '../streets/nearby-streets.ts'
import { standBesideRoad } from '../streets/roadside.ts'

export interface FurniturePiece extends Point {
  kind: FurnitureKind
  /** Radians: 0 is east and a quarter turn is south. */
  heading: number
}

/** Hand-made monuments replace whatever the map has this close. */
const SAME_THING = 9
const COMPASS: Record<string, number> = { N: 0, NE: 45, E: 90, SE: 135, S: 180, SW: 225, W: 270, NW: 315 }

/** Everything small that people have put on the map: benches, bins, bus stops, stone crosses... */
export function readFurniture(objects: MapElement[], streets: NearbyStreets, monuments: Point[], isBuilt: (point: Point) => boolean): FurniturePiece[] {
  return objects.flatMap((object) => {
    const kind = object.tags && kindOf(object.tags)
    const position = positionOf(object)
    if (!kind || !position || !isInsideArea(position.x, position.z)) return []
    if (monuments.some(({ x, z }) => Math.hypot(x - position.x, z - position.z) < SAME_THING)) return []
    const place = standBesideRoad(position, streets, isBuilt)
    if (!place) return []
    const street = streets.nearest(place)
    return [{ kind, ...place, heading: directionOf(object.tags!) ?? (street ? towards(place, street.middle) : 0) }]
  })
}

function kindOf(tags: Tags): FurnitureKind | undefined {
  if (tags.highway === 'bus_stop') return 'bus-stop'
  if (tags.highway === 'traffic_signals') return 'traffic-light'
  if (tags.barrier === 'bollard') return 'bollard'
  if (tags.building === 'granary') return 'horreo'
  if (tags.historic === 'wayside_cross') return 'cruceiro'
  if (tags.historic === 'memorial') return tags.memorial === 'statue' ? 'statue' : tags.memorial === 'bust' ? 'bust' : 'stele'
  if (tags.tourism === 'artwork') return tags.artwork_type === 'statue' ? 'statue' : tags.artwork_type === 'mural' ? undefined : 'modern-sculpture'
  switch (tags.amenity) {
    case 'bench': return 'bench'
    case 'waste_basket': return 'bin'
    case 'recycling': return 'recycling'
    case 'bicycle_parking': return 'bike-rack'
    case 'fountain': return 'fountain'
  }
}

function positionOf({ lat, lon, geometry }: MapElement): Point | undefined {
  if (lat !== undefined && lon !== undefined) return fromLatLon({ lat, lon })
  if (!geometry?.length) return undefined
  const points = geometry.map(fromLatLon)
  return {
    x: points.reduce((sum, { x }) => sum + x, 0) / points.length,
    z: points.reduce((sum, { z }) => sum + z, 0) / points.length,
  }
}

/** The map counts degrees from north. */
function directionOf({ direction }: Tags): number | undefined {
  if (!direction) return undefined
  const degrees = COMPASS[direction] ?? Number(direction)
  return Number.isFinite(degrees) ? ((degrees - 90) * Math.PI) / 180 : undefined
}

function towards(from: Point, to: Point): number {
  return Math.atan2(to.z - from.z, to.x - from.x)
}
