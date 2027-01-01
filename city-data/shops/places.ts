import { isInsideArea } from '../../city-format/area.ts'
import type { PlaceKind, Trade } from '../../city-format/city.ts'
import { center } from '../geography/polygon.ts'
import { fromLatLon, type LatLon, type Point } from '../geography/projection.ts'
import type { MapElement, Tags } from '../sources/openstreetmap.ts'
import { tradeOfTags } from './shop-trades.ts'
import type { Shop } from './shops.ts'

export interface Place extends Point {
  name: string
  kind: PlaceKind
}

const FOOD = new Set(['restaurant', 'cafe', 'bar', 'pub', 'fast_food', 'ice_cream', 'biergarten', 'nightclub'])
const CULTURE = new Set(['theatre', 'cinema', 'library', 'arts_centre', 'university', 'museum', 'gallery'])
const HOTELS = new Set(['hotel', 'hostel', 'guest_house', 'apartment', 'motel'])
const SPORT = new Set(['stadium', 'sports_centre', 'pitch', 'track', 'marina'])

const KIND_OF_TRADE: Partial<Record<Trade, PlaceKind>> = {
  bar: 'food',
  cafe: 'food',
  restaurant: 'food',
  hotel: 'hotel',
  bank: 'service',
  office: 'service',
  pharmacy: 'service',
}

/** Shops come from their own list, which knows better where their doors are. */
export function readPlaces(elements: MapElement[], shops: Shop[]): Place[] {
  const places = new Map<string, Place>()
  for (const element of elements) {
    const { tags } = element
    const name = tags && nameOf(tags)
    if (!tags || !name || tradeOfTags(tags)) continue
    const kind = kindOf(tags)
    const position = positionOf(element)
    if (!kind || !position || !isInsideArea(position.x, position.z)) continue
    const key = `${name}@${Math.round(position.x / 60)},${Math.round(position.z / 60)}`
    if (!places.has(key)) places.set(key, { name, kind, ...position })
  }
  for (const { name, trade, x, z } of shops) {
    const key = `${name}@${Math.round(x / 60)},${Math.round(z / 60)}`
    if (!places.has(key)) places.set(key, { name, kind: KIND_OF_TRADE[trade] ?? 'shop', x, z })
  }
  return [...places.values()].sort((a, b) => a.name.localeCompare(b.name, 'gl'))
}

/** Pharmacies are registered under their owner's name, which nobody needs to see on a map. */
export function nameOf(tags: Tags): string | undefined {
  return tags.amenity === 'pharmacy' ? 'Farmacia' : (tags['name:gl'] ?? tags.name)
}

function kindOf(tags: Tags): PlaceKind | undefined {
  if (tags.place === 'square') return 'square'
  if (tags.historic || tags.tourism === 'attraction' || tags.amenity === 'place_of_worship') return 'landmark'
  if (CULTURE.has(tags.amenity) || CULTURE.has(tags.tourism) || tags.tourism === 'artwork') return 'culture'
  if (FOOD.has(tags.amenity)) return 'food'
  if (HOTELS.has(tags.tourism)) return 'hotel'
  if (tags.shop) return 'shop'
  if (['park', 'garden', 'playground'].includes(tags.leisure)) return 'park'
  if (SPORT.has(tags.leisure)) return 'sport'
  return tags.amenity || tags.office || tags.railway ? 'service' : undefined
}

export function positionOf(element: MapElement): Point | undefined {
  if (element.lat !== undefined && element.lon !== undefined) return fromLatLon(element as LatLon)
  if (element.geometry) return center(element.geometry.map(fromLatLon))
  if (!element.bounds) return undefined
  const { minlat, minlon, maxlat, maxlon } = element.bounds
  return fromLatLon({ lat: (minlat + maxlat) / 2, lon: (minlon + maxlon) / 2 })
}
