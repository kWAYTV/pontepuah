import type { Fleet, VehiclePose } from '../driving/fleet.ts'
import type { VehicleKind } from '../driving/vehicle-catalog.ts'
import { StrikingVehicle } from './striking-vehicle.ts'
import type { VehicleShape } from './vehicle-shape.ts'

const WITHIN = 120

/** The vehicles that move around the player, which can hit people. */
export class StrikingVehicles {
  /** The ones of this frame. */
  near: StrikingVehicle[] = []
  private readonly fleet: Fleet
  private readonly shapes = new Map<VehicleKind, VehicleShape>()
  private known = new Map<VehiclePose, StrikingVehicle>()

  constructor(fleet: Fleet) {
    this.fleet = fleet
  }

  update(vehicles: Iterable<VehiclePose>, seconds: number, eye: { x: number; z: number }) {
    const still = new Map<VehiclePose, StrikingVehicle>()
    for (const pose of vehicles) {
      if (Math.hypot(pose.x - eye.x, pose.z - eye.z) > WITHIN) continue
      const vehicle = this.known.get(pose) ?? new StrikingVehicle(this.shapeOf(pose.kind), pose)
      vehicle.follow(pose, seconds)
      still.set(pose, vehicle)
    }
    this.known = still
    this.near = [...still.values()]
  }

  of(pose: VehiclePose): StrikingVehicle | undefined {
    return this.known.get(pose)
  }

  private shapeOf(kind: VehicleKind): VehicleShape {
    const known = this.shapes.get(kind)
    if (known) return known
    const shape = this.fleet.shapeOf(kind)
    this.shapes.set(kind, shape)
    return shape
  }
}
