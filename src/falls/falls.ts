import type { Figures, Pose } from '../people/figures.ts'
import type { PeopleData } from '../people/people-file.ts'
import { BodyPose } from './body-pose.ts'
import { PARTS } from './body-parts.ts'
import type { Ground } from './contacts.ts'
import { Fall } from './fall.ts'
import type { Push, StrikingVehicle } from './striking-vehicle.ts'
import type { StrikingVehicles } from './striking-vehicles.ts'

/** Slower vehicles push people aside instead of knocking them down, in metres per second. */
const KNOCK_SPEED = 1.8
const ARM_REACH = 0.9
const SHOULDER = 0.28
const SKIN = 0.06

const seen = { along: 0, up: 0, aside: 0 }
const hitSpeed: Push = { x: 0, y: 0, z: 0 }

/** Everyone in a crowd who has been knocked down. */
export class Falls {
  /** Told how fast the blow was, in metres per second. */
  onHit: (speed: number, x: number, z: number) => void = () => {}
  private readonly figures: Figures
  private readonly motions: PeopleData['motions']
  private readonly bones: BodyPose[]
  private readonly ground: Ground
  private readonly vehicles: StrikingVehicles
  private readonly falls = new Map<number, Fall>()

  constructor(figures: Figures, { joints, motions }: PeopleData, ground: Ground, vehicles: StrikingVehicles) {
    this.figures = figures
    this.motions = motions
    this.bones = joints.map((each) => new BodyPose(each))
    this.ground = ground
    this.vehicles = vehicles
  }

  /** Moves someone who is on the ground or getting up. Returns false for everyone else. */
  update(person: number, pose: Pose, seconds: number): boolean {
    const fall = this.falls.get(person)
    if (!fall) return false
    if (fall.isGettingUp) this.strike(person, pose)
    this.falls.get(person)!.update(seconds, this.vehicles.near)
    if (this.falls.get(person)!.isOver) this.falls.delete(person)
    return true
  }

  isDown(person: number): boolean {
    return this.falls.has(person)
  }

  forget(person: number, pose: Pose) {
    this.falls.delete(person)
    pose.limbs = undefined
  }

  /** Knocks someone down, or moves them aside, when a vehicle gets to them. */
  strike(person: number, pose: Pose) {
    for (const vehicle of this.vehicles.near) {
      if (Math.hypot(pose.x - vehicle.x, pose.z - vehicle.z) > vehicle.shape.reach + ARM_REACH) continue
      vehicle.see(pose.x, pose.y + 1, pose.z, 1, seen)
      if (seen.up < 0 || !isWithinReach(vehicle)) continue
      vehicle.speedAt(pose.x, pose.z, hitSpeed)
      const speed = Math.hypot(hitSpeed.x, hitSpeed.z)
      if (speed < KNOCK_SPEED) vehicle.keepOut(pose, SHOULDER)
      else if (this.touches(person, pose, vehicle)) return this.knockDown(person, pose, hitSpeed.x, hitSpeed.z, false)
    }
  }

  /** `isThrown` is for blows that don't go on pushing, like someone running into them. */
  knockDown(person: number, pose: Pose, velocityX: number, velocityZ: number, isThrown: boolean) {
    const sex = this.figures.sexOf(person)
    const fall = new Fall(pose, this.figures.limbsOf(person).slice(), this.bones[sex], this.motions[sex], this.ground)
    if (isThrown) fall.throw(velocityX, velocityZ)
    else fall.flail(velocityX, velocityZ)
    this.falls.set(person, fall)
    this.onHit(Math.hypot(velocityX, velocityZ), pose.x, pose.z)
  }

  private touches(person: number, pose: Pose, vehicle: StrikingVehicle): boolean {
    const bones = this.bones[this.figures.sexOf(person)]
    const parts = bones.partsOf(this.figures.limbsOf(person), pose, pose.limbs ? Math.PI / 2 : pose.heading)
    for (let part = 0; part < PARTS; part++) {
      vehicle.see(parts[part * 3], parts[part * 3 + 1], parts[part * 3 + 2], 1, seen)
      if (vehicle.shape.touches(seen.along, seen.up, seen.aside, SKIN)) return true
    }
    return false
  }
}

function isWithinReach({ shape }: StrikingVehicle): boolean {
  return Math.abs(seen.aside) < shape.halfWidth + ARM_REACH && seen.along < shape.front + ARM_REACH && seen.along > shape.back - ARM_REACH
}
