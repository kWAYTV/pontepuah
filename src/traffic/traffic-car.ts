import type { Terrain } from '../ground/terrain.ts'
import type { VehiclePose } from '../driving/fleet.ts'
import { paintFor } from '../driving/paint.ts'
import { VEHICLES, type VehicleKind } from '../driving/vehicle-catalog.ts'
import { Journey } from '../streets/journey.ts'
import type { StreetNetwork } from '../streets/street-network.ts'
import { STREET_RULES } from '../streets/street-rules.ts'
import type { Street } from '../streets/street.ts'

const ACCELERATION = 2.6
const BRAKING = 9
const CALMEST = 0.75
const SLOW_CORNER = 4.5
const TWO_LANES = 6
const CORNER_DISTANCE = 14
const SIGNALS_FROM = 28

/** One of the city's drivers: keeps right, respects the limit and stops for whatever is in front. */
export class TrafficCar {
  readonly pose: VehiclePose
  readonly radius: number
  speed = 0
  readonly journey: Journey
  private readonly lane = Math.random() < 0.7 ? 1 : -1
  private readonly calm = CALMEST + Math.random() * 0.3

  constructor(kind: VehicleKind, street: Street, forward: boolean, travelled: number) {
    this.journey = new Journey(street, forward, travelled)
    const { x, z, heading } = this.journey.position(this.laneOffset(street))
    this.pose = { kind, color: paintFor(kind), x, y: 0, z, heading, pitch: 0, roll: 0, steering: 0, wheelTurn: 0 }
    this.radius = VEHICLES[kind].width / 2
  }

  /** Points of the lane in front, for checking what is there. */
  *lookAhead(): Generator<{ x: number; z: number; distance: number }> {
    const { length } = VEHICLES[this.pose.kind]
    const reach = length / 2 + 2 + this.speed * 0.9
    for (let distance = length / 2 + 1; distance <= reach + 1; distance += 1.6) {
      const isOnStreet = distance < this.journey.remaining
      const { x, z } = isOnStreet
        ? this.journey.position(this.laneOffset(this.journey.street), distance)
        : { x: this.pose.x + Math.cos(this.pose.heading) * distance, z: this.pose.z + Math.sin(this.pose.heading) * distance }
      yield { x, z, distance }
    }
  }

  /** Wide one-way roads have two lanes. */
  private laneOffset({ width, oneway }: Street): number {
    if (!oneway) return width / 4
    return width >= TWO_LANES ? (width / 4) * this.lane : 0
  }

  /** Returns false when the street ends. */
  update(seconds: number, isBlocked: boolean, streets: StreetNetwork, terrain: Terrain): boolean {
    const { street } = this.journey
    const limit = (street.speedLimit / 3.6) * this.calm
    const nearCorner = this.journey.remaining < CORNER_DISTANCE && streets.at(this.journey.junction).length > 2
    const wanted = isBlocked ? 0 : nearCorner ? Math.min(limit, SLOW_CORNER + this.journey.remaining * 0.4) : limit
    this.speed += Math.min(Math.max(wanted - this.speed, -BRAKING * seconds), ACCELERATION * seconds)
    const canContinue = this.journey.advance(this.speed * seconds, streets, isDrivable)
    const isJunctionNear = this.journey.remaining < SIGNALS_FROM && streets.at(this.journey.junction).length > 2
    this.pose.signal = isJunctionNear ? this.journey.turnAhead(streets, isDrivable) : undefined
    this.follow(seconds, terrain)
    return canContinue
  }

  /** Eases into the lane, which rounds off the corners of the map. */
  private follow(seconds: number, terrain: Terrain) {
    const { pose } = this
    const target = this.journey.position(this.laneOffset(this.journey.street), 1.5)
    const ease = Math.min(seconds * (1.5 + this.speed * 0.5), 1)
    const turn = Math.atan2(Math.sin(target.heading - pose.heading), Math.cos(target.heading - pose.heading))
    pose.x += (target.x - pose.x) * ease
    pose.z += (target.z - pose.z) * ease
    pose.heading += turn * ease
    pose.steering = Math.min(Math.max(turn, -0.5), 0.5)
    pose.wheelTurn += (this.speed / VEHICLES[pose.kind].wheelRadius) * seconds
    if (target.deck !== undefined) {
      pose.y += (target.deck - pose.y) * Math.min(seconds * 10, 1)
      const slope = Math.atan2((this.journey.position(0, 4).deck ?? target.deck) - (this.journey.position(0).deck ?? target.deck), 4)
      pose.pitch += (slope - pose.pitch) * Math.min(seconds * 6, 1)
      return
    }
    const half = VEHICLES[pose.kind].length * 0.35
    const front = terrain.heightAt(pose.x + Math.cos(pose.heading) * half, pose.z + Math.sin(pose.heading) * half)
    const back = terrain.heightAt(pose.x - Math.cos(pose.heading) * half, pose.z - Math.sin(pose.heading) * half)
    pose.y = Math.max((front + back) / 2, terrain.heightAt(pose.x, pose.z))
    pose.pitch = Math.atan2(front - back, half * 2)
  }
}

export function isDrivable(street: Street, forward: boolean): boolean {
  return STREET_RULES[street.kind].cars && (forward || !street.oneway)
}
