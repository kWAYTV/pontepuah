import { pick } from '../geometry/random.ts'
import { findRoute, routeLength } from '../navigation/find-route.ts'
import type { Place } from '../places/place.ts'
import { allowsCars, type StreetNetwork } from '../streets/street-network.ts'
import type { Stop } from './errand.ts'

interface Point {
  x: number
  z: number
}

const CLOSEST_STREET = 90
/** From the edge of the street to where people wait for a car, and to a door. */
const FROM_ROAD = 1
const FROM_DOOR = 0.2

/** Chooses real places for jobs, on streets where the player can get to them. */
export class JobPlaces {
  private readonly places: Place[]
  private readonly streets: StreetNetwork

  constructor(places: Place[], streets: StreetNetwork) {
    this.places = places
    this.streets = streets
  }

  pickBetween({ x, z }: Point, nearest: number, farthest: number, kinds: Place['kind'][]): Place | undefined {
    const inRange = this.places.filter((place) => {
      const distance = Math.hypot(place.x - x, place.z - z)
      return kinds.includes(place.kind) && distance > nearest && distance < farthest
    })
    return inRange.length > 0 ? pick(inRange) : undefined
  }

  /** The point of the street in front of a place. */
  stopAt(place: Place, task: string, needsRoad: boolean): Stop {
    const street = this.streetNear(place, needsRoad)
    return { name: place.name, task, x: street?.x ?? place.x, z: street?.z ?? place.z, radius: needsRoad ? 9 : 6, mustStop: true }
  }

  /** Where someone from a place would stand, looking at the street. */
  besideStreet(place: Place, needsRoad: boolean): (Point & { heading: number }) | undefined {
    const street = this.streetNear(place, needsRoad)
    if (!street) return undefined
    const towards = Math.atan2(place.z - street.z, place.x - street.x)
    const away = Math.min(street.street.width / 2 + (needsRoad ? FROM_ROAD : FROM_DOOR), needsRoad ? Infinity : street.distance)
    return { x: street.x + Math.cos(towards) * away, z: street.z + Math.sin(towards) * away, heading: towards + Math.PI }
  }

  distanceBetween(from: Point, to: Point, isDriving: boolean): number {
    return routeLength(findRoute(this.streets, from, to, isDriving)) || Math.hypot(to.x - from.x, to.z - from.z) * 1.4
  }

  private streetNear({ x, z }: Point, needsRoad: boolean) {
    return this.streets.nearest(x, z, CLOSEST_STREET, needsRoad ? allowsCars : ({ deck }) => !deck)
  }
}
