import type { Point } from '../geography/projection.ts'
import { placesAlong } from '../geography/along-path.ts'
import type { PatrolKind } from '../../city-format/city.ts'
import { positionOf } from '../shops/places.ts'
import type { MapElement } from '../sources/openstreetmap.ts'
import type { Street } from '../streets/streets.ts'
import type { ParkedCar } from './parked-cars.ts'

interface PoliceStation extends Point {
  kind: PatrolKind
}

const FORCES: [name: RegExp, kind: PatrolKind][] = [
  [/garda civil|guardia civil/i, 'guardia-civil'],
  [/local/i, 'police-local'],
  [/nacional|autonómica/i, 'police-national'],
]
const PER_STATION = 3
const CAR_PARK_WITHIN = 110
const STREET_WITHIN = 70
const SPACING = 6.5
const HALF_CAR = 1.1
const DRIVABLE = new Set<Street['kind']>(['secondary', 'tertiary', 'residential', 'service', 'living'])

/** Patrol cars by every police station: in its car park, or else beside the closest street. */
export function parkPatrols(parked: ParkedCar[], elements: MapElement[], streets: Street[], isFree: (point: Point) => boolean): ParkedCar[] {
  const patrols = new Map<ParkedCar, ParkedCar>()
  const added: ParkedCar[] = []
  for (const station of readStations(elements)) {
    const inCarPark = closest(station, parked.filter((car) => !patrols.has(car)), CAR_PARK_WITHIN)
    for (const car of inCarPark) patrols.set(car, { ...car, kind: station.kind })
    if (inCarPark.length === 0) added.push(...closest(station, besideStreets(streets, station, isFree), STREET_WITHIN).map((car) => ({ ...car, kind: station.kind })))
  }
  return [...parked.map((car) => patrols.get(car) ?? car), ...added]
}

function readStations(elements: MapElement[]): PoliceStation[] {
  return elements.flatMap((element) => {
    if (element.tags?.amenity !== 'police') return []
    const position = positionOf(element)
    const kind = FORCES.find(([name]) => name.test(element.tags?.name ?? ''))?.[1]
    return position && kind ? [{ ...position, kind }] : []
  })
}

function besideStreets(streets: Street[], station: Point, isFree: (point: Point) => boolean): ParkedCar[] {
  return streets.filter(({ kind, bridge }) => DRIVABLE.has(kind) && !bridge).flatMap(({ points, width }) =>
    placesAlong(points, SPACING).filter((place) => distance(place, station) < STREET_WITHIN).flatMap(({ x, z, heading }) =>
      [-1, 1].flatMap((side) => {
        const aside = side * (width / 2 + HALF_CAR)
        const place = { x: x - Math.sin(heading) * aside, z: z + Math.cos(heading) * aside }
        const ends = [-2, 0, 2].map((along) => ({ x: place.x + Math.cos(heading) * along, z: place.z + Math.sin(heading) * along }))
        return ends.every(isFree) ? [{ ...place, heading: side > 0 ? heading : heading + Math.PI, kind: 'everyday' as const }] : []
      }),
    ),
  )
}

function closest(station: Point, cars: ParkedCar[], within: number): ParkedCar[] {
  return cars.filter((car) => distance(car, station) < within).sort((a, b) => distance(a, station) - distance(b, station)).slice(0, PER_STATION)
}

function distance(a: Point, b: Point): number {
  return Math.hypot(a.x - b.x, a.z - b.z)
}
