import type { WallCollisions } from '../buildings/wall-collisions.ts'
import type { Controls } from '../controls/controls.ts'
import { coast, drive } from '../driving/drive.ts'
import { Vehicle } from '../driving/vehicle.ts'
import type { Footing } from '../ground/footing.ts'
import type { StreetNetwork, StreetPosition } from '../streets/street-network.ts'
import { positionAt } from '../streets/walk-along.ts'
import type { Traffic } from '../traffic/traffic.ts'
import { Walker } from '../walking/walker.ts'
import type { ParkedCars } from '../parking/parked-cars.ts'
import type { Hazard } from './hazard.ts'

const ENTER_REACH = 3.2
const LEAVE_SPEED = 4
const MOST_VEHICLES = 5
const RESCUE_RADIUS = 250

/** The player, on foot or at the wheel. */
export class Player implements Hazard {
  readonly walker: Walker
  /** Vehicles the player has used. They stay where they were left. */
  readonly vehicles: Vehicle[] = []
  vehicle: Vehicle | undefined
  private readonly footing: Footing
  private readonly walls: WallCollisions
  private readonly streets: StreetNetwork
  private readonly traffic: Traffic
  private readonly parkedCars: ParkedCars

  constructor(footing: Footing, walls: WallCollisions, streets: StreetNetwork, traffic: Traffic, parkedCars: ParkedCars) {
    this.footing = footing
    this.walls = walls
    this.streets = streets
    this.traffic = traffic
    this.parkedCars = parkedCars
    this.walker = new Walker(footing, walls)
  }

  get x(): number {
    return (this.vehicle ?? this.walker).x
  }

  get y(): number {
    return (this.vehicle ?? this.walker).y
  }

  get z(): number {
    return (this.vehicle ?? this.walker).z
  }

  get heading(): number {
    return (this.vehicle ?? this.walker).heading
  }

  get velocityX(): number {
    return this.vehicle?.velocityX ?? Math.cos(this.walker.heading) * this.walker.speed
  }

  get velocityZ(): number {
    return this.vehicle?.velocityZ ?? Math.sin(this.walker.heading) * this.walker.speed
  }

  get isOnFoot(): boolean {
    return this.vehicle === undefined
  }

  get radius(): number {
    return this.vehicle ? this.vehicle.radius + 0.4 : 0.5
  }

  /** Metres per second. */
  get speed(): number {
    return this.vehicle ? Math.abs(this.vehicle.forwardSpeed) : this.walker.speed
  }

  get canEnterVehicle(): boolean {
    if (this.vehicle) return false
    const reach = ENTER_REACH + 1
    return (
      this.nearestOwnVehicle() !== undefined ||
      this.traffic.hasCarWithin(this.x, this.z, reach) ||
      this.parkedCars.hasCarWithin(this.x, this.z, reach)
    )
  }

  update(seconds: number, controls: Controls, cameraYaw: number) {
    if (controls.take('enter')) this.enterOrLeave()
    if (controls.take('recover')) this.returnToStreet()
    if (this.vehicle) {
      drive(this.vehicle, controls, seconds, this.footing, this.walls)
      this.traffic.collide(this.vehicle)
    } else {
      this.walker.update(seconds, controls, cameraYaw)
    }
    for (const vehicle of this.vehicles) {
      const isMoving = Math.abs(vehicle.velocityX) + Math.abs(vehicle.velocityZ) > 0.05
      if (vehicle !== this.vehicle && isMoving) coast(vehicle, seconds, this.footing, this.walls)
    }
    if (this.footing.isWater(this.x, this.z, this.y)) this.returnToStreet()
  }

  drive(vehicle: Vehicle) {
    this.vehicle?.stop()
    vehicle.y = this.footing.heightAt(vehicle.x, vehicle.z, this.y + 1)
    if (!this.vehicles.includes(vehicle)) this.vehicles.push(vehicle)
    if (this.vehicles.length > MOST_VEHICLES) this.vehicles.shift()
    this.vehicle = vehicle
  }

  /** On the street closest to a point, whether on foot or driving. */
  moveTo(x: number, z: number) {
    const place = this.streets.nearest(x, z, RESCUE_RADIUS, ({ deck, kind }) => !deck && kind !== 'steps')
    const { vehicle, walker } = this
    const heading = place ? headingAlong(place) : this.heading
    if (vehicle) {
      Object.assign(vehicle, { x: place?.x ?? x, z: place?.z ?? z, heading, pitch: 0, roll: 0 })
      vehicle.y = this.footing.heightAt(vehicle.x, vehicle.z, 0)
      vehicle.stop()
    } else {
      walker.standAt(place?.x ?? x, place?.z ?? z)
      walker.heading = heading
    }
  }

  private returnToStreet() {
    this.moveTo(this.x, this.z)
  }

  private enterOrLeave() {
    if (this.vehicle) this.leave(this.vehicle)
    else {
      const own = this.nearestOwnVehicle()
      if (own) return this.drive(own)
      const taken = this.traffic.takeNearest(this.x, this.z, ENTER_REACH) ?? this.parkedCars.takeNearest(this.x, this.z, ENTER_REACH)
      if (taken) this.drive(new Vehicle(taken.kind, taken.color, taken.x, taken.z, taken.heading))
    }
  }

  private leave(vehicle: Vehicle) {
    if (Math.abs(vehicle.forwardSpeed) > LEAVE_SPEED) return
    const aside = vehicle.radius + 0.7
    this.vehicle = undefined
    this.walker.standAt(
      vehicle.x + Math.sin(vehicle.heading) * aside,
      vehicle.z - Math.cos(vehicle.heading) * aside,
      vehicle.y,
    )
    this.walker.heading = vehicle.heading
  }

  private nearestOwnVehicle(): Vehicle | undefined {
    const distanceTo = ({ x, z, spec }: Vehicle) => Math.hypot(x - this.walker.x, z - this.walker.z) - spec.length / 3
    return this.vehicles
      .filter((vehicle) => distanceTo(vehicle) < ENTER_REACH)
      .sort((a, b) => distanceTo(a) - distanceTo(b))[0]
  }
}

/** Along the street, towards its farther end. */
function headingAlong({ street, along }: StreetPosition): number {
  const { heading } = positionAt(street.path, along)
  return street.oneway || along < street.length / 2 ? heading : heading + Math.PI
}
