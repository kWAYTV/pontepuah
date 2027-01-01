import type { StreetKind } from '../../city-format/city.ts'
import { VEHICLES } from '../driving/vehicle-catalog.ts'
import type { Hazard } from '../player/hazard.ts'
import type { Street } from '../streets/street.ts'
import { allowsCars, type StreetNetwork } from '../streets/street-network.ts'
import { isDrivable, type TrafficCar } from './traffic-car.ts'

/** The first ones go first. */
const ORDER: StreetKind[] = ['motorway', 'trunk', 'primary', 'secondary', 'tertiary', 'residential', 'living', 'service']
/** Metres from the middle of a junction to where cars wait. */
const WAITING_LINE = 3.5
/** Cars look at who is coming this many metres before the line. */
const LOOKS_AHEAD = 7
/** A car that gets to the junction within these seconds is too close to go before it. */
const GAP_SECONDS = 3
const SLOWEST = 2
/** After waiting this long a driver goes anyway, which also ends the courtesy of four drivers at a crossroads. */
const PATIENCE_SECONDS = 7
const PLAYER_REACH = 25

/** Who goes first at a junction: cars on a roundabout, then those on the bigger street, then those from the right. Whoever turns left lets oncoming cars through. */
export class RightOfWay {
  private readonly streets: StreetNetwork
  private readonly waited = new WeakMap<TrafficCar, { street: Street; seconds: number }>()

  constructor(streets: StreetNetwork) {
    this.streets = streets
  }

  mustWait(car: TrafficCar, others: Iterable<TrafficCar>, player: Hazard, seconds: number): boolean {
    const { street, junction, remaining } = car.journey
    const toLine = remaining - WAITING_LINE - VEHICLES[car.pose.kind].length / 2
    if (street.isRoundabout || toLine < -1 || toLine > LOOKS_AHEAD || this.streets.at(junction).filter(allowsCars).length < 3) return false
    const waiting = this.waited.get(car)
    const wait = waiting?.street === street ? waiting.seconds : 0
    if (wait > PATIENCE_SECONDS) return false
    const mustWait = this.isPlayerComing(car, player) || [...others].some((other) => other !== car && arrivesSoon(other, junction) && this.goesFirst(other, car))
    if (mustWait) this.waited.set(car, { street, seconds: wait + seconds })
    return mustWait
  }

  private goesFirst(other: TrafficCar, car: TrafficCar): boolean {
    if (other.journey.street === car.journey.street) return false
    const difference = rankOf(car.journey.street) - rankOf(other.journey.street)
    if (difference !== 0) return difference > 0
    const turn = other.pose.heading - car.pose.heading
    if (Math.cos(turn) < -0.7) return this.turnsLeft(car) && !this.turnsLeft(other)
    // Headings turn clockwise, so someone from the right drives a quarter turn to the left of this car.
    return Math.sin(turn) < -0.5
  }

  private turnsLeft({ journey }: TrafficCar): boolean {
    return journey.turnAhead(this.streets, isDrivable) === 'left'
  }

  /** Drivers don't trust the player to stop. */
  private isPlayerComing(car: TrafficCar, { x, z, velocityX, velocityZ, isOnFoot }: Hazard): boolean {
    const speed = Math.hypot(velocityX, velocityZ)
    if (isOnFoot || speed < SLOWEST) return false
    const corner = car.journey.position(0, car.journey.remaining)
    const [dx, dz] = [corner.x - x, corner.z - z]
    const distance = Math.hypot(dx, dz)
    const isTowards = (dx * velocityX + dz * velocityZ) / (distance * speed || 1) > 0.8
    const isBehind = Math.cos(Math.atan2(velocityZ, velocityX) - car.pose.heading) > 0.7
    return isTowards && !isBehind && distance < PLAYER_REACH && distance / speed < GAP_SECONDS
  }
}

function arrivesSoon({ journey, speed }: TrafficCar, junction: number): boolean {
  return journey.junction === junction && journey.remaining / Math.max(speed, SLOWEST) < GAP_SECONDS
}

function rankOf(street: Street): number {
  return street.isRoundabout ? -1 : ORDER.indexOf(street.kind)
}
