import type { Player } from '../player/player.ts'
import type { StreetNetwork } from '../streets/street-network.ts'
import { findRoute, type Route } from './find-route.ts'

export interface Destination {
  x: number
  z: number
  name: string
}

const SECONDS_BETWEEN_ROUTES = 2.5
const ARRIVAL_DISTANCE = 18

/** Keeps the route to wherever the player is going up to date. A job's destination comes before their own. */
export class Guide {
  route: Route = []
  private chosen: Destination | undefined
  private assigned: Destination | undefined
  private sinceRoute = Infinity
  private readonly streets: StreetNetwork

  constructor(streets: StreetNetwork) {
    this.streets = streets
  }

  get destination(): Destination | undefined {
    return this.assigned ?? this.chosen
  }

  choose(destination: Destination | undefined) {
    this.chosen = destination
    this.sinceRoute = Infinity
  }

  assign(destination: Destination | undefined) {
    if (destination === this.assigned) return
    this.assigned = destination
    this.sinceRoute = Infinity
  }

  update(seconds: number, player: Player) {
    if (this.chosen && Math.hypot(this.chosen.x - player.x, this.chosen.z - player.z) < ARRIVAL_DISTANCE) {
      this.chosen = undefined
      this.sinceRoute = Infinity
    }
    this.sinceRoute += seconds
    if (this.sinceRoute < SECONDS_BETWEEN_ROUTES) return
    this.sinceRoute = 0
    const isDriving = player.vehicle !== undefined && player.vehicle.kind !== 'scooter'
    this.route = this.destination ? findRoute(this.streets, player, this.destination, isDriving) : []
  }
}
