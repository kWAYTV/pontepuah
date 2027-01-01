import type { Vehicle } from '../driving/vehicle.ts'
import type { VehiclePose } from '../driving/fleet.ts'
import { VEHICLES, type VehicleKind } from '../driving/vehicle-catalog.ts'
import type { Terrain } from '../ground/terrain.ts'
import type { Crowd } from '../people/crowd.ts'
import type { Hazard } from '../player/hazard.ts'
import { allowsCars, type StreetNetwork } from '../streets/street-network.ts'
import { RightOfWay } from './right-of-way.ts'
import { isDrivable, TrafficCar } from './traffic-car.ts'

const FARTHEST = 260
const CLOSEST_ARRIVAL = 90
const ROOM_TO_ARRIVE = 12
const PATIENCE_SECONDS = 14
/** How many of each kind there are for every patrol car. */
const SHARES: Partial<Record<VehicleKind, number>> = {
  car: 12, 'hatch-small': 12, suv: 10, estate: 6, van: 4, taxi: 4, bus: 2, truck: 2,
  'police-national': 1, 'police-local': 1, 'guardia-civil': 1,
}
const KINDS = Object.entries(SHARES).flatMap(([kind, share]) => Array<VehicleKind>(share).fill(kind as VehicleKind))

/** The cars around the player. */
export class Traffic {
  private readonly cars = new Set<TrafficCar>()
  private readonly waiting = new WeakMap<TrafficCar, number>()
  private readonly rightOfWay: RightOfWay
  private readonly streets: StreetNetwork
  private readonly terrain: Terrain
  private readonly crowd: Crowd
  private readonly size: number

  constructor(streets: StreetNetwork, terrain: Terrain, crowd: Crowd, size: number) {
    this.streets = streets
    this.terrain = terrain
    this.crowd = crowd
    this.size = size
    this.rightOfWay = new RightOfWay(streets)
  }

  *poses(): Generator<VehiclePose> {
    for (const { pose } of this.cars) yield pose
  }

  update(seconds: number, player: Hazard) {
    if (this.cars.size < this.size) this.addCar(player)
    for (const car of this.cars) {
      const isBlocked = this.isBlocked(car, player) || this.rightOfWay.mustWait(car, this.cars, player, seconds)
      const waited = isBlocked && car.speed < 0.3 ? (this.waiting.get(car) ?? 0) + seconds : 0
      this.waiting.set(car, waited)
      const distance = Math.hypot(car.pose.x - player.x, car.pose.z - player.z)
      const isStuck = waited > PATIENCE_SECONDS && distance > CLOSEST_ARRIVAL / 2
      if (!car.update(seconds, isBlocked, this.streets, this.terrain) || distance > FARTHEST || isStuck) this.cars.delete(car)
    }
  }

  /** Hands over the closest car to whoever wants to drive it. */
  takeNearest(x: number, z: number, reach: number): VehiclePose | undefined {
    let nearest: TrafficCar | undefined
    let best = reach
    for (const car of this.cars) {
      const distance = Math.hypot(car.pose.x - x, car.pose.z - z) - VEHICLES[car.pose.kind].length / 3
      if (distance < best) {
        nearest = car
        best = distance
      }
    }
    if (nearest) this.cars.delete(nearest)
    return nearest?.pose
  }

  hasCarWithin(x: number, z: number, reach: number): boolean {
    for (const { pose } of this.cars) if (Math.hypot(pose.x - x, pose.z - z) < reach) return true
    return false
  }

  /** Keeps the player's vehicle from going through the others. */
  collide(vehicle: Vehicle) {
    for (const car of this.cars) {
      for (const mine of [vehicle.spec.length / 4, -vehicle.spec.length / 4]) {
        for (const theirs of [VEHICLES[car.pose.kind].length / 4, -VEHICLES[car.pose.kind].length / 4]) {
          this.separate(vehicle, mine, car, theirs)
        }
      }
    }
  }

  private separate(vehicle: Vehicle, mine: number, car: TrafficCar, theirs: number) {
    const dx = vehicle.x + Math.cos(vehicle.heading) * mine - car.pose.x - Math.cos(car.pose.heading) * theirs
    const dz = vehicle.z + Math.sin(vehicle.heading) * mine - car.pose.z - Math.sin(car.pose.heading) * theirs
    const distance = Math.hypot(dx, dz) || 0.01
    const overlap = vehicle.radius + car.radius + 0.15 - distance
    if (overlap <= 0) return
    const [normalX, normalZ] = [dx / distance, dz / distance]
    vehicle.x += normalX * overlap
    vehicle.z += normalZ * overlap
    const into = vehicle.velocityX * normalX + vehicle.velocityZ * normalZ
    if (into < 0) {
      vehicle.velocityX -= normalX * into * 1.3
      vehicle.velocityZ -= normalZ * into * 1.3
    }
    car.speed = 0
  }

  private isBlocked(car: TrafficCar, player: Hazard): boolean {
    for (const { x, z } of car.lookAhead()) {
      if (Math.hypot(player.x - x, player.z - z) < player.radius + car.radius) return true
      if (this.crowd.hasSomeoneAt(x, z, car.radius + 0.2)) return true
      for (const other of this.cars) {
        if (other === car || Math.cos(other.pose.heading - car.pose.heading) < -0.3) continue
        if (Math.hypot(other.pose.x - x, other.pose.z - z) < car.radius + other.radius) return true
      }
    }
    return false
  }

  private addCar({ x, z }: Hazard) {
    const angle = Math.random() * Math.PI * 2
    const away = CLOSEST_ARRIVAL + Math.random() * (FARTHEST - CLOSEST_ARRIVAL - 20)
    const place = this.streets.nearest(x + Math.cos(angle) * away, z + Math.sin(angle) * away, 40, allowsCars)
    if (!place || place.street.kind === 'service' || place.street.length < 15) return
    if (Math.hypot(place.x - x, place.z - z) < CLOSEST_ARRIVAL || this.hasCarWithin(place.x, place.z, ROOM_TO_ARRIVE)) return
    const forward = Math.random() < 0.5 || !isDrivable(place.street, false)
    const kind = KINDS[Math.floor(Math.random() * KINDS.length)]
    const travelled = forward ? place.along : place.street.length - place.along
    this.cars.add(new TrafficCar(kind, place.street, forward, travelled))
  }
}
